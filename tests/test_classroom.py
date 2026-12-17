import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch

from components.lesson import Shot, hold_question, shots
from scripts import video_build as build
from scripts import video_project as vp
from scripts import video_renderer as manimgx
from styles.classroom import DARK, LIGHT, layout_for, theme_for


class LessonTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("manimgx"), "未安装 ManimGX")
    def test_square_geometry_with_manimgx(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "square.png"
            build.run(["manimgx", "inspect", vp.ROOT/"tests/fixtures/classroom_probe.py", "-o", image],
                      env=dict(os.environ, VIDEO_STYLE="dark", PYTHONPATH=str(vp.ROOT)))
            self.assertTrue(image.is_file())

    def test_layout_and_subtitle_theme(self):
        self.assertIs(theme_for("旧工程描述"), LIGHT)
        self.assertIs(theme_for("dark"), DARK)
        for w, h, expected in [(1920, 1080, .94), (1080, 1920, .88), (1080, 1080, .93)]:
            layout = layout_for(w, h)
            self.assertEqual(layout.captions[1], expected)
            self.assertLess(layout.title[1], layout.demo[0])
            self.assertLess(layout.demo[1], layout.captions[0])
            self.assertEqual(layout, layout_for(w/2, h/2))
            style = layout.subtitle_style(w/h, LIGHT)
            self.assertIn("PrimaryColour=&H00432B17", style)
            self.assertIn(f"MarginV={round(288*(1-expected))+2},", style)
            self.assertNotEqual(style, layout.subtitle_style(w/h, DARK))

    def test_action_schedule_by_id(self):
        scene = Mock()
        track = dict(shot_id="compare", duration_ms=2000, actions=[
            dict(action_id="draw", start_ms=100, duration_ms=900),
            dict(action_id="label", start_ms=1000, duration_ms=300)])
        shot = Shot(scene, track)
        shot.play("draw", "a", "b")
        shot.play("label", "c")
        shot.finish()
        self.assertEqual(scene.mock_calls, [call.wait(.1), call.play("a", "b", run_time=.9),
                                            call.play("c", run_time=.3), call.wait(.7)])
        with self.assertRaisesRegex(ValueError, "未播放"):
            Shot(scene, track).finish()
        track["actions"][1]["start_ms"] = 999
        shot = Shot(scene, track)
        shot.play("draw", "a")
        with self.assertRaisesRegex(ValueError, "重叠"):
            shot.play("label", "b")

    def test_both_lessons_hold_the_prompt_and_match_captions(self):
        for course, start in [("fractions", 7000), ("buoyancy-scale", 11000)]:
            folder = vp.ROOT / "projects" / course
            project, board, plan, _ = vp.validate(folder)
            with patch.dict(os.environ, VIDEO_TIMELINE=str(folder/"timeline.json"), VIDEO_SCENE="scene_01"):
                demo, pause = shots().values()
            self.assertEqual(demo["duration_ms"], start)
            self.assertEqual(demo["actions"][-1]["action_id"], "question")
            self.assertEqual(pause["shot_id"], "think")
            scene = Mock()
            hold_question(scene, pause)
            scene.wait.assert_called_once_with(5)
            for key in ("actions", "speech", "captions"):
                with self.assertRaisesRegex(ValueError, "三轨"):
                    hold_question(scene, dict(pause, **{key: [{}]}))
            for script, track in zip(board["scenes"], plan["scenes"]):
                for shot, timed in zip(script["shots"], track["shots"]):
                    for line in shot["narration"]:
                        self.assertEqual(line["text"], "".join(
                            c["text"] for c in timed["captions"] if c["narration_id"] == line["id"]))
            if course == "buoyancy-scale":
                self.assertEqual(project["style"], "dark")
                first, last = board["scenes"]
                self.assertEqual(first["parameters"], last["parameters"])
                p = first["parameters"]
                self.assertEqual(p["weight_n"] - p["tension_n"], 2)

    def test_shared_imports_reject_stale_clips_only_when_used(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "course"
            out = folder / "output"
            for path in (folder/"scenes", root/"components", root/"styles"):
                path.mkdir(parents=True)
            (folder/"scenes/test.py").write_text("from components import chart")
            (root/"components/chart.py").write_text("import styles.colors")
            colors = root/"styles/colors.py"
            colors.write_text("color = 'red'")
            docs = (dict(style="light", renderer="manimgx"), dict(scenes=[dict(id="test")]))
            plan = dict(scenes=[dict(scene_id="test", shots=[dict(duration_ms=1000)])])

            def fake_render(command, env):
                self.assertEqual(env["VIDEO_STYLE"], "light")
                self.assertEqual(env["PYTHONPATH"].split(os.pathsep)[0], str(root))
                Path(command[command.index("-o")+1]).touch()

            args = folder, out, docs, plan, (1280, 720, 30)
            with (patch.object(vp, "ROOT", root), patch.object(manimgx, "run", fake_render),
                  patch.object(manimgx, "binary", return_value="manimgx"),
                  patch.object(build, "check_video", return_value=dict(duration_ms=1000))):
                build.render(*args)
                (root/"components/unused.py").write_text("x = 1")
                build.render(*args, compose_only=True)
                colors.write_text("color = 'blue'")
                with self.assertRaisesRegex(ValueError, "已过期"):
                    build.render(*args, compose_only=True)
