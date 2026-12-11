import json
import os
import tempfile
import unittest
from unittest.mock import patch
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib import common
from scripts import a0_sort, a1_inventory, a6_assign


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

    def test_a6_uses_profile_books_and_specialty_hints(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = os.path.join(tmp, "profile.json")
            with open(profile, "w", encoding="utf-8") as f:
                json.dump({"books": {"Book A.pdf": "X1", "Book B.pdf": "X2", "Book C.pdf": "X3"},
                           "general_specialties": ["All Units"]}, f)
            manifest = [{"code": f"X{i}", "status": "primary", "kind": "text", "specialty": "",
                         "pages": "1", "path": f"Textbook/Book {letter}.pdf"}
                        for i, (letter, _) in enumerate((("A", "X1"), ("B", "X2"), ("C", "X3")), 1)]
            manifest += [{"code": "M001", "status": "primary", "kind": "text", "specialty": "Renal Unit",
                          "pages": "1", "path": "Renal/renal-handout.pdf"}]
            topics = [{"lesson": "L1", "folder_hint": "Renal Unit", "keywords": "renal"}]
            with patch.dict(os.environ, {"TOOLBOX_PROFILE": profile}), \
                    patch.object(a6_assign, "_page_texts", return_value={1: "renal"}), \
                    patch.object(a6_assign, "_ink_pages", return_value=set()):
                result = a6_assign.assign(manifest, topics, tmp)
            self.assertEqual([(r["lesson"], r["code"], r["pages"]) for r in result], [("L1", "M001", "1")])


class SortTests(unittest.TestCase):
    def test_profile_rules_join_type_and_specialty_and_score_independently(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "input")
            os.makedirs(os.path.join(root, "Hô hấp"))
            for name in ("deck.pptx", "unknown.bin"):
                with open(os.path.join(root, "Hô hấp", name), "wb") as f:
                    f.write(name.encode())
            rules = {
                "type_rules": [{"id": "slides", "folder": "Tài liệu/Slide", "extensions": [".pptx"]}],
                "specialty_rules": [{"id": "respiratory", "specialty": "Hô hấp", "keywords": ["Hô hấp"]}],
            }
            rows = a0_sort.plan(root, rules)
            by_name = {r["name"]: r for r in rows}
            self.assertEqual(by_name["deck.pptx"]["folder"], "Tài liệu/Slide/Hô hấp")
            self.assertEqual(by_name["unknown.bin"]["type_review"], "yes")
            self.assertEqual(by_name["unknown.bin"]["specialty_review"], "no")
            expected = [{"Duong dan goc": f"Hô hấp/{name}", "Ten file": name,
                         "Thu muc moi": "Tài liệu/Slide/Hô hấp"} for name in by_name]
            scored = a0_sort.score(rows, expected, root)["dimensions"]
            self.assertEqual((scored["type"]["correct"], scored["type"]["placed"], scored["type"]["review"]), (1, 1, 1))
            self.assertEqual((scored["specialty"]["correct"], scored["specialty"]["placed"], scored["specialty"]["review"]), (2, 2, 0))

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
