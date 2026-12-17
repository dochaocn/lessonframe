import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import renderers
from scripts import video_build as build
from scripts import video_project as vp


class RendererTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve()
        self.out = self.folder / "output"
        self.size = (720, 1280, 30)
        self.project = {"renderer": "manimgx", "style": "dark"}
        self.scene = {"id": "meter", "parameters": {"force_n": 4}}
        self.track = {"scene_id": "meter", "shots": [{"duration_ms": 1200}]}
        self.args = (self.folder, self.out, (self.project, {"scenes": [self.scene]}),
                     {"scenes": [self.track]}, self.size)
        self.stamp = self.out / "scenes/meter.json"

    def test_dispatch_without_python_sources_and_reuse_probes(self):
        probes = [{"kind": "reading", "value": 4}]

        def draw(request, target):
            self.assertEqual(request.scene_id, "meter")
            self.assertEqual(request.parameters, {"force_n": 4})
            self.assertEqual(request.style, "dark")
            self.assertEqual(request.size, self.size)
            self.assertEqual(request.track, self.track)
            self.assertEqual(request.timeline_path, self.out / "timeline.json")
            self.assertEqual(target.name, "meter.mp4")
            self.assertNotEqual(target.parent, self.stamp.parent)
            target.write_bytes(b"clip")
            return probes

        engine = Mock()
        engine.dependencies.return_value = ("asset-v1",)
        engine.render.side_effect = draw
        self.scene["renderer"] = "test"
        with (patch.dict(renderers.ENGINES, test=engine),
              patch.object(build, "check_video", return_value={"duration_ms": 1200})):
            self.assertEqual(build.render(*self.args), {"meter": probes})
            self.assertEqual(vp.read_json(self.stamp)["renderer"], "test")
            self.assertEqual(build.render(*self.args, compose_only=True), {"meter": probes})
            engine.render.assert_called_once()
            engine.doctor.assert_not_called()
            engine.dependencies.return_value = ("asset-v2",)
            with self.assertRaisesRegex(ValueError, "meter .*过期"):
                build.render(*self.args, compose_only=True)

    def test_legacy_signature_and_engine_switch(self):
        src = self.folder / "scenes/meter.py"
        src.parent.mkdir()
        src.write_text("# old scene")
        self.stamp.parent.mkdir(parents=True)
        self.stamp.with_suffix(".mp4").touch()
        # 独立重建旧格式，确认无 renderer 的记录只属于 ManimGX。
        legacy = [self.size, self.scene, self.track, "dark", {}, "# old scene", {}]
        build.save_json(self.stamp, {"signature": build.digest(legacy)})
        other = Mock()
        other.dependencies.return_value = tuple(legacy[-3:])
        with (patch.dict(renderers.ENGINES, other=other), patch.object(build, "check_video"),
              patch.object(renderers.manimgx, "binary", side_effect=AssertionError)):
            build.render(*self.args, compose_only=True)
            self.project["renderer"] = "other"
            with self.assertRaisesRegex(ValueError, "meter .*过期"):
                build.render(*self.args, compose_only=True)
            other.dependencies.assert_called_once()
            other.render.assert_not_called()

    def test_unknown_engine_identifies_scene_before_side_effects(self):
        project, board, timeline, _ = vp.validate(vp.TEMPLATE)
        board["scenes"][1]["renderer"] = "missing"
        for name, doc in zip(vp.FILES, (project, board, timeline)):
            build.save_json(self.folder / f"{name}.json", doc)
        for command in ("build", "render", "compose"):
            argv = ["video_build.py", command, str(self.folder)]
            if command == "render":
                argv.extend(["--scene", "scene_02"])
            with (self.subTest(command=command), patch("sys.argv", argv),
                  patch("sys.stderr", new_callable=io.StringIO) as err,
                  self.assertRaises(SystemExit) as failure):
                build.main()
            self.assertEqual(failure.exception.code, 1)
            self.assertRegex(err.getvalue(), "scene_02 .*missing")
            self.assertFalse(self.out.exists())

    def test_missing_or_invalid_source_and_missing_tool(self):
        with self.assertRaisesRegex(ValueError, "缺少场景源码 .*meter.py"):
            build.render(*self.args)
        src = self.folder / "scenes/meter.py"
        src.parent.mkdir()
        src.write_text("def :")
        with self.assertRaisesRegex(ValueError, "meter .*语法错误"):
            build.render(*self.args)
        src.write_text("# test")
        with patch.dict("os.environ", PATH=""), self.assertRaisesRegex(ValueError, "找不到 manimgx"):
            build.render(*self.args)
        self.assertFalse(self.stamp.exists())

    def test_clip_with_audio_is_rejected(self):
        video = {"codec_type": "video", "width": 720, "height": 1280, "duration": "1.2"}
        with (patch.object(build, "streams", return_value=[video, {"codec_type": "audio"}]),
              self.assertRaisesRegex(ValueError, "meter.mp4 .*无声")):
            build.check_video(Path("meter.mp4"), self.size, 1200)
