import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import video_build as build
from scripts import video_project as vp


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.catalog = self.root / "VIDEOS.md"
        self.folder = self.root / "projects" / "lesson"
        self.folder.mkdir(parents=True)
        (self.root / "schemas").symlink_to(vp.ROOT / "schemas", target_is_directory=True)
        self.enterContext(patch.object(vp, "ROOT", self.root))

    def invoke(self, *args):
        with patch("sys.argv", ["video_build.py", *args]):
            build.main()

    def test_series_order_seasons_versions_and_standalone(self):
        base = self.root / build.video_catalog.SERIES
        categories = [
            {"id": "space", "name": "太空", "title": "宇宙之谜"},
            {"id": "nature", "name": "自然", "title": "神奇自然", "standalone_projects": ["rainbow"]},
            {"id": "daily", "name": "生活", "title": "生活解密"},
        ]
        for category in categories:
            folder = base / category["id"]
            folder.mkdir(parents=True)
            build.save_json(folder / "topics.json", [])
        build.save_json(base / "categories.json", categories)
        topics = [
            {"status": "制作中", "project": "second", "season": 2, "episode": 1},
            {"status": "已成片", "project": "satellite", "season": 1, "episode": 10},
            {"status": "已成片", "project": "hole", "season": 1, "episode": 2},
            {"status": "已成片", "project": "missing", "season": 1, "episode": 1},
            {"status": "待制作", "season": 2, "episode": 2},
            {"status": "候选"},
        ]
        build.save_json(base / "space/topics.json", topics)
        for name in ("second", "satellite", "hole", "rainbow", "lesson"):
            output = self.root / "projects" / name / "output"
            output.mkdir(parents=True)
            (output / f"{name}.mp4").touch()
        silent = self.root / "projects/hole/output/silent"
        silent.mkdir()
        (silent / "hole.mp4").touch()
        tracks = [{"codec_type": "video", "width": 1920, "height": 1080, "duration": "100"}]
        with patch.object(build, "streams", return_value=tracks):
            self.invoke("catalog")
        text = self.catalog.read_text(encoding="utf-8")
        expected = ["太空篇 · 宇宙之谜", "第 1 季 EP02", "第 1 季 EP10", "第 2 季 EP01",
                    "自然篇 · 神奇自然", "独立作品 | [rainbow]", "未归类", "[lesson]"]
        positions = [text.index(label) for label in expected]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(text.count("第 1 季 EP02 | [hole]"), 2)
        self.assertEqual(text.count(".mp4)"), 6)
        self.assertNotIn("missing", text)
        self.assertNotIn("生活篇", text)

        categories[1]["standalone_projects"].append("hole")
        build.save_json(base / "categories.json", categories)
        with self.assertRaisesRegex(ValueError, "重复归类"):
            build.video_catalog.refresh(self.root, build.streams)
        self.assertEqual(self.catalog.read_text(encoding="utf-8"), text)

    def test_existing_movies_and_manual_refresh(self):
        build.save_json(self.folder / "project.json", {"title": "彩虹 | 光学"})
        output = self.folder / "output"
        (output / "scenes").mkdir(parents=True)
        (output / "scenes/scene_01.mp4").touch()
        (self.folder / "previews").mkdir()
        (self.folder / "previews/preview.mp4").touch()
        movie = output / "彩虹 #1(新).mp4"
        movie.touch()
        tracks = [{"codec_type": "video", "width": 1920, "height": 1080, "duration": "110.0"}]
        with patch.object(build, "streams", return_value=tracks) as probe:
            self.invoke("catalog")
            probe.assert_called_once_with(movie)
            text = self.catalog.read_text(encoding="utf-8")
            self.assertIn(r"[彩虹 \| 光学](projects/lesson/output/彩虹%20%231%28新%29.mp4)", text)
            self.assertIn("无声 | 01:50 | 1920×1080", text)
            self.invoke("catalog")
            self.assertEqual(self.catalog.read_text(encoding="utf-8"), text)
            movie.unlink()
            self.invoke("catalog")
            self.assertNotIn(".mp4", self.catalog.read_text(encoding="utf-8"))

    def test_build_and_compose_refresh_only_after_success(self):
        def render(folder, out, docs, timeline, size, compose_only=False):
            if compose_only:
                return
            clips = out / "scenes"
            clips.mkdir()
            for scene in timeline["scenes"]:
                length = build.duration(scene) / 1000
                build.ff("-f", "lavfi", "-i", f"color=s=160x90:r=10:d={length}",
                         "-c:v", "libx264", clips / f"{scene['scene_id']}.mp4")

        for name in vp.FILES:
            shutil.copy(vp.TEMPLATE / f"{name}.json", self.folder)
        project = vp.read_json(self.folder / "project.json")
        project["video"].update(width=160, height=90, fps=10)
        build.save_json(self.folder / "project.json", project)
        with patch.object(build, "render", render), patch.object(build, "render_cover", create=True):
            flags = [str(self.folder), "--silent"]
            self.invoke("build", *flags)
            link = "(projects/lesson/output/silent/video-project.mp4)"
            self.assertIn(link, self.catalog.read_text(encoding="utf-8"))
            self.catalog.unlink()
            with patch.object(build, "check_video", side_effect=ValueError("验证失败")), \
                    patch("sys.stderr"), self.assertRaises(SystemExit):
                self.invoke("compose", *flags)
            self.assertFalse(self.catalog.exists())
            self.invoke("compose", *flags)
            self.assertEqual(self.catalog.read_text(encoding="utf-8").count(link), 1)
            with patch.object(build.video_catalog, "refresh") as refresh:
                self.invoke("build", *flags, "--preview")
                self.invoke("compose", *flags, "--preview")
                refresh.assert_not_called()
