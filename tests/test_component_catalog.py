import os
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts import component_catalog as catalog
from scripts import video_build as build, video_renderer


class ComponentTests(unittest.TestCase):
    def test_gallery_references_and_images(self):
        catalog.check()

    def test_shared_components_are_tracked_without_other_projects(self):
        root = catalog.ROOT
        for project, module in [
            ("satellite-orbit", "astronomy"),
            ("orbital-weightlessness", "cabin"),
            ("station-reboost", "astronomy"),
            ("fractions", "fractions"),
            ("ship-buoyancy", "buoyancy"),
            ("rainbow-circle", "optics"),
            ("black-hole-video", "black_hole"),
            ("black-hole-time-dilation", "black_hole"),
            ("buoyancy-scale", "physics"),
        ]:
            with self.subTest(project=project):
                sources = (root / "projects" / project / "scenes").glob("*.py")
                dependencies = video_renderer.library_sources(sources, root)
                self.assertIn(f"components/{module}.py", dependencies)
                self.assertIn("components/classroom.py", dependencies)
                if project != "buoyancy-scale":
                    self.assertIn("components/drawing.py", dependencies)
                if project == "fractions":
                    self.assertNotIn("components/astronomy.py", dependencies)

    @unittest.skipUnless(shutil.which("manimgx"), "未安装 ManimGX")
    def test_geometry_and_samples(self):
        root = catalog.ROOT
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "probe.png"
            build.run(
                ["manimgx", "inspect", root / "tests/fixtures/component_probe.py", "-o", image],
                env=dict(os.environ, VIDEO_STYLE="dark", PYTHONPATH=str(root)),
            )
            self.assertTrue(image.is_file())
