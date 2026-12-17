import io
import json
import shutil
import tempfile
import unittest
import wave
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import component_reuse, video_quality
from scripts import video_build as build
from scripts import video_project as vp


class SummaryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve() / "sample"
        shutil.copytree(vp.TEMPLATE, self.folder)

    def run_cli(self, module, *args):
        output = io.StringIO()
        with patch("sys.argv", ["video", *args]), redirect_stdout(output):
            module.main()
        return output.getvalue()

    def test_project_summary_and_ids_are_read_only(self):
        def check(*args):
            return json.loads(self.run_cli(vp, "check", str(self.folder), *args))

        before = vp.validate(self.folder)
        summary = check("--summary")
        self.assertEqual(
            summary["counts"],
            {"scenes": 2, "shots": 3, "actions": 4, "narration": 3, "captions": 6},
        )
        self.assertNotIn("scene", summary)
        self.assertEqual(summary["playback_ms"], 21300)
        scene = check("--id", "scene_02")
        self.assertEqual(scene["counts"], summary["counts"])
        self.assertEqual(scene["scene"]["shots"][0]["playback_ms"], 13300)
        (pause,) = check("--id", "scene_01/think")["scene"]["shots"]
        self.assertEqual((pause["playback_ms"], pause["timeline"]["duration_ms"]), (7000, 5000))
        event = check("--id", "scene_02/compare/explain")["event"]
        self.assertEqual(
            (event["kind"], event["playback_ms"], len(event["captions"])),
            ("narration", 13500, 3),
        )
        self.assertEqual(check("--id", "scene_02/compare/overlay")["event"]["kind"], "action")
        self.assertEqual(before, vp.validate(self.folder))
        self.assertEqual(summary, check("--summary"))

    def test_bad_or_ambiguous_id_and_out_of_scope_errors(self):
        project, board, track, _ = vp.validate(self.folder)
        board["scenes"][0]["shots"][0]["actions"][0]["id"] = "ask"
        track["scenes"][0]["shots"][0]["actions"][0]["action_id"] = "ask"
        for key in (
            "missing",
            "scene_01/no",
            "scene_01/think/no",
            "scene_01/divide/ask",
            "",
            "a//b",
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                vp.project_summary(project, board, track, key)
        for kind in ("action", "narration"):
            event = vp.project_summary(project, board, track, f"scene_01/divide/{kind}/ask")["event"]
            self.assertEqual(event["kind"], kind)
        track["scenes"][0]["shots"][0]["duration_ms"] = 1
        build.save_json(self.folder / "timeline.json", track)
        with patch("sys.stderr"), self.assertRaises(SystemExit) as failed:
            self.run_cli(vp, "check", str(self.folder), "--id", "scene_02")
        self.assertEqual(failed.exception.code, 1)

    def test_catalog_only_skips_project_scan(self):
        with patch.object(component_reuse, "evaluate", side_effect=AssertionError):
            text = self.run_cli(component_reuse, "--find", "浮力", "--catalog-only")
        self.assertIn("force_arrow", text)
        self.assertNotIn("](#", text)

    def test_voice_summary_cache_provided_and_overrun(self):
        def record(path, ms):
            with wave.open(str(path), "wb") as wav:
                wav.setparams((1, 2, build.RATE, 0, "NONE", ""))
                wav.writeframes(b"\x12\x34" * 48 * ms)

        track = vp.read_json(self.folder / "timeline.json")
        track["scenes"][0]["shots"][0]["speech"][0]["audio_path"] = "audio/given.wav"
        (self.folder / "audio").mkdir(exist_ok=True)
        record(self.folder / "audio/given.wav", 5100)
        build.save_json(self.folder / "timeline.json", track)

        def voice():
            return json.loads(self.run_cli(build, "voice", str(self.folder), "--summary"))

        with (
            patch.object(build, "binary", return_value="say"),
            patch.object(build, "run", side_effect=lambda cmd, **kw: record(cmd[4], 1500)) as say,
        ):
            cold = voice()
            warm = voice()
            self.assertEqual(warm, voice())
            self.assertEqual(say.call_count, 2)
        over = [{"id": "scene_01/divide/setup", "actual_ms": 5100, "budget_ms": 5000}]
        self.assertEqual(
            cold["speech"],
            {"cached": 0, "generated": 2, "provided": 1, "overruns": over},
        )
        self.assertEqual(
            warm["speech"],
            {"cached": 2, "generated": 0, "provided": 1, "overruns": over},
        )
        self.assertIn("scene_01/divide/ask", Path(warm["log"]).read_text())
        self.assertEqual(vp.read_json(Path(warm["timeline"]))["timing"], "measured")

    def test_compose_collects_all_stale_scenes(self):
        docs = vp.validate(self.folder)
        sources = self.folder / "scenes"
        sources.mkdir(exist_ok=True)
        for scene in docs[1]["scenes"]:
            (sources / (scene["id"] + ".py")).touch()
        with self.assertRaisesRegex(ValueError, r"scene_01 .*过期.*\nscene_02 .*过期"):
            build.render(
                self.folder,
                self.folder / "output",
                docs,
                docs[2],
                (1280, 720, 30),
                compose_only=True,
            )

    def test_srt_failures_are_counted_separately_from_manual_shots(self):
        _, board, track, _ = vp.validate(self.folder)
        report = video_quality.inspect_movie(board, track, 1300, (1280, 720, 30), {}, None)
        result = video_quality.summary(report, self.folder / "quality.json")
        self.assertFalse(result["srt_matches"])
        self.assertEqual(result["counts"], {"pass": 0, "fail": 6, "manual": 3})
        self.assertEqual({c["kind"] for c in result["pending"]["fail"]}, {"srt"})

    def test_saved_quality_reports_match_summaries(self):
        for name in ("text_bounds", "reading", "caption_sync", "fixed"):
            path = vp.ROOT / "docs/quality" / name / "quality.json"
            report = vp.read_json(path)
            result = video_quality.summary(report, path)
            with self.subTest(name=name):
                failed = int(name != "fixed")
                self.assertEqual(result["counts"], {"pass": 3 - failed, "fail": failed, "manual": 1})
                self.assertEqual(result["manual_review"], report["manual_review"])
                self.assertEqual([c["kind"] for c in result["pending"]["fail"]], [name] * failed)
                for status, items in result["pending"].items():
                    checks = [c for c in report["checks"] if c["status"] == status]
                    self.assertEqual(len(items), len(checks))
                    for item, full in zip(items, checks):
                        self.assertEqual(item, {key: full[key] for key in item})
                        self.assertTrue((path.parent / item["evidence"]).is_file())
