"""Dùng chung vị trí khớp cho chữ B1 và vùng cần che trên PDF B2."""
import os
import re
import unicodedata

from lib import common


def _fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
                   if not unicodedata.combining(c))


def load_pattern() -> re.Pattern | None:
    path = os.environ.get("NHI_PHI_LIST")
    if not path:
        return None
    names = {_fold(s.strip()) for s in common.read_text(path).lstrip("\ufeff").splitlines() if s.strip()}
    parts = [r"(?P<date>(?<!\d)\d{2}/\d{2}/(?:\d{4}|\d{2})(?!\d))"]
    for name in sorted(names, key=len, reverse=True):
        parts.append(r"(?<!\w)" + r"\s+".join(map(re.escape, name.split())) + r"(?!\w)")
    return re.compile("|".join(parts))


def matches(text: str, pattern: re.Pattern | None):
    if pattern is None:
        return
    # Giữ chỉ số gốc cả khi dấu thanh là ký tự riêng.
    folded = [_fold(c) for c in text]
    offsets = [i for i, s in enumerate(folded) for _ in s] + [len(text)]
    for m in pattern.finditer("".join(folded)):
        yield offsets[m.start()], offsets[m.end()], "[ngày]" if m.lastgroup else "[đã che]"


def mask(text: str, pattern: re.Pattern | None, *, keep_lines: bool = False) -> tuple[str, int]:
    pieces, pos, count = [], 0, 0
    for start, end, replacement in matches(text, pattern):
        pieces.extend((text[pos:start], replacement))
        if keep_lines:
            pieces.append("\n" * text.count("\n", start, end))
        pos, count = end, count + 1
    return "".join(pieces) + text[pos:], count
