"""Chép các trang OCR khớp SHA-256 từ --old-home sang kho đang chọn."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import common
from lib.file_copy import copy_exclusive


def best_sources(rows, pages):
    best = {}
    for row in rows:
        digest = row["sha256"]
        count = len(pages(row["code"]))
        if digest and count > best.get(digest, (0, ""))[0]:
            best[digest] = (count, row["code"])
    return {digest: code for digest, (_, code) in best.items()}


def reuse(old_home, new_home):
    old_home, new_home = Path(old_home).resolve(), Path(new_home).resolve()
    if old_home == new_home or old_home in new_home.parents:
        raise ValueError("Kho đích phải nằm ngoài kho cũ.")
    old_manifest = old_home / "data" / "manifest.csv"
    new_manifest = new_home / "data" / "manifest.csv"
    for manifest in (old_manifest, new_manifest):
        if not manifest.is_file():
            raise FileNotFoundError(manifest)

    def pages(code):
        return sorted((old_home / "kho" / code).glob("p[0-9][0-9][0-9][0-9]*.txt"))

    old = best_sources(common.read_csv(old_manifest), pages)
    log = []
    copied = 0
    for row in common.read_csv(new_manifest):
        code = old.get(row["sha256"])
        if code is None:
            log.append({"new": row["code"], "old": "", "copied": 0})
            continue
        destination = new_home / "kho" / row["code"]
        destination.mkdir(parents=True, exist_ok=True)
        count = 0
        for page in pages(code):
            try:
                copy_exclusive(page, destination / page.name)
            except FileExistsError:
                continue
            count += 1
        copied += count
        log.append({"new": row["code"], "old": code, "copied": count})
    common.write_csv(new_home / "reuse_log.csv", log, ["new", "old", "copied"])
    return copied


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old-home", required=True)
    parser.add_argument("--new-home", default=common.home(), help="Mặc định NHI_TOOLBOX_HOME.")
    args = parser.parse_args()
    print(f"Đã chép {reuse(args.old_home, args.new_home)} trang.")


if __name__ == "__main__":
    main()
