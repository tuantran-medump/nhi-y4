"""A0 step 2: propose file type and specialty with the local VLM."""
import argparse
import hashlib
import html
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import common, vlm

FIELDS = ["folder", "name", "source", "rule", "type", "specialty", "type_review", "specialty_review",
          "needs_review", "sha256", "size", "mtime_ns", "duplicate", "model_error"]
TEXT_LIMIT = 7000
IMAGE_MIN_TEXT = 250


def _type_labels(rules):
    return list(dict.fromkeys(x["folder"] for x in rules.get("type_rules", [])))


def _specialty_labels(rules):
    return list(dict.fromkeys(x["specialty"] for x in rules.get("specialty_rules", [])))


def _read_office(path, member):
    """Text of a DOCX/PPTX read straight from its XML (stdlib only)."""
    with zipfile.ZipFile(path) as z:
        names = sorted((n for n in z.namelist() if re.fullmatch(member, n)),
                       key=lambda n: [int(x) for x in re.findall(r"\d+", n)])
        xml = "\n".join(z.read(n).decode("utf-8", "replace") for n in names)
    xml = re.sub(r"</(w|a):p>", "\n", xml)
    return html.unescape(re.sub(r"<[^>]+>", "", xml))


def extract(path):
    """Return leading text and an optional thumbnail of the first PDF page."""
    ext = os.path.splitext(path)[1].casefold()
    if ext == ".pdf":
        import pymupdf
        with pymupdf.open(path) as doc:
            if not doc.page_count:
                raise ValueError("PDF không có trang")
            text = "\n".join(p.get_text() for p in doc[:3])[:TEXT_LIMIT]
            image = None
            if len(text.strip()) < IMAGE_MIN_TEXT:
                scale = min(1.0, 1000 / max(doc[0].rect.width, doc[0].rect.height))
                pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
                image = pix.tobytes("png")
            return text, image
    if ext == ".docx":
        return _read_office(path, r"word/document\.xml")[:TEXT_LIMIT], None
    if ext == ".pptx":
        return _read_office(path, r"ppt/slides/slide\d+\.xml")[:TEXT_LIMIT], None
    if ext in (".png", ".jpg", ".jpeg"):
        import pymupdf
        with pymupdf.open(path) as doc:
            rect = doc[0].rect
            scale = min(1.0, 1000 / max(rect.width, rect.height))
            pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
            return "", pix.tobytes("png")
    raise ValueError(f"định dạng chưa hỗ trợ: {ext or '(không có phần mở rộng)'}")


def describe(path):
    """Page count, orientation and text density of a PDF; empty for other files."""
    if not path.casefold().endswith(".pdf"):
        return ""
    try:
        import pymupdf
        with pymupdf.open(path) as doc:
            n = doc.page_count
            wide = sum(p.rect.width > p.rect.height for p in doc)
            chars = sum(len(p.get_text()) for p in doc) // max(1, n)
        return f"PDF {n} trang, {wide} trang khổ ngang, trung bình {chars} ký tự mỗi trang."
    except Exception:
        return ""


def prompt_for(relpath, text, rules, image=False, hint=""):
    types = _type_labels(rules)
    specialties = _specialty_labels(rules)
    internal_types = [x for x in types if x.startswith("Tài liệu/")]
    lines = ["Bạn phân loại tài liệu học tập. Chỉ trả về một JSON object gồm type và specialty.",
             f"type phải đúng một trong: {json.dumps(types, ensure_ascii=False)}",
             f"specialty phải đúng một trong: {json.dumps(specialties, ensure_ascii=False)} hoặc chuỗi rỗng nếu không áp dụng.",
             "Nếu không đủ chắc chắn, trả về {\"type\":\"\",\"specialty\":\"\",\"uncertain\":true}.",
             "Cách phân biệt, xét theo thứ tự: "
             "(1) Bệnh án: chỉ khi là một bệnh án viết cho một bệnh nhân cụ thể (hành chính, lý do vào viện, bệnh sử, khám, chẩn đoán). Bài giảng có ca minh họa không phải bệnh án. "
             "(2) Pretest hoặc Test: chủ yếu là câu hỏi để làm bài. "
             "(3) CBL - Case: tên hoặc đường dẫn ghi CBL, case, tình huống. "
             "(4) Notes: ghi chú viết tay, hoặc tên/đường dẫn ghi note, ghi chép, tóm tắt của người học. "
             "(5) Textbook: sách, giáo trình, hướng dẫn chính thức dài của bộ hoặc hội. "
             "(6) Slide: MỌI tài liệu bài giảng còn lại trong thư mục môn hoặc bài, kể cả PDF khổ dọc, bài phát tay, tài liệu của giảng viên. Phân vân giữa Slide và Notes mà không thấy dấu hiệu ghi chú cá nhân thì chọn Slide.",
             "Chọn chuyên khoa chỉ khi có bằng chứng rõ trong tên/đường dẫn hoặc nội dung. Textbook thường để specialty rỗng.",
             f"Đường dẫn tương đối: {relpath}", f"Chữ đầu file:\n{text[:TEXT_LIMIT]}"]
    if hint:
        lines.append(hint)
    if image:
        lines.append("Đã đính kèm ảnh trang đầu PDF để hỗ trợ đọc tài liệu scan.")
    return "\n\n".join(lines)


