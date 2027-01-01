"""A percent range and a money range stay as written in a language with no range word."""
from dataclasses import replace

import pytest

from text2spoken import normalize
from text2spoken.core import language as loader
from text2spoken.params import FrozenMap
from text2spoken.lang.en import LANGUAGE


@pytest.mark.parametrize("text", ["It rose 10-20% today.", "It cost $10-20 today."])
def test_the_range_stays_as_written(monkeypatch, text):
    assert normalize(text, "en-US") != text
    data = FrozenMap({key: value for key, value in LANGUAGE.data.items() if key != "range_word"})
    spec = replace(LANGUAGE, data=data)
    monkeypatch.setattr(loader, "_registry", lambda: dict.fromkeys((spec.code, *spec.serves), spec))
    assert normalize(text, "en-US") == text
