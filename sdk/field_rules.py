"""Shared v1 contract checks for tools and manifest discovery. Standard library only."""

import json
from difflib import get_close_matches
from functools import lru_cache
from pathlib import Path


class UnknownFieldError(ValueError):
    pass


@lru_cache(maxsize=1)
def catalog():
    path = Path(__file__).with_name("FIELD_CATALOG.json")
    return json.loads(path.read_text(encoding="utf-8"))


def unknown(name, choices):
    matches = get_close_matches(str(name), choices, n=3, cutoff=0.6)
    hint = " Did you mean " + ", ".join(matches) + "?" if matches else ""
    return UnknownFieldError(f"Unknown field {name!r}.{hint}")


def validate_fields(names):
    if isinstance(names, (str, bytes, set, dict)):
        raise TypeError("Use an ordered list of target field names")
    fields = list(names)
    valid = catalog()["target_fields"]
    for name in fields:
        if not isinstance(name, str) or name not in valid:
            raise unknown(name, valid)
    if len(set(fields)) != len(fields):
        raise ValueError("Duplicate field in projection")
    return fields


def validate_table(name):
    tables = catalog()["tables"]
    if name not in tables:
        raise ValueError(
            f"Unknown or unavailable table {name!r}. Similar tables: {get_close_matches(name, tables)}"
        )
