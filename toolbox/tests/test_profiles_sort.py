import json
import os
import tempfile
import unittest
from unittest.mock import patch
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib import common
from scripts import a0_sort, a1_inventory


class ProfileTests(unittest.TestCase):
    def test_three_books_and_profile_scoped_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = os.path.join(tmp, "profile.json")
            with open(profile, "w", encoding="utf-8") as f:
                json.dump({"books": {"Book A.pdf": "X1", "Book B.pdf": "X2", "Book C.pdf": "X3"},
                           "prefix": {"Textbook": "T"}}, f)
            with patch.dict(os.environ, {"TOOLBOX_PROFILE": profile}):
                root = os.path.join(tmp, "source", "Textbook")
                os.makedirs(root)
                for name in ("Book A.pdf", "Book B.pdf", "Book C.pdf"):
                    with open(os.path.join(root, name), "wb") as f:
                        f.write(name.encode())
                with patch.object(a1_inventory, "classify", return_value=("text", 1)):
                    result = a1_inventory.build(os.path.dirname(root))
                self.assertEqual([r["code"] for r in result], ["X1", "X2", "X3"])


class SortTests(unittest.TestCase):
    def test_conservative_ambiguous_and_duplicate_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, out = os.path.join(tmp, "input"), os.path.join(tmp, "out")
            os.makedirs(root)
            for name in ("alpha.pdf", "beta.pdf", "mystery.pdf"):
                with open(os.path.join(root, name), "w", encoding="utf-8") as f:
                    f.write("shared" if name != "mystery.pdf" else "unknown")
            rules = [{"id": "a", "folder": "A", "keywords": ["alpha", "beta"]},
                     {"id": "b", "folder": "B", "keywords": ["beta"]}]
            before = {n: (os.stat(os.path.join(root, n)).st_size, os.stat(os.path.join(root, n)).st_mtime_ns)
                      for n in os.listdir(root)}
            rows = a0_sort.plan(root, rules)
            self.assertEqual(rows[0]["needs_review"], "no")
            by_name = {r["name"]: r for r in rows}
            self.assertEqual(by_name["beta.pdf"]["needs_review"], "yes")
            self.assertEqual(by_name["mystery.pdf"]["needs_review"], "yes")
            self.assertEqual(a0_sort.apply(rows, out), 1)
            self.assertEqual(os.listdir(os.path.join(out, "A")), ["alpha.pdf"])
            self.assertTrue(os.path.exists(os.path.join(root, "beta.pdf")))
            after = {n: (os.stat(os.path.join(root, n)).st_size, os.stat(os.path.join(root, n)).st_mtime_ns)
                     for n in os.listdir(root)}
            self.assertEqual(before, after)

    def test_score_matches_manual_relative_paths(self):
        rows = [{"source": os.path.abspath(os.path.join("C:\\input", "folder", "a.pdf")),
                 "name": "a.pdf", "folder": "Tài liệu/Slide", "needs_review": "no"}]
        expected = [{"Duong dan goc": "folder/a.pdf", "Ten file": "a.pdf", "Thu muc moi": "Tài liệu/Slide"}]
        result = a0_sort.score(rows, expected, "C:\\input")
        self.assertEqual((result["matched"], result["correct"], result["review"]), (1, 1, 0))


if __name__ == "__main__":
    unittest.main()
