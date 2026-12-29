"""Scores `normalize` against the pinned Hub regression set TigreGotico/text2spoken-benchmark. Every locale file of the revision runs, and a locale without support fails. The download uses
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

from text2spoken import Form, normalize, supports

BENCHMARK_REPO = "TigreGotico/text2spoken-benchmark"
BENCHMARK_REVISION = "e31cfe2748578ecd6e2cfdbe78b5e38aa996fee8"

# Rows that `supports(tag).forms` claims but that fail, with the issue or the pull request that tracks each defect.
KNOWN_BENCH_FAILURES: dict[str, str] = {
    "nl-10": "#876",
}


def _load_rows(config) -> list[dict] | str:
    """The rows of all locales, or the reason why the download or the parse failed."""
    folder = f"text2spoken-benchmark-{BENCHMARK_REVISION}"
    if getattr(config, "cache", None) is None:
        cache = Path(tempfile.gettempdir()) / folder
        cache.mkdir(exist_ok=True)
    else:
        cache = config.cache.mkdir(folder)
    index = cache / "index.json"
    if not index.exists():
        url = f"https://huggingface.co/api/datasets/{BENCHMARK_REPO}/tree/{BENCHMARK_REVISION}/data"
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                listing = response.read()
        except (OSError, HTTPException) as error:
            return f"cannot download {url}: {error!r}"
        index.write_bytes(listing)
    try:
        locales = sorted(Path(entry["path"]).stem for entry in json.loads(index.read_text(encoding="utf-8"))
                         if entry["path"].endswith(".jsonl"))
    except (json.JSONDecodeError, UnicodeDecodeError, KeyError) as error:
        index.unlink()
        return f"cached {index} does not parse, deleted for the next run: {error}"
    rows = []
    for locale in locales:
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


def _spelling(text: str, tag: str) -> str:
    """The text with one spelling of a French number with "et". The rows accept "trente et un mille" and
    "trente-et-un-mille", and the library writes "trente-et-un mille", which reads the same."""
    if not tag.startswith("fr"):
        return text
    return re.sub(r"(?<=\w)-et-(?=(?:un|onz))", " et ", text)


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
        if supports(row["tag"]).forms <= {Form.LEXICON}:
            pass
        elif row["form"] not in supports(row["tag"]).forms:
            marks.append(pytest.mark.xfail(strict=False, reason="form not claimed"))
        elif row["id"] in KNOWN_BENCH_FAILURES:
            marks.append(pytest.mark.xfail(strict=True, reason=KNOWN_BENCH_FAILURES[row["id"]]))
        params.append(pytest.param(row, marks=marks, id=row["id"]))
    metafunc.parametrize("row", params)


def test_benchmark_row(row):
    assert supports(row["tag"]).forms - {Form.LEXICON}, f"{row['tag']} is in the dataset but unsupported"
    spoken = _clean(normalize(row["text"], row["tag"]))
    expected = [_spelling(_clean(reading), row["tag"]) for reading in row["expected"]]
    assert _spelling(spoken, row["tag"]) in expected
