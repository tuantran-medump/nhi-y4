import _path  # noqa: F401
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import pymupdf

from lib import common
from scripts import (agy_run, b1_slice, b2_review, b2b_layout, b3_novel, b5_annotate,
                     b5_evidence, b7_render, b8_render_b14, check_lesson, crop_fig)


class OutsideBook(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, NHI_TOOLBOX_HOME=str(self.root)))
        os.environ.pop("NHI_PHI_LIST", None)
        self.folder = self.root / "kho" / "lessons" / "L"
        self.folder.mkdir(parents=True)
        self.data("lessons", "lesson,book\nL,\n")
        self.data("lesson_pages", "lesson,code,pages\nL,S071,2\nL,S075,2\nK,S099,1\n")
        self.data("manifest", "code,path\nS075,b.pdf\nS071,a.pdf\nS099,xquang.pdf\n")

    def data(self, name, text):
        common.write_text(common.data_path(name + ".csv"), text)

    def names(self):
        path = self.root / "names.txt"
        path.write_text("Đặng Mẫu\n", encoding="utf8")
        os.environ["NHI_PHI_LIST"] = str(path)

    def test_markers_and_ranges(self):
        self.assertEqual(common.page_marker(" <<p3>> "), (None, 3))
        self.assertEqual(common.page_marker("<<S071:p3>>"), ("S071", 3))
        for line in ("<<SS2:p1>>", "<<s1:p2>>", "a <<p2>>", "<<block:p2>>"):
            self.assertIsNone(common.page_marker(line))
        self.data("lesson_pages", "lesson,code,pages\nL,S071,1;3;5-7\nL,S075,1-2\n")
        self.assertEqual(list(common.lesson_pages("L")),
                         [("S071", i) for i in (1, 3, 5, 6, 7)] + [("S075", 1), ("S075", 2)])

    def test_slice_with_and_without_masking(self):
        line = "DANG  mau, Đặng Mẫu! 12/03/25 12/03/2025 Dang Maux"
        common.write_text(common.page_file("S071", 2), "\n 2  \n" + line + "  \n\n\nA  \n")
        common.write_text(common.page_file("S075", 2), "2\nB")
        expected = "<<S071:p2>>\n" + line + "\n\nA\n<<S075:p2>>\nB\n"
        self.assertEqual(b1_slice.slice_lesson("L"), expected)
        self.names()
        with patch("builtins.print") as log:
            masked = b1_slice.slice_lesson("L")
        log.assert_called_once_with("Đã che 4 chỗ")
        self.assertEqual(masked, expected.replace(line, "[đã che], [đã che]! [ngày] [ngày] Dang Maux"))

    def test_review_pixels_sources_and_resume(self):
        self.names()
        originals = {}
        for name, width in (("a.pdf", 180), ("b.pdf", 240)):
            with pymupdf.open() as doc:
                doc.new_page()
                page = doc.new_page(width=width, height=140)
                pix = pymupdf.Pixmap(pymupdf.csRGB, (0, 0, 30, 30), False)
                pix.clear_with(0)
                page.insert_image((10, 10, 40, 40), pixmap=pix)
                page.insert_text((10, 70), "DANG MAU 12/03/25")
                page.insert_text((10, 110), "KEEP")
                doc.save(self.root / name)
            originals[name] = (self.root / name).read_bytes()
        common.write_text(str(self.folder / "fixed.txt"), "<<S071:p2>>\nDANG\nMAU\nKEEP\n<<S075:p2>>\nKEEP")
        tasks = b2_review.make_tasks("L", str(self.root))
        self.assertEqual([t["id"] for t in tasks], ["S071-p0002", "S075-p0002"])
        review = self.folder / "review"
        self.assertEqual(common.read_text(review / tasks[0]["text"]), "2\t[đã che]\n4\tKEEP\n")
        for t, width in zip(tasks, (180, 240)):
            pix = pymupdf.Pixmap(str(review / t["image"]))
            self.assertAlmostEqual(pix.width, width * b2_review.DPI / 72, delta=1)
            samples = pix.samples
            self.assertEqual(set(samples[:pix.stride * 190]), {255})
            self.assertIn(0, samples[pix.stride * 190:])
        for name, original in originals.items():
            self.assertEqual((self.root / name).read_bytes(), original)
        common.write_json(str(review / "results" / "S071-p0002.json"), [])
        self.assertEqual(b2_review.apply("L")["reviewed"], ["S071-p0002"])
        self.assertEqual(b2_review.make_tasks("L", str(self.root)), tasks[1:])

    def test_images_removed_without_list_and_missing_list_fails_closed(self):
        with pymupdf.open() as doc:
            page = doc.new_page(width=100, height=100)
            pix = pymupdf.Pixmap(pymupdf.csRGB, (0, 0, 10, 10), False)
            pix.clear_with(0)
            page.insert_image((5, 5, 50, 50), pixmap=pix)
            self.assertEqual(set(b2_review._slide_image(doc, 1, None).samples), {255})
            self.assertIn(0, page.get_pixmap().samples)
        os.environ["NHI_PHI_LIST"] = str(self.root / "missing.txt")
        with self.assertRaises(FileNotFoundError):
            b2_review.make_tasks("L", str(self.root))

    def test_layout_citations_and_checks(self):
        text = "<<S071:p2>>\nDòng đầu.\n<<S075:p2>>\nDòng sau 5 mg."
        common.write_text(str(self.folder / "fixed.txt"), text)
        body = b2b_layout.apply_layout(b2b_layout.split_units(text), [])
        common.write_text(str(self.folder / "body.md"), body)
        cited = b5_annotate._cited("L")
        self.assertIn("Dòng đầu [S071:p2].", cited)
        self.assertIn("Dòng sau 5 mg [S075:p2].", cited)
        self.assertEqual(b2b_layout.verify_words(text, cited), [])
        html = b7_render.md_to_html(cited, {})
        self.assertNotIn("<<", html)
        self.assertIn("S071", html)
        self.assertEqual(b2b_layout.verify_words(text.replace("đầu.", "đầu [S075:p3]."), cited), [])
        block = "\n<<block:S075-p0002a>>\n42\n<<endblock>>"
        common.write_text(str(self.folder / "fixed.txt"), text + block)
        common.write_text(str(self.folder / "body.md"), cited.replace("đầu", "khác") + block.replace("42", "4"))
        rules = {issue["rule"] for issue in check_lesson.check("L")}
        self.assertTrue({"body_changed", "block_number"} <= rules)

    def test_block_and_crop_source(self):
        name = "S075-p0002f"
        text = f"<<S075:p2>>\n<<block:{name}>>\nX\n<<endblock>>"
        common.write_text(str(self.folder / "fixed.txt"), text)
        part = agy_run._blocks_parts("L")[0]
        self.assertIn(str(self.folder / "review" / "S075-p0002.png"), part.inputs)
        self.assertEqual(crop_fig.page_arg("S075:p2"), ("S075", 2))
        self.assertEqual(crop_fig.page_arg("2"), (None, 2))
        with patch.object(common, "load_config", return_value={"source_root": str(self.root)}), \
                patch.object(crop_fig, "crop") as crop:
            agy_run.crop_block("L", 2, [0, 0, 1, 1], name)
            self.assertEqual(crop.call_args.args[0], str(self.root / "Tài liệu" / "b.pdf"))
        common.write_text(str(self.folder / "diagrams" / (name + ".mmd")), "flowchart LR")
        self.assertIn(name, b8_render_b14.swap_diagrams(text, "L")[1])

    def test_no_self_evidence_even_with_cached_novel_and_ink(self):
        self.data("topic_keywords", "lesson,keywords\nL,xquang\n")
        self.data("lesson_sources", "lesson,code,pages\nL,S071,2\nL,S075,2\nL,S099,1\n")
        common.write_text(str(self.folder / "fixed.txt"), "<<S071:p2>>\nĐây là thân bài.")
        common.write_text(common.page_file("S099", 1), "Một ý khác hoàn toàn với nội dung chính.")
        common.write_text(common.page_file("S071", 2, "ink.txt"), "không lấy")
        common.write_text(str(self.folder / "novel_S071.jsonl"), '{"page":2,"text":"xquang không lấy","reason":"new"}')
        with patch.object(sys, "argv", ["b3_novel.py", "L"]):
            b3_novel.main()
        self.assertFalse((self.folder / "novel_S075.jsonl").exists())
        evidence = b5_evidence.build("L")
        self.assertNotIn("S071", evidence)
        self.assertIn("[S099:p1]", evidence)

    def test_missing_block_file_stops_with_clear_message(self):
        body = "<<S075:p1>>\nMột câu.\n<<block:S075-p0001f>>\n<<S075:p2>>\nCâu sau khối."
        with self.assertRaises(SystemExit) as cm:
            b2b_layout._fill_blocks("X-04T", body)
        self.assertIn("S075-p0001f", str(cm.exception))
        self.assertIn("blocks", str(cm.exception))
        blocks = Path(common.kho_path("lessons", "X-04T", "blocks"))
        blocks.mkdir(parents=True)
        (blocks / "S075-p0001f.md").write_text("| a |\n|---|", encoding="utf-8")
        filled = b2b_layout._fill_blocks("X-04T", body)
        self.assertIn("<<endblock>>\n<<S075:p2>>", filled)

    def test_catalog(self):
        data = Path(__file__).resolve().parents[1] / "data"
        self.assertEqual([(r["lesson"], r["code"], r["pages"])
                          for r in common.read_csv(data / "lesson_pages.csv")
                          if r["lesson"] in ("X-04T", "X-04H")],
                         [("X-04T", "S071", "2-22"), ("X-04T", "S075", "1-8"),
                          ("X-04H", "S070", "4-25"), ("X-04H", "S068", "2-46")])
        for name in ("lessons", "topic_keywords"):
            rows = {r["lesson"]: r for r in common.read_csv(data / (name + ".csv"))}
            for suffix in ("T", "H"):
                row = rows["X-04" + suffix]
                if name == "lessons":
                    self.assertEqual((row["book"], row["society"], row["group"]), ("", "", "Hô hấp"))
                else:
                    self.assertEqual(row["keywords"], rows["X-04"]["keywords"])
