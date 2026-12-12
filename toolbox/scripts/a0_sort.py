"""A0: conservative, profile-driven file sorting. Source files are only read."""
import argparse
import os
import re
import sys
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import common
from lib.file_copy import available_names, copy_exclusive, sha256

FIELDS = ["folder", "name", "source", "rule", "type", "specialty", "type_review", "specialty_review",
          "needs_review", "sha256", "size", "mtime_ns", "duplicate"]


def _keyword_hits(value: str, keywords: list[str]) -> bool:
    value = common.nfc(value).casefold()
    return any(re.search(r"(?<!\w)" + re.escape(common.nfc(k).casefold()) + r"(?!\w)", value)
               for k in keywords if k)


def _type_for(path: str, name: str, rules: list[dict]) -> tuple[str, str]:
    rel = common.nfc(path).replace("\\", "/")
    ext = os.path.splitext(name)[1].casefold()
    # Explicit source categories take precedence over document format cues.
    explicit = [r for r in rules if r.get("category") and _keyword_hits(rel, r.get("keywords", []))]
    categories = {r["folder"]: r for r in explicit}
    if len(categories) == 1:
        rule = next(iter(categories.values()))
        return rule["folder"], rule["id"]
    if len(categories) > 1:
        return "", ";".join(sorted(r["id"] for r in categories.values()))
    candidates = []
    for rule in rules:
        if rule.get("category"):
            continue
        matched = _keyword_hits(rel, rule.get("keywords", []))
        if ext in rule.get("extensions", []):
            matched = True
        if rule.get("pdf_landscape") and ext == ".pdf" and _is_landscape(path):
            matched = True
        if matched:
            candidates.append(rule)
    by_folder = {r["folder"]: r for r in candidates}
    if len(by_folder) == 1:
        rule = next(iter(by_folder.values()))
        return rule["folder"], rule["id"]
    return "", ";".join(sorted(r["id"] for r in by_folder.values()))


def _is_landscape(path: str) -> bool:
    try:
        import pymupdf
        with pymupdf.open(path) as doc:
            return bool(doc.page_count) and sum(p.rect.width > p.rect.height for p in doc) >= max(1, doc.page_count * 0.6)
    except Exception:
        return False


def _specialty_for(path: str, rules: list[dict]) -> tuple[str, str]:
    rel = common.nfc(path).replace("\\", "/")
    hits = [r for r in rules if _keyword_hits(rel, r.get("keywords", []))]
    values = {r["specialty"]: r for r in hits}
    if len(values) == 1:
        rule = next(iter(values.values()))
        return rule["specialty"], rule["id"]
    return "", ";".join(sorted(r["id"] for r in values.values()))


def plan(root: str, rules: list[dict] | dict, exclude_dirs: list[str] | None = None) -> list[dict]:
    # Legacy flat rules remain accepted by tests and existing callers.
    type_rules = rules.get("type_rules", []) if isinstance(rules, dict) else rules
    specialty_rules = rules.get("specialty_rules", []) if isinstance(rules, dict) else []
    excluded = set(exclude_dirs or [])
    files = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in excluded]
        dirs.sort()
        for name in sorted(names, key=common.nfc):
            path = os.path.join(base, name)
            rel = os.path.relpath(path, root)
            if isinstance(rules, dict):
                kind, type_rule = _type_for(rel, name, type_rules)
                specialty, specialty_rule = _specialty_for(rel, specialty_rules)
                # Textbooks intentionally have no specialty component.
                if kind == "Tài liệu/Textbook":
                    folder = kind
                    type_review, specialty_review = False, False
                else:
                    type_review, specialty_review = not kind, not specialty
                    folder = f"{kind}/{specialty}" if not type_review and not specialty_review else ""
                uncertain = type_review or specialty_review
                rule = ";".join(x for x in (type_rule, specialty_rule) if x)
                type_value, specialty_value = kind, specialty
            else:
                hits = [(r["folder"], r["id"]) for r in type_rules
                        if any(common.nfc(k).casefold() in common.nfc(rel).casefold()
                               for k in r.get("keywords", []) if k)]
                destinations = {d for d, _ in hits}
                uncertain = len(destinations) != 1
                folder = next(iter(destinations)) if not uncertain else ""
                rule = ";".join(sorted({i for _, i in hits}))
                type_value, specialty_value = "", ""
                type_review = specialty_review = uncertain
            digest = sha256(path)
            st = os.stat(path)
            files.append({"folder": folder, "name": name, "source": os.path.abspath(path), "rule": rule,
                          "type": type_value, "specialty": specialty_value,
                          "type_review": "yes" if type_review else "no",
                          "specialty_review": "yes" if specialty_review else "no",
                          "needs_review": "yes" if uncertain else "no", "sha256": digest,
                          "size": st.st_size, "mtime_ns": st.st_mtime_ns, "duplicate": ""})
    first = {}
    for row in files:
        key = (row["sha256"], row["size"])
        row["duplicate"] = first.get(key, "")
        first.setdefault(key, row["source"])
    return files


