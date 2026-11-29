import csv
from importlib import import_module
from pathlib import Path

import pytest

from text2spoken import Form, NormalizationParams
from text2spoken.core import language

DATA = Path(__file__).parent / "data"
FIXTURES = Path(__file__).parent / "fixtures"
STUBS = {"qac": "tests.fixtures.qac"}
"""Stub language files, which the row tests of every language file run on beside the shipped files."""


def rows(code: str) -> list[dict]:
    """The rows of a language file from tests/data, or of a stub from tests/fixtures."""
    path = FIXTURES / f"{code}.tsv" if code in STUBS else DATA / f"{code}.tsv"
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


LETTERS_ON = NormalizationParams().plus(Form.LETTERS)
EMOJI_ON = NormalizationParams().plus(Form.EMOJI)


def row_params(row: dict) -> NormalizationParams | None:
    """The params of a row. A `LETTERS` row and an `EMOJI` row run with their form on, which is off by default
    (design sections 4.6 and 4.7)."""
    return {"letters": LETTERS_ON, "emoji": EMOJI_ON}.get(row["form"])


def language_names() -> list[str]:
    """The code of each language file that the loader finds, then the code of each stub."""
    return sorted({spec.code for spec in language._registry().values()}) + sorted(STUBS)


def registry_with_stubs() -> dict:
    """The registry of the loader with the stubs added, so that the loader reads a stub as a language file."""
    registry = dict(language._registry())
    for module in STUBS.values():
        spec = import_module(module).LANGUAGE
        registry.update(dict.fromkeys((spec.code, *spec.serves), spec))
    return registry


@pytest.fixture
def stubs(monkeypatch):
    """The registry with the stubs added beside the shipped files."""
    registry = registry_with_stubs()
    monkeypatch.setattr(language, "_registry", lambda: registry)
    return registry


@pytest.fixture
def gendered(monkeypatch):
    """The registry with the test language `qaa` added beside the shipped files."""
    from tests.fixtures import qaa

    registry = {**language._registry(), "qaa": qaa.LANGUAGE, "qab": qaa.LANGUAGE}
    monkeypatch.setattr(language, "_registry", lambda: registry)
    return qaa


NOUN = "noun gender: no own data (tugalex removed)"
NAME = "given name gender: no own data (tugalex removed)"
WORD = "word list: no own data (tugalex removed)"
NO_OWN_DATA = {
    **dict.fromkeys(("pt-131", "pt-132", "pt-133", "pt-134", "pt-135", "pt-394", "pt-532", "pt-533", "pt-534",
                     "pt-535", "pt-789", "pt-793", "pt-844", "pt-845", "pt-846", "pt-847"), NOUN),
    **dict.fromkeys(("pt-396", "pt-445"), NAME),
    **dict.fromkeys(("pt-336", "pt-339", "pt-340", "pt-343", "pt-344", "pt-368", "pt-371", "pt-760", "pt-765"), WORD),
}
"""The rows whose reading needs a word that the language data does not hold, by the reason."""
