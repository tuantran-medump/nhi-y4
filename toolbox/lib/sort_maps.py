"""Select one classification per digest, preferring the rule-based result."""
from pathlib import Path

from lib import common


def combined_rows(law, model):
    by_model = {}
    for row in model:
        if row.get("folder") and row.get("model_type") and row.get("needs_review") != "yes":
            by_model.setdefault(row["sha256"], row["folder"])
    by_law = {}
    for row in law:
        if row.get("folder") and row.get("needs_review") == "no":
            by_law.setdefault(row["sha256"], row["folder"])
    result = {}
    for row in law:
        digest = row["sha256"]
        folder = by_law.get(digest) or by_model.get(digest, "")
        result.setdefault(digest, {**row, "folder": folder})
    return list(result.values())


def load_map(explicit_map=None, model_map=None):
    if explicit_map:
        return common.read_csv(explicit_map)
    law = Path(common.data_path("sort_map.csv"))
    if not law.is_file():
        raise FileNotFoundError(law)
    return combined_rows(common.read_csv(law),
                         common.read_csv(model_map or common.data_path("model_map.csv")))