def apply(rows: list[dict], destination: str, log_path=None) -> int:
    destination = Path(destination).resolve()
    log_path = log_path or destination.with_name(destination.name + "_apply_log.csv")
    wanted = {row["sha256"] for row in rows if row["needs_review"] == "no"}
    sizes = {int(row["size"]) for row in rows if row["sha256"] in wanted}
    placed = {}
    for folder, dirs, names in os.walk(destination):
        dirs.sort()
        for name in sorted(names):
            path = Path(folder) / name
            if path.is_file() and path.stat().st_size in sizes:
                digest = sha256(path)
                if digest in wanted:
                    placed.setdefault(digest, path)

    log = []
    count = 0
    for row in rows:
        digest = row["sha256"]
        target = placed.get(digest, "")
        action = "skipped"
        if row["needs_review"] == "yes":
            reason = "needs_review"
        elif target:
            reason = "content_already_present"
        else:
            target_dir = destination / row["folder"]
            target_dir.mkdir(parents=True, exist_ok=True)
            preferred = target_dir / row["name"]
            for target in available_names(preferred):
                if target.is_symlink() or target.is_dir():
                    continue
                try:
                    copy_exclusive(row["source"], target)
                except FileExistsError:
                    if sha256(target) == digest:
                        reason = "content_already_present"
                        break
                    continue
                action = "copied"
                reason = "name_collision" if target != preferred else "classified"
                count += 1
                break
            placed[digest] = target
        log.append(dict(source=row["source"], target=str(target), sha256=digest,
                        action=action, reason=reason))
    common.write_csv(os.path.abspath(log_path), log, ["source", "target", "sha256", "action", "reason"])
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
    dimensions = {}
    for key in ("type", "specialty"):
        dim_placed = [r for r in matched if r.get(f"{key}_review", r["needs_review"]) == "no" and
                      (r.get(key) is not None or r["needs_review"] == "no")]
        dim_correct = 0
        for r in dim_placed:
            predicted = r.get(key)
            actual = expected_dest[id(r)]
            if predicted is None:
                predicted = ("/".join(r["folder"].split("/")[:2]) if r["folder"].startswith("Tài liệu/") else r["folder"].split("/")[0]) if key == "type" else ("" if r["folder"] == "Tài liệu/Textbook" else r["folder"].split("/")[-1])
            expected = ("/".join(actual.split("/")[:2]) if actual.startswith("Tài liệu/") else actual.split("/")[0]) if key == "type" else ("" if actual == "Tài liệu/Textbook" else actual.split("/")[-1])
            dim_correct += predicted == expected
        dim_review = sum(r.get(f"{key}_review", r["needs_review"]) == "yes" for r in matched)
        dimensions[key] = {"correct": dim_correct, "placed": len(dim_placed), "review": dim_review,
                           "matched": len(matched), "accuracy": dim_correct / len(dim_placed) if dim_placed else 0,
                           "review_rate": dim_review / len(matched) if matched else 0}
    return {"matched": len(matched), "correct": correct, "placed": len(placed), "review": reviewed,
            "accuracy": correct / len(placed) if placed else 0, "review_rate": reviewed / len(matched) if matched else 0,
            "dimensions": dimensions}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", help="Thư mục nguồn chỉ đọc")
    ap.add_argument("--apply", metavar="DEST")
    ap.add_argument("--score", metavar="CSV")
    args = ap.parse_args()
    profile = common.profile()
    root = args.root or profile["source_root"]
    sort_rules = profile.get("sort_rules", {})
    rows = plan(root, sort_rules, profile.get("exclude_dirs", []))
    common.write_csv(common.data_path("sort_map.csv"), rows, FIELDS)
    if args.apply:
        log_path = common.data_path("sort_apply_log.csv")
        print(f"Đã chép {apply(rows, args.apply, log_path)} file. Log: {log_path}")
    if args.score:
        result = score(rows, common.read_csv(args.score), root)
        print(f"Khớp {result['matched']}; đúng {result['correct']}/{result['placed']} ({result['accuracy']:.1%}); cần xem {result['review']}/{result['matched']} ({result['review_rate']:.1%})")
        for dimension, metrics in result["dimensions"].items():
            print(f"{dimension}: đúng {metrics['correct']}/{metrics['placed']} ({metrics['accuracy']:.1%}); cần xem {metrics['review']}/{metrics['matched']} ({metrics['review_rate']:.1%})")
    print(f"{len(rows)} file; cần xem: {sum(r['needs_review'] == 'yes' for r in rows)}")


if __name__ == "__main__":
    main()