def _model_call(server, prompt, image):
    if image:
        # Reuse the existing multimodal request shape and bounded token budget.
        import base64
        import urllib.request
        body = {"messages": [{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(image).decode()}},
            {"type": "text", "text": prompt}]}], "temperature": 0, "max_tokens": 160,
            "chat_template_kwargs": {"enable_thinking": False}}
        req = urllib.request.Request(server.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            answer = json.loads(r.read())["choices"][0]["message"].get("content", "")
        return re.sub(r"<think>.*?</think>", "", answer, flags=re.S).strip()
    return server.ask(prompt, max_tokens=160)


def parse_answer(raw, rules):
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        raise ValueError("JSON không tìm thấy")
    data = json.loads(match.group())
    kind, specialty = data.get("type"), data.get("specialty", "")
    if data.get("uncertain") or not isinstance(kind, str) or not isinstance(specialty, str):
        raise ValueError("model không chắc chắn")
    # Accept the short form ("Slide") of a nested label ("Tài liệu/Slide").
    kind = next((x for x in _type_labels(rules) if x == kind or x.split("/")[-1] == kind), kind)
    if kind not in _type_labels(rules) or specialty not in ["", *_specialty_labels(rules)]:
        raise ValueError("nhãn ngoài danh sách")
    if kind == "Tài liệu/Textbook":
        specialty = ""
    elif not specialty:
        raise ValueError("thiếu chuyên khoa")
    return kind, specialty


def _folder(kind, specialty):
    return kind if kind == "Tài liệu/Textbook" else f"{kind}/{specialty}"


def classify(rows, rules, server, limit=None, ids=None, include_placed=False, progress=print):
    selected = [r for r in rows if include_placed or r.get("needs_review") == "yes"]
    if ids:
        wanted = set(ids)
        selected = [r for r in selected if r.get("sha256") in wanted or r.get("source") in wanted or r.get("name") in wanted]
    if limit is not None:
        selected = selected[:limit]
    by_hash = {}
    for r in selected:
        by_hash.setdefault(r.get("sha256") or r["source"], []).append(r)
    cache_path = common.data_path("model_cache.json")
    cache = common.read_json(cache_path, {})
    for i, (key, group) in enumerate(by_hash.items(), 1):
        if key not in cache:
            row = group[0]
            try:
                text, image = extract(row["source"])
                rel = os.path.relpath(row["source"], os.path.dirname(os.path.commonpath([r["source"] for r in rows])))
                answer = _model_call(server, prompt_for(rel, text, rules, bool(image), describe(row["source"])), image)
                kind, specialty = parse_answer(answer, rules)
                cache[key] = {"type": kind, "specialty": specialty, "error": ""}
            except Exception as exc:
                cache[key] = {"type": "", "specialty": "", "error": f"{type(exc).__name__}: {exc}"}
            common.write_json(cache_path, cache)  # durable after every file/hash
        result = cache[key]
        for r in group:
            specialty = result.get("specialty", "")
            # Path rules are far more reliable than the model for specialty.
            if r.get("specialty_review") == "no" and r.get("specialty") and result.get("type") != "Tài liệu/Textbook":
                specialty = r["specialty"] if result.get("type") else ""
            r["model_type"] = result.get("type", "")
            r["model_specialty"] = specialty
            r["model_error"] = result.get("error", "")
            if not result.get("error") and result.get("type"):
                r["type"] = result["type"]
                r["specialty"] = specialty
                r["folder"] = _folder(r["type"], r["specialty"])
                r["type_review"] = "no"
                r["specialty_review"] = "no" if r["type"] != "Tài liệu/Textbook" else "no"
                r["needs_review"] = "no"
        if i % 20 == 0 or i == len(by_hash):
            progress(f"Đã xử lý {i}/{len(by_hash)} hash")
    return selected


def _expected(folder, dim):
    bits = folder.replace("\\", "/").split("/")
    if dim == "type":
        return "/".join(bits[:2]) if bits[0] == "Tài liệu" and len(bits) > 1 else bits[0]
    return "" if folder == "Tài liệu/Textbook" else (bits[-1] if len(bits) > 1 else "")


def score(rows, expected, root):
    keyed = {(os.path.normcase(os.path.normpath(r.get("Duong dan goc", ""))), common.nfc(r.get("Ten file", ""))): r.get("Thu muc moi", "") for r in expected}
    matched = []
    for r in rows:
        key = (os.path.normcase(os.path.normpath(os.path.relpath(r["source"], root))), common.nfc(r["name"]))
        if key in keyed:
            matched.append((r, keyed[key]))
    halves = {}
    for r, _ in matched:
        digest = r.get("sha256") or r["source"]
        halves.setdefault(digest, int(hashlib.sha256(digest.encode()).hexdigest(), 16) % 2)
    out = {}
    for dim in ("type", "specialty"):
        out[dim] = {}
        for split, half in (("dev", 0), ("holdout", 1)):
            subset = [(r, actual) for r, actual in matched if halves[r.get("sha256") or r["source"]] == half]
            placed = [(r, actual) for r, actual in subset if r.get("model_error") == "" and r.get("model_type")]
            right = sum((r.get("model_type") if dim == "type" else r.get("model_specialty", "")) == _expected(actual, dim) for r, actual in placed)
            out[dim][split] = {"matched": len(subset), "placed": len(placed), "correct": right,
                               "review": len(subset) - len(placed), "accuracy": right / len(placed) if placed else 0,
                               "review_rate": (len(subset) - len(placed)) / len(subset) if subset else 0}
    return out


def compare_law(rows, expected, root):
    keyed = {(os.path.normcase(os.path.normpath(r.get("Duong dan goc", ""))), common.nfc(r.get("Ten file", ""))): r.get("Thu muc moi", "") for r in expected}
    out = {"different": 0, "model_correct": 0, "law_correct": 0, "count": 0}
    for r in rows:
        if r.get("law_needs_review", r.get("needs_review")) != "no":
            continue
        key = (os.path.normcase(os.path.normpath(os.path.relpath(r["source"], root))), common.nfc(r["name"]))
        if key not in keyed:
            continue
        actual = keyed[key]
        model_dest = _folder(r.get("model_type", ""), r.get("model_specialty", ""))
        if r.get("model_type") and model_dest != r.get("law_folder", r.get("original_folder", "")):
            out["different"] += 1
            out["count"] += 1
            out["model_correct"] += model_dest == actual
            out["law_correct"] += r.get("law_folder", r.get("original_folder", "")) == actual
    return out


def main(argv=None, server_factory=None, description=None):
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("--score", metavar="CSV")
    ap.add_argument("--include-placed", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--ids", nargs="*", help="sha256, source path, or filename")
    args = ap.parse_args(argv)
    rules = common.profile().get("sort_rules", {})
    rows = common.read_csv(common.data_path("sort_map.csv"))
    if not rows:
        ap.error("không có data/sort_map.csv")
    root = os.path.commonpath([os.path.dirname(r["source"]) for r in rows])
    # Preserve original law output for comparison and cache results without overwriting sort_map.csv.
    for r in rows:
        r["law_folder"] = r.get("folder", "")
        r["law_needs_review"] = r.get("needs_review", "yes")
        r.setdefault("model_type", "")
        r.setdefault("model_specialty", "")
        r["model_error"] = ""
    with (server_factory or vlm.Server)(common.load_config()["vlm"], log_path=os.devnull) as server:
        classify(rows, rules, server, args.limit, args.ids, args.include_placed)
    common.write_csv(common.data_path("model_map.csv"), rows, FIELDS + ["model_type", "model_specialty"])
    print(f"Đã xử lý; cần xem: {sum(r.get('needs_review') != 'no' for r in rows)}")
    if args.score:
        expected = common.read_csv(args.score)
        result = score([r for r in rows if args.include_placed or r["law_needs_review"] == "yes"], expected, root)
        for dim, splits in result.items():
            for split, m in splits.items():
                print(f"{dim}/{split}: đúng {m['correct']}/{m['placed']} ({m['accuracy']:.1%}); cần xem {m['review']}/{m['matched']} ({m['review_rate']:.1%})")
        if args.include_placed:
            comp = compare_law(rows, expected, root)
            print(f"Khác luật: {comp['different']}; model đúng {comp['model_correct']}/{comp['count']}; luật đúng {comp['law_correct']}/{comp['count']}")


if __name__ == "__main__":
    main()
