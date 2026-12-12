import tempfile
import unittest
from pathlib import Path

import _path
from lib import common
from scripts import a0_sort


class ApplyTests(unittest.TestCase):
    def test_collisions_review_duplicates_and_manual_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "input"
            destination = Path(tmp) / "output"
            for name, content in {
                "00/example.txt": "second",
                "01-sort/example.txt": "first",
                "02-sort/example.txt": "second",
                "03-sort/example.txt": "manual",
                "04/unknown.txt": "unknown",
                "05-sort/example.txt": "third",
            }.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            placed = destination / "Group"
            placed.mkdir(parents=True)
            (placed / "example.txt").write_text("first")
            (placed / "manual.txt").write_text("manual")
            rules = [{"id": "group", "folder": "Group", "keywords": ["-sort"]}]
            rows = a0_sort.plan(root, rules)
            self.assertTrue(rows[2]["duplicate"])
            log = Path(tmp) / "apply.csv"
            self.assertEqual(a0_sort.apply(rows, destination, log), 2)
            snapshot = {p.name: (p.read_text(), p.stat().st_mtime_ns) for p in placed.iterdir()}
            self.assertEqual({name: data[0] for name, data in snapshot.items()}, {
                "example.txt": "first", "manual.txt": "manual",
                "example (2).txt": "second", "example (3).txt": "third",
            })
            self.assertEqual([r["reason"] for r in common.read_csv(log)], [
                "needs_review", "content_already_present", "name_collision",
                "content_already_present", "needs_review", "name_collision",
            ])
            self.assertEqual(a0_sort.apply(rows, destination, log), 0)
            self.assertEqual(snapshot, {
                p.name: (p.read_text(), p.stat().st_mtime_ns) for p in placed.iterdir()
            })
