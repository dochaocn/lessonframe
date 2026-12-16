import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts import component_reuse as reuse


class ReuseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "components").mkdir()
        self.topics = {
            "demo-001": {"title": "甲", "status": "待制作"},
            "demo-002": {"title": "乙", "status": "候选"},
        }
        self.entry = {
            "id": "axis",
            "name": "坐标轴",
            "origin": "first",
            "source": "projects/first/chart.py#axes",
            "scores": dict.fromkeys(reuse.FIELDS, 1),
            "topics": list(self.topics),
            "reason": "轴名固定",
        }
        self.board("first")
        (self.root / "projects/first/chart.py").write_text(
            "def axes(): pass\nraise RuntimeError('不得执行')"
        )

    def board(self, name, asset="candidate:axis"):
        folder = self.root / "projects" / name
        folder.mkdir(parents=True, exist_ok=True)
        board = {"scenes": [{"shots": [{"assets": [asset]}, {"assets": [asset]}]}]}
        (folder / "storyboard.json").write_text(json.dumps(board))
        return board

    def evaluate(self):
        (self.root / "components/reuse.json").write_text(json.dumps([self.entry]))
        return reuse.evaluate(self.root, self.topics)

    def test_thresholds_and_invalid_scores(self):
        for scores, expected in [
            ([1, 1, 1, 0], "本课专用"),
            ([1, 1, 1, 1], "候选"),
            ([2, 2, 1, 1], "候选"),
            ([2, 2, 2, 1], "应入库"),
        ]:
            self.assertEqual(reuse.grade(dict(zip(reuse.FIELDS, scores)), 0)[1], expected)
        for invalid in (-1, 3, True, 1.5):
            with self.assertRaises(ValueError):
                reuse.grade(dict(self.entry["scores"], cost=invalid), 1)
        with self.assertRaises(ValueError):
            reuse.grade({}, 0)

    def test_evidence_and_promotion(self):
        self.entry["scores"]["cost"] = 2
        self.assertTrue(list(reuse.alerts(self.evaluate())))
        self.topics["demo-001"]["status"] = "已成片"
        self.assertEqual(self.evaluate()["axis"]["bucket"], "候选")
        self.topics["demo-002"]["project"] = "first"
        self.assertEqual(self.evaluate()["axis"]["parts"][-1], 0)
        self.entry["source"] = "components/chart.py#axes"
        (self.root / "components/chart.py").write_text("def axes(): pass")
        self.assertEqual(self.evaluate()["axis"]["bucket"], "已入库")
        self.assertIn("components.chart.axes", reuse.page(self.evaluate(), self.topics))
        self.assertTrue(list(reuse.alerts(self.evaluate())))
        self.board("first", "components.chart.axes")
        self.assertFalse(list(reuse.alerts(self.evaluate())))

    def test_review_once_per_other_course(self):
        self.assertFalse(list(reuse.alerts(self.evaluate())))
        board = self.board("second")
        self.assertEqual(self.evaluate()["axis"]["pending"], ["second"])
        self.assertEqual(len(list(reuse.notices(self.root, "second", board))), 1)
        self.entry["reviewed"] = {"second": "需要独立坐标系"}
        self.assertFalse(list(reuse.alerts(self.evaluate())))
        self.assertFalse(list(reuse.notices(self.root, "second", board)))
        self.board("third")
        self.assertEqual(self.evaluate()["axis"]["pending"], ["third"])
        self.assertIn("待复核", reuse.page(self.evaluate(), self.topics))

    def test_duplicate_and_stale_entries(self):
        duplicate = dict(self.entry, id="another")
        (self.root / "components/reuse.json").write_text(json.dumps([self.entry, duplicate]))
        with self.assertRaisesRegex(ValueError, "重复登记"):
            reuse.evaluate(self.root, self.topics)
        self.assertEqual(reuse.grade(self.entry["scores"], 10)[0][-1], 2)

    def test_broken_references(self):
        for changes in (
            {"topics": ["demo-001"] * 2},
            {"topics": ["unknown"]},
            {"source": "projects/first/chart.py#missing"},
            {"reviewed": {"first": ""}},
        ):
            old = self.entry
            self.entry = dict(old, **changes)
            with self.assertRaises(ValueError):
                self.evaluate()
            self.entry = old
        self.board("other", "candidate:missing")
        with self.assertRaisesRegex(ValueError, "missing"):
            self.evaluate()

    def test_repository_directory_and_search(self):
        topics = reuse.topic_index(reuse.ROOT)
        rows = reuse.evaluate(reuse.ROOT, topics)
        self.assertEqual(reuse.page(rows, topics), (reuse.ROOT / "CANDIDATES.md").read_text())
        output = io.StringIO()
        with redirect_stdout(output):
            reuse.search(reuse.ROOT, rows, topics, "space-006")
            reuse.search(reuse.ROOT, rows, topics, "地球")
        for word in ("图鉴", "space-006", "beacon"):
            self.assertIn(word, output.getvalue())
