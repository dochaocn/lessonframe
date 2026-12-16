import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import video_project as vp


class ProjectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "sample"
        shutil.copytree(vp.TEMPLATE, self.folder)
        self.project, self.board, self.timeline, _ = vp.validate(self.folder)
        self.shot = self.timeline["scenes"][0]["shots"][0]

    def save(self):
        for name, doc in zip(vp.FILES, [self.project, self.board, self.timeline]):
            (self.folder / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")

    def invalid(self, message):
        self.save()
        with self.assertRaisesRegex(ValueError, message):
            vp.validate(self.folder)

    def test_template_and_views(self):
        expected = {path: path.read_bytes() for path in self.folder.glob("*.md")}
        docs = vp.validate(self.folder)
        self.assertEqual(docs[-1], 20000)
        vp.export(self.folder, *docs)
        for path, content in expected.items():
            self.assertEqual(content, path.read_bytes())

    def test_init_creates_directories_without_placeholders(self):
        # 模拟 Git 检出后模板中没有空目录的情况。
        template = self.folder.parent / "template"
        template.mkdir()
        for path in vp.TEMPLATE.iterdir():
            if path.is_file():
                shutil.copyfile(path, template / path.name)
        with patch.object(vp, "ROOT", self.folder.parent), patch.object(vp, "TEMPLATE", template):
            shutil.copytree(Path("schemas"), vp.ROOT / "schemas")
            dest = vp.init_project("my-lesson")
            for name in ("assets", "audio", "scenes", "previews", "output"):
                self.assertTrue((dest / name).is_dir(), name)
            self.assertFalse(any(dest.rglob(".gitkeep")))

    def test_init_does_not_replace_existing_project(self):
        with patch.object(vp, "ROOT", self.folder.parent):
            shutil.copytree(Path("schemas"), vp.ROOT / "schemas")
            dest = vp.init_project("my-lesson")
            self.assertEqual(vp.validate(dest)[0]["project_id"], "my-lesson")
            with self.assertRaises(FileExistsError):
                vp.init_project("my-lesson")
            with self.assertRaises(ValueError):
                vp.init_project("../outside")

    def test_non_generated_notes_are_safe(self):
        path = self.folder / "narration.md"
        path.write_text("手写稿", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "拒绝覆盖"):
            vp.export(self.folder, *vp.validate(self.folder))
        self.assertEqual(path.read_text(encoding="utf-8"), "手写稿")

    def test_silent_algorithm_lesson_with_vertical_layout(self):
        self.project.update(subject="计算机科学", title="交换两个元素", audience="初学者",
                            objectives=["跟踪交换前后的数组"], renderer="svg", style="竖屏")
        self.project["video"].update(width=1080, height=1920, target_duration_ms=3000)
        self.board["scenes"] = [{
            "id": "swap", "title": "交换", "objective": "预测交换后的值", "estimated_duration_ms": 3000,
            "parameters": {"input": [5, 2], "expected": [2, 5]},
            "shots": [{"id": "demo", "visual": "两个数字方块", "narration": [],
                       "actions": [{"id": "move", "text": "沿弧线交换位置"}]}]
        }]
        self.timeline["scenes"] = [{"scene_id": "swap", "shots": [{
            "shot_id": "demo", "duration_ms": 3000, "speech": [],
            "actions": [{"action_id": "move", "start_ms": 0, "duration_ms": 2000}],
            "captions": [{"start_ms": 2000, "duration_ms": 1000, "text": "[2, 5]"}]
        }]}]
        self.save()
        self.assertEqual(vp.validate(self.folder)[-1], 3000)

    def test_measured_retiming_moves_later_shots(self):
        self.timeline["timing"] = "measured"
        self.invalid("缺少 audio_path")
        for scene in self.timeline["scenes"]:
            for shot in scene["shots"]:
                for voice in shot["speech"]:
                    voice["audio_path"] = "audio/" + voice["narration_id"] + ".wav"
        self.invalid("找不到配音")
        (self.folder / "audio").mkdir(exist_ok=True)
        for name in ("setup", "ask", "explain"):
            (self.folder / "audio" / f"{name}.wav").touch()
        self.shot["duration_ms"] += 500
        self.shot["speech"][1]["duration_ms"] += 500
        self.save()
        vp.export(self.folder, *vp.validate(self.folder))
        plan = (self.folder / "storyboard.md").read_text(encoding="utf-8")
        self.assertIn("compare · 12500–20500 ms", plan)

    def test_case_errors(self):
        cases = [
            (self.project["video"], "fps", 0, "fps"),
            (self.project["video"], "target_duration_ms", 180000, "超出目标"),
            (self.board, "project_id", "wrong", "project_id"),
            (self.timeline, "version", "9", "version"),
            (self.board["scenes"][0], "estimated_duration_ms", 1, "分镜预算"),
            (self.board["scenes"][0], "id", "scene_02", "ID 重复"),
            (self.shot, "shot_id", "unexpected", "shot_id"),
            (self.shot["actions"][0], "action_id", "missing", "action_id"),
            (self.shot["speech"][0], "narration_id", "missing", "narration_id"),
            (self.shot["captions"][0], "narration_id", "missing", "未知旁白"),
            (self.shot["captions"][0], "narration_id", "ask", "没有交集"),
            (self.shot["speech"][1], "start_ms", 4900, "同轨重叠"),
            (self.shot["captions"][1], "start_ms", 1999, "同轨重叠"),
            (self.shot["actions"][0], "duration_ms", 7000, "超出镜头"),
            (self.shot["speech"][0], "start_ms", -1, "start_ms"),
            (self.shot["speech"][0], "duration_ms", 0, "duration_ms"),
            (self.shot["speech"][0], "audio_path", "audio/../other.wav", "音频路径"),
            (self.shot["actions"][0], "typo", 1, "typo")
        ]
        for obj, key, value, error in cases:
            with self.subTest(key=key, value=value):
                with patch.dict(obj, {key: value}):
                    self.invalid(error)


if __name__ == "__main__":
    unittest.main()
