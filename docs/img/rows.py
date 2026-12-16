"""The test rows of tests/data/<code>.tsv, read for the figures and the support table of docs/coverage.md."""
import csv
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "tests" / "data"
SILVER = re.compile(r"\bsilver\b", re.I)


def read_rows(code: str) -> list[dict]:
    with open(DATA / f"{code}.tsv", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))


def codes() -> list[str]:
    return sorted(path.stem for path in DATA.glob("*.tsv"))


def silver(row: dict) -> bool:
    """A row is silver when its source column holds the word `silver`, in any case."""
    return bool(SILVER.search(row["source"]))


def policy(row: dict) -> bool:
    """A row is policy when its source column is `policy` or starts with `policy:`."""
    return row["source"] == "policy" or row["source"].startswith("policy:")


def checked(row: dict) -> bool:
    return row["checked_by"] != "unchecked"
