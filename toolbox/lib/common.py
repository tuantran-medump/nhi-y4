"""Tiện ích dùng chung: đường dẫn, CSV, chuẩn hóa Unicode."""
import csv
import json
import os
import re
import unicodedata

TOOLBOX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def home() -> str:
    """Thư mục gốc toolbox. Test đặt NHI_TOOLBOX_HOME để không đụng dữ liệu thật."""
    return os.environ.get("NHI_TOOLBOX_HOME", TOOLBOX)


def data_path(*parts: str) -> str:
    return os.path.join(home(), "data", *parts)


def kho_path(*parts: str) -> str:
    return os.path.join(home(), "kho", *parts)


def load_config() -> dict:
    with open(os.path.join(TOOLBOX, "config.json"), encoding="utf-8") as f:
        config = json.load(f)
    profile_path = os.environ.get("TOOLBOX_PROFILE", os.path.join(TOOLBOX, "profiles", "nhi-y4.json"))
    with open(profile_path, encoding="utf-8") as f:
        profile = json.load(f)
    return {**config, **profile}


def profile() -> dict:
    """Load the selected document-set profile."""
    return load_config()


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def read_csv(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: str, rows: list[dict], fields: list[str]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def read_json(path: str, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def write_text(path: str, text: str) -> None:
    """Ghi qua file tạm để lượt bị ngắt không để lại file dở."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def read_text(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def page_marker(line: str) -> tuple[str | None, int] | None:
    m = re.fullmatch(r"<<(?:([A-Z]\d+):)?p(\d+)>>", line.strip())
    return (m[1], int(m[2])) if m else None


def page_id(code: str | None, page: int) -> str:
    return (f"{code}-" if code else "") + f"p{page:04d}"


def lesson_pages(lesson: str):
    for row in read_csv(data_path("lesson_pages.csv")):
        if row["lesson"] != lesson:
            continue
        code = row["code"]
        if not re.fullmatch(r"[A-Z]\d+", code):
            raise ValueError(f"Mã nguồn không hợp lệ: {code}")
        for part in row["pages"].split(";"):
            first, sep, last = part.strip().partition("-")
            start, end = int(first), int(last if sep else first)
            if not 1 <= start <= end:
                raise ValueError(f"Khoảng trang không hợp lệ: {part}")
            for page in range(start, end + 1):
                yield code, page


def page_file(code: str, page: int, suffix: str = "txt") -> str:
    return kho_path(code, f"p{page:04d}.{suffix}")
