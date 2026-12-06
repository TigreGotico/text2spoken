"""The one module that imports chronologia (design.md#design-5-4).

`import text2spoken` does not import chronologia: the first date or time read does."""
from __future__ import annotations

from functools import cache
from importlib import import_module

DATES = "dates"
"""The name in `LanguageSpec.writers` of the date writer, `date_distribution(variety.tag)`."""


def date_distribution(tag: str) -> str:
    return "chronologia"


@cache
def _date_writers():
    return import_module("chronologia.spoken")


def spoken_date(tag: str, **fields) -> str:
    return _date_writers().spoken_date(tag, **fields)


def spoken_time(tag: str, *clock, **options) -> str:
    return _date_writers().spoken_time(tag, *clock, **options)


def __getattr__(name: str):
    if name == "UnsupportedForm":
        return _date_writers().UnsupportedForm
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
