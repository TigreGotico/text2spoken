"""The parameters of a call: the forms to read and the options of each reading."""
from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import Any, Literal

from text2spoken.errors import ArgumentTypeError, InvalidParameterError


class FrozenMap(Mapping):
    """An immutable, hashable mapping: key and value pairs sorted by key, with unique keys."""

    __slots__ = ("_items", "_index", "_hash")

    def __init__(self, items: Mapping | Iterable[tuple[Any, Any]] = ()):
        pairs = items.items() if isinstance(items, Mapping) else items
        index = dict(pairs)
        self._items = tuple(sorted(index.items(), key=lambda pair: pair[0]))
        self._index = index
        self._hash: int | None = None

    def __getitem__(self, key):
        return self._index[key]

    def __iter__(self) -> Iterator:
        return (key for key, _ in self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __reduce__(self):
        return FrozenMap, (self._items,)

    def __hash__(self) -> int:
        if self._hash is None:
            self._hash = hash(self._items)
        return self._hash

    def __eq__(self, other) -> bool:
        if isinstance(other, FrozenMap):
            return self._items == other._items
        return isinstance(other, Mapping) and dict(self._items) == dict(other)

    def __repr__(self) -> str:
        return f"FrozenMap({dict(self._items)!r})"


def freeze(value: Any) -> Any:
    """A JSON value with each object as a FrozenMap and each list as a tuple."""
    if isinstance(value, Mapping):
        return FrozenMap((key, freeze(item)) for key, item in value.items())
    if isinstance(value, (list, tuple)):
        return tuple(freeze(item) for item in value)
    return value


def thaw(value: Any) -> Any:
    """The JSON value of a frozen value: the inverse of freeze."""
    if isinstance(value, Mapping):
        return {key: thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [thaw(item) for item in value]
    return value


class Form(StrEnum):
    LEXICON = "lexicon"
    CARDINAL = "cardinal"
    ORDINAL = "ordinal"
    DECIMAL = "decimal"
    FRACTION = "fraction"
    RANGE = "range"
    EXPRESSION = "expression"
    DATE = "date"
    TIME = "time"
    YEAR = "year"
    MONEY = "money"
    MEASURE = "measure"
    PERCENT = "percent"
    TELEPHONE = "telephone"
    IDENTIFIER = "identifier"
    LETTERS = "letters"
    ABBREVIATION = "abbreviation"
    IDIOM = "idiom"
    ROMAN = "roman"
    COLOR = "color"
    ELECTRONIC = "electronic"
    SYMBOL = "symbol"
    EMOJI = "emoji"


DEFAULT_FORMS = frozenset(Form) - {Form.LETTERS, Form.EMOJI}
"""The forms that `NormalizationParams()` reads: every form except `LETTERS` and `EMOJI`, which a caller turns on with
`NormalizationParams().plus(Form.LETTERS)` and `NormalizationParams().plus(Form.EMOJI)`. A call with no params reads
the `default_forms` of the language file, which can hold more."""


class GrammaticalGender(StrEnum):
    MASCULINE = "masculine"
    FEMININE = "feminine"
    NEUTER = "neuter"
    COMMON = "common"


class Animacy(StrEnum):
    ANIMATE = "animate"
    INANIMATE = "inanimate"
    PERSONAL = "personal"


SCRIPT_NAMES = {"LATIN": "Latn", "ARABIC": "Arab", "CYRILLIC": "Cyrl", "GREEK": "Grek", "HEBREW": "Hebr",
                "DEVANAGARI": "Deva", "HANGUL": "Hang", "HIRAGANA": "Hira", "KATAKANA": "Kana", "CJK": "Hani",
                "ARMENIAN": "Armn", "GEORGIAN": "Geor", "THAI": "Thai"}
"""The first word of a Unicode character name, and the ISO 15924 code of its script."""

_CHOICES = {
    "date_order": frozenset({"DMY", "MDY", "YMD"}),
    "clock": frozenset({"12h", "24h"}),
    "minute_style": frozenset({"number", "phrase"}),
    "scale": frozenset({"short", "long"}),
    "register": frozenset({"formal", "colloquial"}),
    "leading_zeros": frozenset({"written", "digits"}),
    "numeric_date": frozenset({"date", "numbers"}),
    "letter_code": frozenset({"written", "names", "letters"}),
    "decimal_fraction": frozenset({"digits", "number"}),
    "punctuation": frozenset({"written", "spoken"}),
    "unit_names": frozenset({"everyday", "full"}),
    "label_numbers": frozenset({"cardinal", "short"}),
}

READING_OPTIONS = ("leading_zeros", "numeric_date", "letter_code", "decimal_fraction", "punctuation", "unit_names",
                   "label_numbers")
"""The options that turn on another reading of a form, each off by default. A language that declares none of them puts
them in `not_applicable`."""

OPTIONS = ("date_order", "clock", "minute_style", "decimal_mark", "scale", "default_gender", "register",
           "phone_regions", *READING_OPTIONS)
"""The options that a language file declares in `options` or `not_applicable`."""


@dataclass(frozen=True, kw_only=True)
class NormalizationParams:
    forms: frozenset[Form] = DEFAULT_FORMS
    date_order: Literal["DMY", "MDY", "YMD"] | None = None
    clock: Literal["12h", "24h"] | None = None
    minute_style: Literal["number", "phrase"] | None = None
    decimal_mark: str | None = None
    scale: Literal["short", "long"] | None = None
    default_gender: FrozenMap = field(default_factory=FrozenMap)
    register: Literal["formal", "colloquial"] | None = None
    phone_regions: frozenset[str] | None = None
    leading_zeros: Literal["written", "digits"] | None = None
    numeric_date: Literal["date", "numbers"] | None = None
    letter_code: Literal["written", "names", "letters"] | None = None
    decimal_fraction: Literal["digits", "number"] | None = None
    punctuation: Literal["written", "spoken"] | None = None
    unit_names: Literal["everyday", "full"] | None = None
    label_numbers: Literal["cardinal", "short"] | None = None
    lexicon: FrozenMap = field(default_factory=FrozenMap)
    punctuation_names: FrozenMap = field(default_factory=FrozenMap)
    noun_gender: FrozenMap = field(default_factory=FrozenMap)
    script_languages: FrozenMap = field(default_factory=FrozenMap)
    strict: bool = False

    def __post_init__(self):
        if not isinstance(self.forms, frozenset) or not all(isinstance(f, Form) for f in self.forms):
            raise ArgumentTypeError("forms must be a frozenset of Form")
        for name, choices in _CHOICES.items():
            value = getattr(self, name)
            if value is None:
                continue
            if not isinstance(value, str):
                raise ArgumentTypeError(f"{name} must be str or None, not {type(value).__name__}")
            if value not in choices:
                raise InvalidParameterError(f"{name} must be one of {sorted(choices)} or None, not {value!r}")
        if self.decimal_mark is not None:
            if not isinstance(self.decimal_mark, str):
                raise ArgumentTypeError(f"decimal_mark must be str or None, not {type(self.decimal_mark).__name__}")
            if len(self.decimal_mark) != 1:
                raise InvalidParameterError(f"decimal_mark must be one character or None, not {self.decimal_mark!r}")
        if not isinstance(self.default_gender, FrozenMap) or not all(
                isinstance(code, str) and isinstance(gender, GrammaticalGender)
                for code, gender in self.default_gender.items()):
            raise ArgumentTypeError("default_gender must be a FrozenMap of language code to GrammaticalGender")
        if self.phone_regions is not None and (
                not isinstance(self.phone_regions, frozenset)
                or not all(isinstance(region, str) for region in self.phone_regions)):
            raise ArgumentTypeError("phone_regions must be a frozenset of ISO 3166 region codes or None")
        if not isinstance(self.lexicon, FrozenMap) or not all(
                isinstance(tag, str) and isinstance(entries, FrozenMap)
                and all(isinstance(k, str) and k and isinstance(v, str) for k, v in entries.items())
                for tag, entries in self.lexicon.items()):
            raise ArgumentTypeError(
                "lexicon must be a FrozenMap of language tag to a FrozenMap of written form to spoken words")
        if not isinstance(self.punctuation_names, FrozenMap) or not all(
                isinstance(tag, str) and isinstance(entries, FrozenMap)
                and all(isinstance(k, str) and k and isinstance(v, str) and v for k, v in entries.items())
                for tag, entries in self.punctuation_names.items()):
            raise ArgumentTypeError(
                "punctuation_names must be a FrozenMap of language tag to a FrozenMap of mark to spoken words")
        if not isinstance(self.noun_gender, FrozenMap) or not all(
                isinstance(tag, str) and isinstance(entries, FrozenMap)
                and all(isinstance(k, str) and k and isinstance(v, GrammaticalGender) for k, v in entries.items())
                for tag, entries in self.noun_gender.items()):
            raise ArgumentTypeError(
                "noun_gender must be a FrozenMap of language tag to a FrozenMap of noun to GrammaticalGender")
        if not isinstance(self.script_languages, FrozenMap) or not all(
                isinstance(script, str) and script in SCRIPT_NAMES.values() and isinstance(tag, str) and tag
                for script, tag in self.script_languages.items()):
            raise ArgumentTypeError(
                f"script_languages must be a FrozenMap of ISO 15924 code ({', '.join(sorted(SCRIPT_NAMES.values()))}) "
                "to language tag")
        if not isinstance(self.strict, bool):
            raise ArgumentTypeError("strict must be a bool")

    def only(self, *forms: Form) -> NormalizationParams:
        return replace(self, forms=_form_set(forms))

    def without(self, *forms: Form) -> NormalizationParams:
        return replace(self, forms=self.forms - _form_set(forms))

    def plus(self, *forms: Form) -> NormalizationParams:
        return replace(self, forms=self.forms | _form_set(forms))


def _form_set(forms: tuple) -> frozenset[Form]:
    for form in forms:
        if not isinstance(form, Form):
            raise ArgumentTypeError(f"a form must be a Form, not {type(form).__name__}")
    return frozenset(forms)

