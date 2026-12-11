import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import a0_classify
from a0_classify import classify, parse_answer, score


RULES = {"type_rules": [{"folder": "Tài liệu/Slide"}, {"folder": "Tài liệu/Notes"},
                         {"folder": "Tài liệu/Textbook"}, {"folder": "Test"}],
         "specialty_rules": [{"specialty": "Hô hấp"}, {"specialty": "Tổng hợp"}]}


class FakeServer:
    def __init__(self, answer='{"type":"Tài liệu/Slide","specialty":"Hô hấp"}'):
        self.answer = answer
        self.calls = 0

    def ask(self, prompt, max_tokens=160):
        self.calls += 1
        return self.answer


class ClassifyTests(unittest.TestCase):
    def test_duplicate_hash_queried_once_and_cache_written(self):
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"NHI_TOOLBOX_HOME": home}):
            a, b = os.path.join(home, "a.pdf"), os.path.join(home, "b.pdf")
            open(a, "wb").close(); open(b, "wb").close()
            rows = [{"source": a, "name": "a.pdf", "sha256": "same", "needs_review": "yes"},
                    {"source": b, "name": "b.pdf", "sha256": "same", "needs_review": "yes"}]
            server = FakeServer()
            with patch("a0_classify.extract", return_value=("first page", None)):
                classify(rows, RULES, server, progress=lambda _: None)
            self.assertEqual(server.calls, 1)
            self.assertEqual([r["type"] for r in rows], ["Tài liệu/Slide"] * 2)
            self.assertTrue(os.path.exists(os.path.join(home, "data", "model_cache.json")))

    def test_bad_output_and_unknown_labels_remain_review_with_error(self):
        self.assertRaises(ValueError, parse_answer, "not json", RULES)
        self.assertRaises(ValueError, parse_answer, '{"type":"other","specialty":""}', RULES)
        self.assertRaises(ValueError, parse_answer, '{"type":"Test","specialty":"","uncertain":true}', RULES)

    def test_unreadable_file_is_recorded_and_batch_continues(self):
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"NHI_TOOLBOX_HOME": home}):
            rows = [{"source": os.path.join(home, "bad.m4a"), "name": "bad.m4a", "sha256": "bad", "needs_review": "yes"},
                    {"source": os.path.join(home, "ok.pdf"), "name": "ok.pdf", "sha256": "ok", "needs_review": "yes"}]
            server = FakeServer()
            with patch("a0_classify.extract", side_effect=[ValueError("format"), ("text", None)]):
                classify(rows, RULES, server, progress=lambda _: None)
            self.assertIn("ValueError", rows[0]["model_error"])
            self.assertEqual(rows[0]["needs_review"], "yes")
            self.assertEqual(rows[1]["needs_review"], "no")

    def test_scoring_hash_split_keeps_duplicates_together(self):
        rows = [{"source": "/src/a.pdf", "name": "a.pdf", "sha256": "hashA", "model_type": "Tài liệu/Slide",
                 "model_specialty": "Hô hấp", "model_error": ""}]
        actual = [{"Duong dan goc": "a.pdf", "Ten file": "a.pdf", "Thu muc moi": "Tài liệu/Slide/Hô hấp"}]
        result = score(rows, actual, "/src")
        self.assertEqual(sum(x["matched"] for x in result["type"].values()), 1)
        self.assertEqual(sum(x["correct"] for x in result["type"].values()), 1)


class FolderTests(unittest.TestCase):
    def test_specialty_is_kept_and_required(self):
        rules = {"type_rules": [{"folder": "Pretest"}], "specialty_rules": [{"specialty": "Hô hấp"}]}
        self.assertEqual(a0_classify._folder("Pretest", "Hô hấp"), "Pretest/Hô hấp")
        with self.assertRaises(ValueError):
            a0_classify.parse_answer('{"type": "Pretest", "specialty": ""}', rules)


if __name__ == "__main__":
    unittest.main()
