"""The sentence rows of tests/data: expected values from a cited source, never from a run of the code."""
import re
from importlib.resources import files

import pytest

from tests.conftest import DATA, KNOWN_ISSUES, row_params, rows
from tests.known_limits import known_limit
from text2spoken import Form, normalize, supports

CODES = sorted(p.stem for p in DATA.glob("*.tsv"))
LANG_FILES = sorted(e.name[:-3] for e in files("text2spoken.lang").iterdir()
                    if e.name.endswith(".py") and not e.name.startswith("_"))
ROWS = [row for code in CODES for row in rows(code)]


def test_every_language_file_has_rows():
    assert LANG_FILES == CODES


MARKED = [pytest.param(row, marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason=KNOWN_ISSUES[row["id"]])
                       if row["id"] in KNOWN_ISSUES else ()) for row in ROWS]


@pytest.mark.parametrize("row", MARKED, ids=[r["id"] for r in ROWS])
def test_row(row):
    assert normalize(row["text"], row["tag"], row_params(row)) == row["expected"]


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_row_is_idempotent(row):
    """Section 11. A row that pins a known limit of docs/second-pass.md is one of the cases of tests/known_limits.py."""
    params = row_params(row)
    once = normalize(row["text"], row["tag"], params)
    if "docs/second-pass.md limit" in row["source"]:
        assert known_limit(row["text"], row["tag"], params)
    else:
        assert normalize(once, row["tag"], params) == once


@pytest.mark.parametrize("code", CODES)
def test_rows_cover_every_form_and_variety(code):
    from text2spoken.core.language import language_file

    table = rows(code)
    language = language_file(code)
    # A LEXICON row needs a lexicon in its params, which row_params does not give.
    assert {r["form"] for r in table} >= {str(f) for f in supports(code).forms - {Form.LEXICON}}
    assert {r["tag"] for r in table} >= {v.tag for v in language.varieties}
    unread = {r["text"] for r in table if r["text"] == r["expected"]}
    for written in ("16:9", "3:16", "#decade", "13/13/2024"):
        assert any(written in text for text in unread), written


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_row_cites_a_source(row):
    assert row["source"].strip() and row["checked_by"].strip()


UNFETCHED = re.compile(r"from memory|not fetched|was not opened", re.IGNORECASE)
UNFETCHED_IDS = (DATA / "unfetched_sources.txt").read_text(encoding="utf-8").split()
LIMIT = 142  # Rows whose source the author did not fetch. Only goes down.


def test_unfetched_sources_only_shrink():
    unfetched = {r["id"] for r in ROWS if UNFETCHED.search(r["source"])}
    listed = set(UNFETCHED_IDS)
    assert UNFETCHED_IDS == sorted(UNFETCHED_IDS) and len(listed) == len(UNFETCHED_IDS), "the list is sorted, no repeats"
    assert not unfetched - listed, f"rows with an unfetched source that the list lacks: {sorted(unfetched - listed)}"
    assert not listed - unfetched, f"listed ids that no longer have an unfetched source: {sorted(listed - unfetched)}"
    assert len(listed) <= LIMIT


POLICY_ROWS = {"de": 2, "es": 10, "fr": 6, "it": 91, "mwl": 11, "pt": 188, "ru": 24}
"""The rows that pin a decision of the library, by file. A file that is not listed has none."""


def is_policy(source: str) -> bool:
    return source == "policy" or source.startswith("policy:")


@pytest.mark.parametrize("code", CODES)
def test_policy_rows_are_counted(code):
    assert sum(is_policy(r["source"]) for r in rows(code)) == POLICY_ROWS.get(code, 0)


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_policy_rows_are_not_unfetched_and_no_source_starts_with_design_choice(row):
    """No policy row is in the unfetched guard, and no source cell starts with `design choice` or `loan, design choice`."""
    assert not (is_policy(row["source"]) and row["id"] in UNFETCHED_IDS)
    assert not row["source"].startswith(("design choice", "loan, design choice"))
