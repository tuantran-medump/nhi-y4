"""Helpers for copying source files without replacing existing files."""
import hashlib
import shutil
from pathlib import Path


def sha256(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def copy_exclusive(source, target):
    """Copy to a new file and remove a partial copy if reading fails."""
    with open(source, "rb") as src:
        dst = open(target, "xb")
        try:
            with dst:
                shutil.copyfileobj(src, dst)
            shutil.copystat(source, target)
        except BaseException:
            Path(target).unlink()
            raise


def available_names(path):
    path = Path(path)
    yield path
    index = 2
    while True:
        yield path.with_name(f"{path.stem} ({index}){path.suffix}")
        index += 1
