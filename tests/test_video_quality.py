import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import video_build as build
from scripts import video_project as vp
from scripts import video_quality
from scripts import video_timing as timing


def fixture(folder, *, x=0, display_n=4, caption_start=100):
    project, board, track, _ = vp.validate(vp.TEMPLATE)
    project.update(
        project_id="probe",
        title="测力计示数",
        subject="物理",
        audience="测试",
        objectives=["读出测力计示数"],
        style="dark",
    )
    project["video"].update(width=640, height=360, fps=30, target_duration_ms=3500, tolerance_ms=0)
    board.update(project_id="probe", scenes=[])
    track.update(project_id="probe", scenes=[])
    (folder / "scenes").mkdir(exist_ok=True)
    for sid, shot, text, ms in [
        ("intro", "question", "测力计的示数是多少？", 800),
        ("meter", "read", "示数是 4 牛。", 1400),
    ]:
        shutil.copyfile(vp.ROOT / "tests/fixtures/quality_scene.py", folder / f"scenes/{sid}.py")
        params = {"x": x, "display_n": display_n, "force_n": 4} if sid == "meter" else {}
        board["scenes"].append(
            {
                "id": sid,
                "title": text,
                "objective": text,
                "estimated_duration_ms": ms,
                "parameters": params,
                "shots": [{"id": shot, "visual": text, "actions": [], "narration": []}],
            }
        )
        captions = [{"start_ms": caption_start, "duration_ms": 700, "text": text}] if sid == "meter" else []
        track["scenes"].append(
            {
                "scene_id": sid,
                "shots": [
                    {"shot_id": shot, "duration_ms": ms, "speech": [], "captions": captions, "actions": []}
                ],
            }
        )
    for name, doc in zip(vp.FILES, (project, board, track)):
        build.save_json(folder / f"{name}.json", doc)


def invoke(folder, command, *args):
    with patch("sys.argv", ["video_build.py", command, str(folder), "--preview", "--silent", *args]):
        build.main()


CASES = {
    "text_bounds": {"x": 0.49},
    "reading": {"display_n": 7},
    "caption_sync": {"caption_start": 650},
    "fixed": {},
}


def render_cases(folder, evidence=None):
    """独立注入三个错误，再恢复同一个正常样例。每次只重画第二幕。"""
    out = folder / "previews/silent"
    for case, changes in CASES.items():
        fixture(folder, **changes)
        if case == "text_bounds":
            invoke(folder, "build", "--no-cover")
        else:
            invoke(folder, "voice")
            invoke(folder, "render", "--scene", "meter")
            invoke(folder, "compose")
        invoke(folder, "verify")
        try:
            invoke(folder, "quality")
        except SystemExit as exc:
            if exc.code != 1 or case == "fixed":
                raise
        else:
            if case != "fixed":
                raise AssertionError(f"{case} 未检出")
        report = vp.read_json(out / "quality.json")
        if evidence:
            dest = evidence / case
            (dest / "quality").mkdir(parents=True, exist_ok=True)
            for item in report["checks"]:
                shutil.copyfile(out / item["evidence"], dest / item["evidence"])
            shutil.copyfile(out / "quality.json", dest / "quality.json")
        yield case, report


class QualityTests(unittest.TestCase):
    def test_srt_and_uninstrumented_shots_in_both_versions(self):
        _, board, track, _ = vp.validate(vp.TEMPLATE)
        for gap in (0, 1300):
            srt = timing.srt(track, gap)
            args = (board, track, gap, (640, 360, 30), {})
            normal = video_quality.inspect_movie(*args, srt)
            self.assertEqual(normal["errors"], 0)
            self.assertEqual([c["status"] for c in normal["checks"]], ["manual"] * 3)
            wrong = video_quality.inspect_movie(*args, srt.replace("把小纸片", "把大片"))
            self.assertFalse(wrong["srt_matches"])
            (issue,) = [c for c in wrong["checks"] if c["status"] == "fail"]
            self.assertEqual(
                (issue["scene_id"], issue["shot_id"], issue["kind"], issue["playback_ms"]),
                ("scene_02", "compare", "srt", 13050 + gap),
            )
            missing = video_quality.inspect_movie(*args, None)
            self.assertEqual(missing["errors"], 6)

    def test_end_of_shot_evidence_stays_in_the_shot(self):
        _, board, track, _ = vp.validate(vp.TEMPLATE)
        probes = {"scene_01": [{"kind": "caption_sync", "shot_id": "think", "at_ms": 4999, "expected": None}]}
        report = video_quality.inspect_movie(board, track, 1300, (360, 640, 30), probes, timing.srt(track))
        pause = report["checks"][1]
        self.assertEqual((pause["status"], pause["frame"]), ("pass", 359))

    def test_restore_old_music_subtitles_without_overwriting_new_silent_track(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            fixture(folder)
            project = vp.read_json(folder / "project.json")
            project["video"].pop("duration_basis")
            project["video"]["target_duration_ms"] = 2200
            build.save_json(folder / "project.json", project)
            invoke(folder, "voice")
            music = folder / "previews/music-only"
            music.mkdir()
            build.save_json(music / "verify.json", {"timeline_ms": 2200})
            with patch(
                "sys.argv", ["video_build.py", "subtitles", tmp, "--preview", "--no-narration", "--music"]
            ):
                build.main()
            self.assertIn("00:00:00,900", (music / "subtitles.srt").read_text())
            self.assertIn("00:00:02,200", (folder / "previews/silent/subtitles.srt").read_text())

    @unittest.skipUnless(shutil.which("manimgx"), "未安装 ManimGX")
    def test_render_detect_fix_and_recheck(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            out = folder / "previews/silent"
            for case, report in render_cases(folder):
                with self.subTest(case=case):
                    output = io.StringIO()
                    with patch("sys.stdout", output), patch("sys.stderr"):
                        if case == "fixed":
                            invoke(folder, "quality", "--summary")
                        else:
                            with self.assertRaises(SystemExit) as failed:
                                invoke(folder, "quality", "--summary")
                            self.assertEqual(failed.exception.code, 1)
                    path = out.resolve() / "quality.json"
                    self.assertEqual(json.loads(output.getvalue()), video_quality.summary(report, path))
                    self.assertEqual(vp.read_json(path), report)
                    self.assertEqual(report["playback_ms"], 3500)
                    self.assertTrue(report["manual_review"])
                    self.assertTrue(report["srt_matches"])
                    failures = [c["kind"] for c in report["checks"] if c["status"] == "fail"]
                    self.assertEqual(failures, [] if case == "fixed" else [case])
                    for c in report["checks"]:
                        if c["status"] != "manual":
                            self.assertEqual(
                                (c["scene_id"], c["shot_id"], c["playback_ms"], c["frame"]),
                                ("meter", "read", 2500, 75),
                            )
                        self.assertEqual((out / c["evidence"]).read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            with (out / "probe.mp4").open("ab") as stream:
                stream.write(b"changed")
            with patch("sys.stderr") as stderr, self.assertRaises(SystemExit):
                invoke(folder, "quality")
            self.assertIn("检查点记录不符", str(stderr.write.call_args))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for name, result in render_cases(Path(tmp), vp.ROOT / "tests/fixtures/quality"):
            print(name, result["errors"])
