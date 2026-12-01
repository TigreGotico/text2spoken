"""Scores `normalize` against the pinned Hub regression set TigreGotico/text2spoken-benchmark. The download uses
only the standard library and is cached in the pytest cache, keyed by the revision. Without network access, the
test skips."""
import json
import os
import re
import tempfile
import unicodedata
import urllib.request
from http.client import HTTPException
from pathlib import Path

import pytest

from text2spoken import normalize, supports

BENCHMARK_REPO = "TigreGotico/text2spoken-benchmark"
BENCHMARK_REVISION = "2081cb4a3c760c6c77e732452b004fe4671f0b51"
BENCHMARK_LOCALES = ("es-CO", "fr-FR", "de-DE", "nl-NL", "da-DK")

# Rows that `supports(tag).forms` claims but that fail, with the issue or the pull request that tracks each defect.
KNOWN_BENCH_FAILURES: dict[str, str] = {
    "es-13": "#869",
    "es-14": "#869",
    "es-15": "#869",
    "es-16": "#869",
    "es-19": "#869",
    "es-20": "#869",
    "es-25": "#873",
    "de-04": "#871",
    "de-21": "#872",
    "nl-05": "#870",
    "nl-07": "#870",
    "nl-08": "#870",
    "nl-09": "#870",
    "nl-16": "#870",
    "nl-10": "#876",
    "nl-13": "#874, #877",
    "nl-14": "#874, #877",
}


def _load_rows(config) -> list[dict] | str:
    """The rows of all locales, or the reason why the download or the parse failed."""
    folder = f"text2spoken-benchmark-{BENCHMARK_REVISION}"
    if getattr(config, "cache", None) is None:
        cache = Path(tempfile.gettempdir()) / folder
        cache.mkdir(exist_ok=True)
    else:
        cache = config.cache.mkdir(folder)
    rows = []
    for locale in BENCHMARK_LOCALES:
        path = cache / f"{locale}.jsonl"
        if not path.exists():
            url = (f"https://huggingface.co/datasets/{BENCHMARK_REPO}/resolve/{BENCHMARK_REVISION}"
                   f"/data/{locale}.jsonl")
            try:
                with urllib.request.urlopen(url, timeout=30) as response:
                    data = response.read()
            except (OSError, HTTPException) as error:
                return f"cannot download {url}: {error!r}"
            partial = path.with_suffix(".tmp")
            partial.write_bytes(data)
            os.replace(partial, path)
        try:
            rows += [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            path.unlink()
            return f"cached {path} does not parse, deleted for the next run: {error}"
    return rows


def _clean(text: str) -> str:
    return re.sub(r" {2,}", " ", unicodedata.normalize("NFC", text)).strip()


def pytest_generate_tests(metafunc):
    if "row" not in metafunc.fixturenames:
        return
    rows = _load_rows(metafunc.config)
    if isinstance(rows, str):
        metafunc.parametrize("row", [pytest.param(None, marks=pytest.mark.skip(reason=rows))], ids=["download"])
        return
    params = []
    for row in rows:
        marks = []
        if row["form"] not in supports(row["tag"]).forms:
            marks.append(pytest.mark.xfail(strict=False, reason="form not claimed"))
        elif row["id"] in KNOWN_BENCH_FAILURES:
            marks.append(pytest.mark.xfail(strict=True, reason=KNOWN_BENCH_FAILURES[row["id"]]))
        params.append(pytest.param(row, marks=marks, id=row["id"]))
    metafunc.parametrize("row", params)


def test_benchmark_row(row):
    spoken = _clean(normalize(row["text"], row["tag"]))
    assert spoken in [_clean(expected) for expected in row["expected"]]
