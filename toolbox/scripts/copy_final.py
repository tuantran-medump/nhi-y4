"""Áp bản xếp cuối vào --dest, giữ những file đã chuyển tay."""
import argparse
import os
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import common, sort_maps
from lib.file_copy import available_names, copy_exclusive, sha256

VISUAL_FOLDERS = {"slide": "Slide", "slide_ghi_chu": "Slide kèm ghi chú", "notes": "Notes"}


def final_folder(folder, visual_label):
    parts = PurePosixPath(folder).parts
    if len(parts) >= 2 and parts[0] == "Tài liệu" and parts[1] in {"Slide", "Notes"}:
        if visual_label in VISUAL_FOLDERS:
            return "/".join((parts[0], VISUAL_FOLDERS[visual_label], *parts[2:]))
    return folder


def copy_final(rows, law_rows, visual, destination):
    destination = Path(destination).resolve()
    law = {row["sha256"]: row["folder"] for row in reversed(law_rows)
           if row["needs_review"] == "no"}
    wanted = {row["sha256"] for row in rows if row["folder"]}
    disk = {}
    for path in sorted(destination.rglob("*")):
        if path.is_file() and not path.is_symlink():
            digest = sha256(path)
            if digest in wanted:
                disk.setdefault(digest, path)
    log = []
    left = []
    for row in rows:
        digest = row["sha256"]
        folder = final_folder(row["folder"], visual.get(digest, {}).get("loai"))
        if not folder:
            left.append(row["source"])
            continue
        current = disk.get(digest)
        if current:
            current_folder = current.parent.relative_to(destination).as_posix()
            if current_folder == folder:
                continue
            if current_folder != law.get(digest):
                log.append(dict(viec="giu_vi_da_chuyen_tay", tu=current, den=folder))
                continue
        target_dir = (destination / folder).resolve()
        name = current.name if current else row["name"]
        if not target_dir.is_relative_to(destination) or Path(name).name != name:
            raise ValueError("Tên hoặc thư mục đích nằm ngoài cây xếp.")
        target_dir.mkdir(parents=True, exist_ok=True)
        source = current or Path(row["source"])
        for target in available_names(target_dir / name):
            try:
                if current and os.name == "nt":
                    current.rename(target)
                elif current:
                    # An exclusive link reserves the destination before removing the old name.
                    target.hardlink_to(current)
                    current.unlink()
                else:
                    copy_exclusive(source, target)
            except FileExistsError:
                continue
            break
        log.append(dict(viec="chuyen" if current else "chep", tu=source, den=target))
        disk[digest] = target
    return log, left


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", required=True)
    parser.add_argument("--map", help="CSV ghép sẵn. Mặc định ghép bản luật và model.")
    parser.add_argument("--model-map", help="Mặc định data/model_map.csv.")
    parser.add_argument("--visual", default=str(Path(common.home()) / "slide_notes.json"))
    args = parser.parse_args()
    log, left = copy_final(sort_maps.load_map(args.map, args.model_map),
                           common.read_csv(common.data_path("sort_map.csv")),
                           common.read_json(args.visual, {}), args.dest)
    common.write_csv(Path(common.home()) / "copy_final_log.csv", log, ["viec", "tu", "den"])
    common.write_text(Path(common.home()) / "can_xem.txt", "\n".join(left))
    print(f"{len(log)} thao tác, {len(left)} cần xem.")


if __name__ == "__main__":
    main()
