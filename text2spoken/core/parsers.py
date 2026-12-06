"""The one module that imports ovos-date-parser and chronologia (design section 5.4).

Each writer imports its library on its first use, so `import text2spoken` imports neither library."""
from __future__ import annotations

from functools import cache
from importlib import import_module

CHRONOLOGIA_TAGS = frozenset({"pt-PT", "pt-BR", "it-IT", "it-CH", "it-SM"})
"""The tags whose dates and times read through `chronologia.spoken`. Every other tag reads through
`ovos_date_parser.spoken`."""


DATES = "dates"
"""The name in `LanguageSpec.writers` of the date writer of the variety, `date_distribution(variety.tag)`."""


def date_distribution(tag: str) -> str:
    return "chronologia" if tag in CHRONOLOGIA_TAGS else "ovos-date-parser"


@cache
def _date_writers(distribution: str):
    return import_module(f"{distribution.replace('-', '_')}.spoken")


def spoken_date(tag: str, **fields) -> str:
    return _date_writers(date_distribution(tag)).spoken_date(tag, **fields)


def spoken_time(tag: str, *clock, **options) -> str:
    return _date_writers(date_distribution(tag)).spoken_time(tag, *clock, **options)
