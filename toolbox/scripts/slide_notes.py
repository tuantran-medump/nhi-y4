"""Phân Slide/Notes qua gate. Dùng --all hoặc --list-docx để xuất TSV chuyển Word."""
import argparse
import base64
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import common, sort_maps
from lib.gate import endpoint

LABELS = {"slide": "Slide sạch", "slide_ghi_chu": "Slide kèm ghi chú", "notes": "Notes"}
SLIDE_NOTES = {"Slide", "Notes"}
WORD = {".doc", ".docx"}
PROMPT = (
    'Phân tài liệu thành đúng một loại. "slide": slide hoặc văn bản đánh máy không có ghi chú thêm. '
    '"slide_ghi_chu": slide/văn bản đánh máy có viết tay, chữ chèn, khoanh, gạch chân hoặc tô màu của người học. '
    '"notes": chủ yếu là chữ hoặc hình vẽ tay, không dựa trên slide hay văn bản có sẵn. '
    'Chữ màu và khung trong thiết kế gốc không phải ghi chú. '
    'Chỉ trả JSON: {"loai": "...", "dau_hieu": "một câu ngắn nói đã thấy gì"}'
)


def sample_indices(count):
    return sorted({round(i * (count - 1) / 3) for i in range(4)}) if count else []


def parse_result(text):
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError("Model không trả JSON.")
    result = json.loads(match.group())
    if result.get("loai") not in LABELS:
        raise ValueError("Model trả nhãn không hợp lệ.")
    return result


def select_candidates(manifest, combined, source_root, include_all):
    old = {}
    for row in manifest:
        relative = Path(row["path"])
        path = source_root / "Tài liệu" / relative
        if not path.exists():
            path = source_root / relative
        old[row["sha256"]] = (row["code"], Path(row["folder"].replace("\\", "/")).name, path)
    new = {row["sha256"]: row for row in combined}
    for digest in sorted(old.keys() | new.keys()):
        row = new.get(digest, {})
        code, previous, path = old[digest] if digest in old else ("—", "—", Path(row["source"]))
        parts = row.get("folder", "").split("/")
        current = parts[1] if parts[0] == "Tài liệu" and len(parts) > 1 else parts[0]
        kinds = {previous, current}
        if kinds == SLIDE_NOTES or (include_all and kinds & SLIDE_NOTES):
            yield code, previous, current, digest, path


def docx_tsv(candidates, pdf_dir):
    return "".join(f"{path.resolve()}\t{(pdf_dir / (digest + '.pdf')).resolve()}\r\n"
                   for _, _, _, digest, path in candidates if path.suffix.lower() in WORD)


def ask(path, url):
    import pymupdf

    parts = []
    with pymupdf.open(path) as doc:
        for index in sample_indices(doc.page_count):
            page = doc[index]
            scale = min(2.0, 800 / max(page.rect.width, page.rect.height))
            image = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
            uri = "data:image/jpeg;base64," + base64.b64encode(image.tobytes("jpg")).decode()
            parts.append({"type": "image_url", "image_url": {"url": uri}})
    if not parts:
        raise ValueError("Không có trang để phân loại.")
    parts.append({"type": "text", "text": PROMPT})
    body = {"messages": [{"role": "user", "content": parts}], "temperature": 0,
            "max_tokens": 300, "chat_template_kwargs": {"enable_thinking": False}}
    request = urllib.request.Request(url, json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        text = json.load(response)["choices"][0]["message"]["content"]
    return parse_result(text)


def review_html(candidates, cache):
    escape = html.escape
    out = ['<!doctype html><meta charset="utf-8"><title>Slide / Notes</title>',
           '<h1>Kết quả phân loại Slide / Notes</h1>',
           '<table><thead><tr><th>Mã</th><th>File</th><th>Loại cũ</th><th>Loại mới</th>'
           '<th>Kết quả</th><th>Dấu hiệu</th></tr></thead><tbody>']
    for code, previous, current, digest, path in candidates:
        result = cache[digest]
        out.append(f'<tr><td>{escape(code)}</td><td><a href="{escape(path.resolve().as_uri())}">'
                   f'{escape(path.name)}</a></td><td>{escape(previous)}</td><td>{escape(current)}</td>'
                   f'<td>{escape(LABELS.get(result.get("loai"), "Không phân được"))}</td>'
                   f'<td>{escape(str(result.get("dau_hieu") or result.get("loi", "")))}</td></tr>')
    return "\n".join(out + ["</tbody></table>"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Gồm mọi nguồn đang hoặc sẽ là Slide/Notes.")
    parser.add_argument("--list-docx", action="store_true")
    parser.add_argument("--map", help="CSV ghép sẵn. Mặc định ghép bản luật và model.")
    parser.add_argument("--model-map", help="Mặc định data/model_map.csv.")
    parser.add_argument("--manifest", default=common.data_path("manifest.csv"))
    parser.add_argument("--source-root", help="Mặc định source_root trong hồ sơ.")
    args = parser.parse_args()
    config = common.load_config()
    home = Path(common.home())
    pdf_dir = home / "docx-pdf"
    candidates = list(select_candidates(common.read_csv(args.manifest),
                                       sort_maps.load_map(args.map, args.model_map),
                                       Path(args.source_root or config["source_root"]), args.all))
    if args.list_docx:
        pdf_dir.mkdir(parents=True, exist_ok=True)
        (home / "docx.tsv").write_bytes(docx_tsv(candidates, pdf_dir).encode("utf-16"))
        return
    cache_path = home / "slide_notes.json"
    cache = common.read_json(cache_path, {})
    url = None
    for _, _, _, digest, path in candidates:
        if cache.get(digest, {}).get("loai") in LABELS:
            continue
        ext = path.suffix.lower()
        if ext in {".ppt", ".pptx"}:
            cache[digest] = {"loai": "slide", "dau_hieu": "PowerPoint"}
        else:
            image = pdf_dir / (digest + ".pdf") if ext in WORD else path
            if image.suffix.lower() not in {".pdf", ".png", ".jpg", ".jpeg"} or not image.is_file():
                cache[digest] = {"loi": "Không có bản PDF hoặc ảnh."}
            else:
                url = url or endpoint(config)
                try:
                    cache[digest] = ask(image, url)
                except (OSError, ValueError, KeyError, IndexError, RuntimeError) as exc:
                    cache[digest] = {"loi": type(exc).__name__}
        common.write_json(cache_path, cache)
    common.write_text(home / "soat-slide-notes.html", review_html(candidates, cache))
    print(f"{len(candidates)} nguồn trong báo cáo.")


if __name__ == "__main__":
    main()
