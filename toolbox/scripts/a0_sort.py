"""A0: conservative, profile-driven file sorting. Source files are only read."""
import argparse
import hashlib
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import common

FIELDS = ["folder", "name", "source", "rule", "needs_review", "sha256", "size", "mtime_ns", "duplicate"]


def plan(root: str, rules: list[dict], exclude_dirs: list[str] | None = None) -> list[dict]:
    excluded = set(exclude_dirs or [])
    files = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in excluded]
        dirs.sort()
        for name in sorted(names, key=common.nfc):
            path = os.path.join(base, name)
            rel = os.path.relpath(path, root)
            hits = [(r["folder"], r["id"]) for r in rules
                    if any(common.nfc(k).casefold() in common.nfc(rel).casefold()
                           for k in r.get("keywords", []) if k)]
            destinations = {d for d, _ in hits}
            uncertain = len(destinations) != 1
            folder = next(iter(destinations)) if not uncertain else ""
            rule = ";".join(sorted({i for _, i in hits}))
            h = hashlib.sha256()
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            st = os.stat(path)
            files.append({"folder": folder, "name": name, "source": os.path.abspath(path), "rule": rule,
                          "needs_review": "yes" if uncertain else "no", "sha256": h.hexdigest(),
                          "size": st.st_size, "mtime_ns": st.st_mtime_ns, "duplicate": ""})
    first = {}
    for row in files:
        key = (row["sha256"], row["size"])
        row["duplicate"] = first.get(key, "")
        first.setdefault(key, row["source"])
    return files


def apply(rows: list[dict], destination: str) -> int:
    copied = set()
    count = 0
    for row in rows:
        if row["needs_review"] == "yes" or row["duplicate"]:
            continue
        target_dir = os.path.join(destination, row["folder"])
        os.makedirs(target_dir, exist_ok=True)
        target = os.path.join(target_dir, row["name"])
        if os.path.exists(target):
            continue
        shutil.copy2(row["source"], target)
        copied.add(row["sha256"])
        count += 1
    return count


def score(rows: list[dict], expected: list[dict], root: str) -> dict:
    keyed = {(os.path.normcase(os.path.normpath(r["Duong dan goc"])), common.nfc(r["Ten file"])): r["Thu muc moi"] for r in expected}
    expected_dest = {}
    matched = []
    for row in rows:
        rel = os.path.normcase(os.path.normpath(os.path.relpath(row["source"], root)))
        key = (rel, common.nfc(row["name"]))
        if key in keyed:
            expected_dest[id(row)] = keyed[key]
            matched.append(row)
    placed = [r for r in matched if r["needs_review"] == "no"]
    correct = sum(r["folder"] == expected_dest[id(r)] for r in placed)
    reviewed = sum(r["needs_review"] == "yes" for r in matched)
    return {"matched": len(matched), "correct": correct, "placed": len(placed), "review": reviewed,
            "accuracy": correct / len(placed) if placed else 0, "review_rate": reviewed / len(matched) if matched else 0}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", help="Thư mục nguồn chỉ đọc")
    ap.add_argument("--apply", metavar="DEST")
    ap.add_argument("--score", metavar="CSV")
    args = ap.parse_args()
    profile = common.profile()
    root = args.root or profile["source_root"]
    rows = plan(root, profile.get("sort_rules", []), profile.get("exclude_dirs", []))
    common.write_csv(common.data_path("sort_map.csv"), rows, FIELDS)
    if args.apply:
        print(f"Đã chép {apply(rows, args.apply)} file (không ghi đè).")
    if args.score:
        result = score(rows, common.read_csv(args.score), root)
        print(f"Khớp {result['matched']}; đúng {result['correct']}/{result['placed']} ({result['accuracy']:.1%}); cần xem {result['review']}/{result['matched']} ({result['review_rate']:.1%})")
    print(f"{len(rows)} file; cần xem: {sum(r['needs_review'] == 'yes' for r in rows)}")


if __name__ == "__main__":
    main()
