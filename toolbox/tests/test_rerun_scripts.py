import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import _path
from lib import gate, sort_maps
from scripts import a3_mac, classify_mac, copy_final, reuse_kho, slide_notes


class RerunScriptsTests(unittest.TestCase):
    def test_gate_url_precedence_and_wrappers(self):
        config = {"gate_url": "https://configured.example/v1"}
        with patch.dict(os.environ, {"GATE_URL": ""}):
            self.assertEqual(gate.endpoint(config), "https://configured.example/v1/chat/completions")
            with self.assertRaises(ValueError):
                gate.endpoint({"gate_url": "file:///sample"})
        with patch.dict(os.environ, {"GATE_URL": "http://override.example/"}):
            with patch.object(gate.common, "load_config", return_value=config):
                with classify_mac.Gate({}) as client, a3_mac.Gate({}) as ocr:
                    self.assertEqual(client.url, "http://override.example/v1/chat/completions")
                    with patch.object(gate.vlm, "ocr_page", return_value="sample") as call:
                        self.assertEqual(ocr.ocr(b"image"), "sample")
                        call.assert_called_once_with(b"image", client.url)

    def test_rule_precedes_model_for_duplicate_content(self):
        result = sort_maps.combined_rows(
            [{"sha256": "a", "folder": "", "needs_review": "yes"},
             {"sha256": "a", "folder": "Rules", "needs_review": "no"},
             {"sha256": "b", "folder": "", "needs_review": "yes"}],
            [{"sha256": digest, "folder": "Model", "model_type": "Slide"} for digest in "ab"],
        )
        self.assertEqual([row["folder"] for row in result], ["Rules", "Model"])

    def test_visual_sampling_and_labels(self):
        self.assertEqual(slide_notes.sample_indices(1), [0])
        self.assertEqual(slide_notes.sample_indices(10), [0, 3, 6, 9])
        self.assertEqual(slide_notes.parse_result('JSON: {"loai":"notes"}')["loai"], "notes")
        with self.assertRaises(ValueError):
            slide_notes.parse_result('{"loai":"other"}')

    def test_docx_jobs_use_two_utf16_tsv_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)
            manifest = [{"sha256": "abc", "code": "S1", "folder": "Slide", "path": "sample.DOCX"}]
            combined = [{"sha256": "abc", "source": "sample.DOCX", "folder": "Tài liệu/Notes"}]
            jobs = list(slide_notes.select_candidates(manifest, combined, source, False))
            payload = slide_notes.docx_tsv(jobs, source / "converted").encode("utf-16")
            self.assertEqual(payload.decode("utf-16").splitlines()[0].split("\t"),
                             [str(source / "sample.DOCX"), str(source / "converted" / "abc.pdf")])

    def test_resolves_visual_type_and_retains_manual_moves(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            auto = dest / "Tài liệu" / "Slide" / "A" / "sample.txt"
            manual = dest / "Manual" / "kept.txt"
            for path, content in ((auto, b"auto"), (manual, b"manual")):
                path.parent.mkdir(parents=True)
                path.write_bytes(content)
            rows = [dict(sha256=copy_final.sha256(path), folder="Tài liệu/Slide/A",
                         name=path.name, source=str(path), needs_review="no")
                    for path in (auto, manual)]
            visual = {row["sha256"]: {"loai": "slide_ghi_chu"} for row in rows}
            log, left = copy_final.copy_final(rows, rows, visual, dest)
            self.assertEqual([row["viec"] for row in log], ["chuyen", "giu_vi_da_chuyen_tay"])
            self.assertEqual(left, [])
            moved = dest / "Tài liệu" / "Slide kèm ghi chú" / "A" / "sample.txt"
            self.assertEqual(moved.read_bytes(), b"auto")
            self.assertFalse(auto.exists())
            self.assertEqual(manual.read_bytes(), b"manual")
            retry, _ = copy_final.copy_final(rows, rows, visual, dest)
            self.assertEqual([row["viec"] for row in retry], ["giu_vi_da_chuyen_tay"])

    def test_reuse_selects_digest_with_most_pages(self):
        rows = [dict(sha256="same", code="X1"), dict(sha256="same", code="X2"),
                dict(sha256="empty", code="X3")]
        pages = {"X1": ["p1"], "X2": ["p1", "p2"], "X3": []}
        self.assertEqual(reuse_kho.best_sources(rows, pages.__getitem__), {"same": "X2"})
