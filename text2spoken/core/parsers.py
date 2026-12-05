"""The one module that imports ovos-number-parser, ovos-date-parser and chronologia (design section 5.4).

Each name of `WRITERS` imports its library on its first use, so `import text2spoken` imports neither library."""
from __future__ import annotations

from functools import cache
from importlib import import_module

WRITERS = {
    "pronounce_number": ("ovos_number_parser", "pronounce_number"),
    "pronounce_ordinal": ("ovos_number_parser", "pronounce_ordinal"),
    "pronounce_fraction": ("ovos_number_parser", "pronounce_fraction"),
    "GrammaticalGender": ("ovos_number_parser.util", "GrammaticalGender"),
    "Scale": ("ovos_number_parser.util", "Scale"),
}
"""Each name that text2spoken reads from the parsers: its module and its attribute."""

CHRONOLOGIA_TAGS = frozenset({"pt-PT", "pt-BR", "it-IT", "it-CH", "it-SM", "es-ES", "es-419", "es-MX", "es-AR", "es-US",
                              "es-CO", "es-CL", "es-UY", "es-VE", "es-EC", "es-BO", "es-PY", "es-CR"})
"""The tags whose dates read through `chronologia.spoken`, and whose times too where the language file calls
`spoken_time`: Spanish reads its times in its own file. Every other tag reads through `ovos_date_parser.spoken`."""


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


def __getattr__(name: str):
    try:
        module, attribute = WRITERS[name]
    except KeyError:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from None
    return getattr(import_module(module), attribute)


NUMBER_PARSER_LANGUAGES = frozenset({
    "an", "ar", "ast", "az", "bg", "ca", "cs", "da", "de", "el", "en", "es", "et", "eu", "fa", "fi", "fr", "fy", "gl",
    "he", "hr", "hu", "id", "it", "kab", "mwl", "nb", "nl", "nn", "oc", "pl", "pt", "ro", "ru", "sk", "sl", "sv", "tr",
    "uk",
})
"""The languages that ovos-number-parser>=0.30.0a1 writes with a module of its own, `numbers_<code>`. It reads every
other language through CLDR RBNF ("Falls back to Unicode RBNF for unsupported languages", `pronounce_number`)."""
