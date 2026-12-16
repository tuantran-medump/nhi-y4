"""B1. Cắt chữ của một bài từ kho theo bản đồ trang, kèm dấu trang.

Chạy: python toolbox/scripts/b1_slice.py G1-B08
Kết quả: kho/lessons/<lesson>/raw.txt
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import common, phi  # noqa: E402


def lesson_info(lesson: str) -> dict:
    return next(r for r in common.read_csv(common.data_path("lessons.csv")) if r["lesson"] == lesson)


def strip_furniture(text: str) -> str:
    """Bỏ tiêu đề chạy, số trang, dấu CamScanner. Đây không phải nội dung sách."""
    lines = [ln for ln in text.splitlines() if not re.search(r"CamScanner|quét bằng", ln, re.I)
             and not (len(ln) < 50 and re.search(r"NHI\s*KHOA\s*-\s*T", ln, re.I))
             and not (len(ln) < 70 and re.match(r"^\s*B[àa]i\s*\d", ln, re.I) and re.search(r"[®♦◆]", ln))]
    seen = 0
    for i, ln in enumerate(lines):
        if not ln.strip():
            continue
        seen += 1
        if seen > 3:
            break
        if re.match(r"^\s*\d{1,3}\D{0,6}NHI\s*KHOA", ln, re.I) or re.match(r"^\s*B[àa]i\s*\d.*\D\d{1,3}\s*$", ln, re.I):
            del lines[i]
            break
    while lines and not lines[-1].strip():
        lines.pop()
    if lines and re.fullmatch(r"\s*\d{1,3}\s*", lines[-1]):
        lines.pop()
    return "\n".join(lines)


def _slides(lesson: str) -> list[str]:
    pattern = phi.load_pattern()
    parts, total = [], 0
    for code, page in common.lesson_pages(lesson):
        text = common.read_text(common.page_file(code, page)).lstrip("\ufeff")
        lines = [line.rstrip() for line in text.splitlines()]
        text = "\n".join(lines).strip("\n")
        text = re.sub(r"^[ \t]*\d+(?:\n|$)", "", text).strip("\n")
        text, count = phi.mask(re.sub(r"\n{3,}", "\n\n", text), pattern)
        total += count
        parts.append(f"<<{code}:p{page}>>\n{text}".rstrip())
    if not parts:
        raise ValueError(f"Thiếu trang thân bài cho {lesson} trong lesson_pages.csv")
    print(f"Đã che {total} chỗ")
    return parts


def slice_lesson(lesson: str) -> str:
    book = lesson_info(lesson)["book"]
    if not book:
        parts = _slides(lesson)
    else:
        parts = _book_pages(lesson, book)
    text = "\n".join(parts) + "\n"
    common.write_text(common.kho_path("lessons", lesson, "raw.txt"), text)
    return text


def _book_pages(lesson: str, book: str) -> list[str]:
    rows = [r for r in common.read_csv(common.data_path(f"pagemap_{book}.csv"))
            if r["lesson"] == lesson and r["confidence"] != "duplicate"]
    parts = []
    for r in sorted(rows, key=lambda x: int(x["pdf_page"])):
        marker = f"<<p{r['pdf_page']}>>"  # trích dẫn dùng số trang của file PDF
        parts.append(marker + "\n" + strip_furniture(common.read_text(common.page_file(book, int(r["pdf_page"])))).strip())
    return parts


if __name__ == "__main__":
    print(len(slice_lesson(sys.argv[1]).splitlines()), "dòng")
