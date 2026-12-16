"""B2. Soát OCR từng trang: model nhỏ xem ảnh trang cạnh bản chữ, chỉ ghi các chỗ cần sửa.

Chạy:
  python toolbox/scripts/b2_review.py G1-B08 tasks   (tạo ảnh và chữ từng trang trong kho/lessons/<bài>/review)
  python toolbox/scripts/b2_review.py G1-B08 apply   (áp results/<id>.json vào fixed.txt)
Chỉ chạy apply khi đã soát xong cả lượt, vì số dòng tính theo fixed.txt lúc tạo task.
"""
import os
from contextlib import ExitStack
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pymupdf  # noqa: E402

from lib import common, phi  # noqa: E402
from scripts import b2_ocr_fix  # noqa: E402

DPI = 160
pymupdf.TOOLS.mupdf_display_errors(False)


def _dir(lesson: str, *parts: str) -> str:
    return common.kho_path("lessons", lesson, "review", *parts)


def _fixed(lesson: str) -> str:
    return common.kho_path("lessons", lesson, "fixed.txt")


def _segments(text: str) -> list[tuple[tuple[str | None, int], int, int]]:
    """Trả về (trang, dòng đầu, dòng cuối) theo số dòng của toàn file, không tính dòng dấu trang."""
    lines = text.split("\n")
    marks = [(i + 1, m) for i, ln in enumerate(lines) if (m := common.page_marker(ln))]
    out = []
    for k, (line_no, page) in enumerate(marks):
        end = marks[k + 1][0] - 1 if k + 1 < len(marks) else len(lines)
        out.append((page, line_no + 1, end))
    return out


def _slide_image(doc, page: int, pattern):
    with pymupdf.open() as copy:
        copy.insert_pdf(doc, from_page=page - 1, to_page=page - 1, links=False, annots=False, widgets=False)
        slide = copy[0]
        for image in slide.get_image_info():
            slide.add_redact_annot(image["bbox"])
        if pattern:
            words = slide.get_text("words")
            text = " ".join(w[4] for w in words)
            spans = list(phi.matches(text, pattern))
            offset = 0
            for word in words:
                end = offset + len(word[4])
                if any(start < end and stop > offset for start, stop, _ in spans):
                    slide.add_redact_annot(word[:4])
                offset = end + 1
        slide.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE)
        return slide.get_pixmap(dpi=DPI, annots=False)


def make_tasks(lesson: str, root: str | None = None) -> list[dict]:
    if root is None:
        root = os.path.join(common.load_config()["source_root"], "Tài liệu")
    book = next(r for r in common.read_csv(common.data_path("lessons.csv")) if r["lesson"] == lesson)["book"]
    paths = {r["code"]: r["path"] for r in common.read_csv(common.data_path("manifest.csv"))}
    pattern = None if book else phi.load_pattern()
    done = common.read_json(_dir(lesson, "done.json"), [])
    text = common.read_text(_fixed(lesson))
    # Che trước khi đánh số để tên qua hai dòng vẫn khớp. Giữ số dòng cho bản vá.
    lines = phi.mask(text, pattern, keep_lines=True)[0].split("\n")
    shutil.rmtree(_dir(lesson, "results"), ignore_errors=True)
    os.makedirs(_dir(lesson, "results"), exist_ok=True)
    tasks = []
    with ExitStack() as stack:
        docs = {}
        for (code, page), start, end in _segments(text):
            tid = common.page_id(code, page)
            if (tid if code else page) in done:
                continue
            source = code or book
            if source not in docs:
                docs[source] = stack.enter_context(pymupdf.open(os.path.join(root, paths[source])))
            d = docs[source]
            if not 1 <= page <= len(d):
                raise ValueError(f"Trang ngoài PDF: {tid}")
            pix = d[page - 1].get_pixmap(dpi=DPI) if book else _slide_image(d, page, pattern)
            pix.save(_dir(lesson, tid + ".png"))
            numbered = "".join(f"{n}\t{lines[n - 1]}\n" for n in range(start, end + 1) if lines[n - 1].strip())
            common.write_text(_dir(lesson, tid + ".txt"), numbered)
            tasks.append({"id": tid, "page": page, "image": tid + ".png", "text": tid + ".txt",
                          "start": start, "end": end})
    common.write_json(_dir(lesson, "tasks.json"), tasks)
    return tasks


def apply(lesson: str) -> dict:
    tasks = common.read_json(_dir(lesson, "tasks.json"), [])
    done = common.read_json(_dir(lesson, "done.json"), [])
    patch, missing, reviewed = [], [], []
    for t in tasks:
        key = t["id"] if "-" in t["id"] else t["page"]
        if key in done:
            continue
        path = _dir(lesson, "results", t["id"] + ".json")
        if not os.path.exists(path):
            missing.append(key)
            continue
        items = common.read_json(path, [])
        for p in items:
            if not t["start"] <= p["line"] <= t["end"]:
                raise ValueError(f"Trang {key}: dòng {p['line']} nằm ngoài trang")
        patch += items
        reviewed.append(key)
    if reviewed:
        common.write_text(_fixed(lesson), b2_ocr_fix.apply_patch(common.read_text(_fixed(lesson)), patch))
        common.write_json(_dir(lesson, "done.json"), done + reviewed)
    return {"applied": len(patch), "reviewed": reviewed, "missing": missing}


if __name__ == "__main__":
    if sys.argv[2] == "tasks":
        print(len(make_tasks(sys.argv[1])), "trang cần soát")
    else:
        print(apply(sys.argv[1]))
