"""Say-as: the form that the caller names for one run of text (design.md#design-17).

SSML lets an author name the form of a run: `<say-as interpret-as="ordinal">3</say-as>`. The markup is the evidence
that a recognizer of section 4.2 asks for. `read` resolves the attributes of a `SayAs` for a language. `classify`
then runs the recognizers of the language for the named forms first, then the recognizer of this module that takes
the markup as evidence, then the other recognizers on the characters that are left.

The values come from the W3C Note "SSML 1.0 say-as attribute values" (26 May 2005): `date`, `time`, `telephone`,
`characters`, `cardinal` and `ordinal`. Amazon Polly ("Controlling how special types of words are spoken") defines
`digits`, `fraction` and `unit`, and the aliases `number` and `spell-out`. Google Cloud Text-to-Speech ("Speech
Synthesis Markup Language (SSML)") defines `currency` and the alias `verbatim`. IBM Watson Text to Speech ("SSML
elements") defines the alias `letters`: "The `letters` value spells out the characters in the word within the
element."

The value `address` reads the abbreviations of a street address from the tables of the language file
(`text2spoken/core/address.py`).
"""
from __future__ import annotations

import logging
import re
import unicodedata
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import TYPE_CHECKING

from text2spoken.core.address import StreetAbbreviation, speak_address
from text2spoken.core.dates import is_valid, resolve as resolve_date
from text2spoken.core.language import not_honoured
from text2spoken.core.recognizers import (_DATE, PHONE_PLANS, Telephone, _cluster_edge, _edge, _period_after,
                                          _sentence_period, digit_run_matches, numbers_in, whole_part)
from text2spoken.core.spans import SAY_AS_SPANS, Features, Recognizer, Span, SpanContext
from text2spoken.core.spellers import bounded_integer, cardinal_digit_words
from text2spoken.core.times import clock_fields
from text2spoken.core.tokens import Token, fold_digits, is_bounded, is_mark, is_word_char, one_digit_set
from text2spoken.errors import ArgumentTypeError, DeclinedReading, require_type
from text2spoken.params import FrozenMap, Form, NormalizationParams

if TYPE_CHECKING:
    from text2spoken.core.language import LanguageSpec, Request

LOG = logging.getLogger("text2spoken")


@dataclass(frozen=True, kw_only=True)
class SayAs:
    """The attributes of one SSML `say-as` element, as the markup writes them."""
    interpret_as: str
    format: str | None = None
    detail: str | None = None

    def __post_init__(self):
        require_type(self.interpret_as, "interpret_as", str)
        for name, value in (("format", self.format), ("detail", self.detail)):
            if value is not None and not isinstance(value, str):
                raise ArgumentTypeError(f"{name} must be str or None, not {type(value).__name__}")


ALIASES: Mapping[str, str] = MappingProxyType({
    "number": "cardinal", "spell-out": "characters", "letters": "characters", "verbatim": "characters"})
"""The other names that phoonnx takes, by the value of `VALUES` that they name."""

VALUES: Mapping[str, frozenset[Form]] = MappingProxyType({
    "cardinal": frozenset({Form.CARDINAL, Form.DECIMAL}),
    "ordinal": frozenset({Form.ORDINAL}),
    "date": frozenset({Form.DATE}),
    "time": frozenset({Form.TIME}),
    "telephone": frozenset({Form.TELEPHONE}),
    "currency": frozenset({Form.MONEY}),
    "unit": frozenset({Form.MEASURE}),
    "fraction": frozenset({Form.FRACTION}),
    "digits": frozenset(),
    "characters": frozenset(),
    "address": frozenset(),
})
"""Each value that reads, with the forms whose recognizers of the language read it first. `digits`,
`characters` and `address` read only through the core readings of this module. A `date` with the format `y` reads `YEAR`."""

DATE_FORMATS: Mapping[str, str] = MappingProxyType({"dmy": "DMY", "mdy": "MDY", "ymd": "YMD"})
"""The three-field date formats of the Note, by the written order of the `DATE` fields."""

CLOCK_HOURS: Mapping[str | None, tuple[int, int]] = MappingProxyType({None: (0, 23), "hms24": (0, 23),
                                                                       "hms12": (1, 12)})
"""The hours that a time without a written day period may have, by its format (Note 3.2)."""


def _clean(value: str | None) -> str | None:
    """An attribute with no white space at its edges and in case-folded form, or None when it is empty."""
    if value is None:
        return None
    return value.strip().casefold() or None


def _numbers(text: str, request: Request):
    """The unsigned integers of the text that no word character touches."""
    return (number for number in numbers_in(text, request)
            if not number.sign and number.fraction is None and is_bounded(text, number.start, number.end))


@dataclass(frozen=True)
class BareOrdinal:
    """A run of digits with no ordinal mark, as in `123`."""
    name: str = "say_as_ordinal"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in _numbers(text, request):
            yield Span(number.start, number.end, Form.ORDINAL,
                       FrozenMap({"digits": number.integer, "marker": "",
                                  "script": number.script}), recognizer=self.name)


def _fields_in_order(fields: Sequence[str], order: str) -> tuple[int, int, int, str] | None:
    """(year, month, day, order) of three digit fields in the written order of a date format, with a year of four
    digits, or None when they form no valid date."""
    by_field = dict(zip(order, fields))
    year, month, day = by_field["Y"], by_field["M"], by_field["D"]
    if len(year) != 4 or not 1 <= len(month) <= 2 or not 1 <= len(day) <= 2:
        return None
    values = int(year), int(month), int(day)
    return (*values, order) if is_valid(*values) else None


@dataclass(frozen=True)
class NumericDate:
    """Three digit fields that a hyphen, a slash or a full stop part (Note 3.1), read in the order of the format.
    With no format, the fields read as `DateNumeric` reads them. A year of two digits gives no date."""
    order: str | None = None
    name: str = "say_as_date"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in digit_run_matches(_DATE, fold_digits(text)):
            start, end = match.span()
            if not (_edge(text, start, end) and one_digit_set(text[start:end])):
                continue
            fields = tuple(_DATE_SEPARATORS.split(match.group()))
            resolved = (_fields_in_order(fields, self.order) if self.order is not None
                        else resolve_date(fields, request.params.date_order))
            if resolved is None:
                continue
            year, month, day, order = resolved
            yield Span(start, end, Form.DATE,
                       FrozenMap({"year": year, "month": month, "day": day, "written_order": order,
                                  "month_written": "digits", "era": ""}), recognizer=self.name)


@dataclass(frozen=True)
class BareYear:
    """Four digits that do not start with zero, as in `2024`: the date format `y`."""
    name: str = "say_as_year"
    form: Form = Form.YEAR

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in _numbers(text, request):
            if number.end - number.start == 4 and number.integer[0] != "0":
                yield Span(number.start, number.end, Form.YEAR, FrozenMap({"digits": number.integer}),
                           recognizer=self.name)


_CLOCKS = {":": re.compile("[0-9][0-9]?:[0-9][0-9](?::[0-9][0-9])?"),
           ".": re.compile("[0-9][0-9]?[.][0-9][0-9](?:[.][0-9][0-9])?")}
"""`H:MM` and `H:MM:SS`, by the mark between the fields."""


@dataclass(frozen=True)
class BareClock:
    """`H:MM` or `H:MM:SS`, with a colon or a full stop between the fields (Note 3.2), and the day period of
    `day_periods` that the text writes after it. A time with a written day period has an hour from 1 to 12; any
    other time has an hour of `hours`."""
    hours: tuple[int, int] = (0, 23)
    name: str = "say_as_time"
    form: Form = Form.TIME

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        periods = request.data.get("day_periods", FrozenMap())
        folded = fold_digits(text)
        for mark, pattern in _CLOCKS.items():
            for match in digit_run_matches(pattern, folded):
                start, end = match.span()
                if (not _cluster_edge(text, start, end) or (start and is_word_char(text[start - 1]))
                        or not one_digit_set(text[start:end])):
                    continue
                parts = match.group().split(mark)
                fields = clock_fields(parts[0], parts[1], parts[2] if len(parts) == 3 else None)
                if fields is None:
                    continue
                hour, minute, second = fields
                period, trail = None, ""
                written_period = _period_after(text, end, periods)
                if written_period is not None:
                    period, end = written_period
                    if not 1 <= hour <= 12:
                        continue
                    if text[end - 1] == "." and _sentence_period(text, end):
                        trail = "."
                elif not self.hours[0] <= hour <= self.hours[1]:
                    continue
                if end < len(text) and is_word_char(text[end]):
                    continue
                yield Span(start, end, Form.TIME,
                           FrozenMap({"hour": hour, "minute": minute, "second": second, "period": period}),
                           trail=trail, recognizer=self.name)


_PLAN_FORMAT = re.compile("[0-9]{1,3}")
_DATE_SEPARATORS = re.compile("[/.-]")
_PHONE_SEPARATORS = re.compile("[ .()-]")
_DECIMAL_START = re.compile("[.,][0-9]")
_DIGIT_RUN = re.compile("[0-9]+")
_TELEPHONE = re.compile("(?:[+]?[(][0-9]+[)] ?|[+][0-9]{1,3} ?[(][0-9]+[)] ?|[+])?[0-9]+(?:[ .-][0-9]+)*")
"""Digit groups, with a `+`, a country code and an area code in brackets as in `+1 (212) 555-0199`."""


@dataclass(frozen=True)
class BareTelephone:
    """A run of digit groups that a space, a full stop or a hyphen part, with an optional `+` and a country code and
    an optional area code in brackets. A `+` with no country code of `PHONE_PLANS` gives no span."""
    name: str = "say_as_telephone"
    form: Form = Form.TELEPHONE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        codes = sorted((plan["country_code"] for plan in PHONE_PLANS.values()), key=len, reverse=True)
        folded = fold_digits(text)
        # A group that the other phone spaces of the language join to a run, as the no-break spaces of fr-FR
        # `ß773\u00a0882\u00a0001`, does not read when a word character is glued to the start of the run or a
        # decimal mark and a digit follow its end, so a second pass sees the same run.
        spaces = "".join({char for recognizer in request.language.recognizers if isinstance(recognizer, Telephone)
                          for char in recognizer.spaces} - {" "})
        spaced = {index: match.span() for match in re.finditer(f"[0-9]+(?:[{re.escape(spaces)} .-][0-9]+)*", folded)
                  for index in range(*match.span())} if spaces else {}
        for match in _TELEPHONE.finditer(folded):
            start, end = match.span()
            written = match.group()
            first, last = spaced.get(end - 1, (start, end))
            # In such a run, a last group glued to a word leaves the run, as `2` in fr-FR `902\u00a0799\u00a0858 2x`,
            # so `858` reads with the groups before it.
            cut = written.rfind(" ")
            if first < start and cut > 0 and not _edge(text, start, end) and _edge(text, start, start + cut):
                end, written = start + cut, written[:cut]
            if not (_edge(text, start, end) and _edge(text, min(first, start), end)
                    and not _DECIMAL_START.match(folded[max(last, end):])
                    and one_digit_set(text[start:end])):
                continue
            groups = [group for group in _PHONE_SEPARATORS.split(written.lstrip("+")) if group]
            country_code = ""
            if written.startswith("+"):
                if len(groups) > 1 and len(groups[0]) <= 3:
                    country_code, groups = groups[0], groups[1:]
                else:
                    country_code = next((code for code in codes if groups[0].startswith(code)), "")
                    if not country_code or groups[0] == country_code:
                        continue
                    groups[0] = groups[0][len(country_code):]
            yield Span(start, end, Form.TELEPHONE,
                       FrozenMap({"country_code": country_code, "groups": tuple(groups)}),
                       recognizer=self.name)


@dataclass(frozen=True)
class PlusMixedNumber:
    """A whole part, a plus sign and a proper fraction, as Amazon Polly writes a mixed number: `3+1/2` "is
    pronounced "three and a half."" ("Controlling how special types of words are spoken", `fraction`). The span
    holds the whole part in the field `whole`, as a mixed number with a space does (`whole_part`)."""
    name: str = "say_as_mixed_number"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in digit_run_matches("[0-9]+/[0-9]+", fold_digits(text)):
            start, end = match.span()
            numerator, denominator = match.group().split("/")
            top, bottom = bounded_integer(numerator), bounded_integer(denominator)
            if (not _edge(text, start, end) or numerator[0] == "0" or denominator[0] == "0" or bottom is None
                    or not 2 <= bottom <= 100 or top is None or not 0 < top < bottom):
                continue
            begin = whole_part(text, start, end, ("+",))
            if begin is not None and fold_digits(text[begin]) != "0" and one_digit_set(text[begin:end]):
                yield Span(begin, end, Form.FRACTION,
                           FrozenMap({"whole": fold_digits(text[begin:start - 1]), "numerator": numerator,
                                      "denominator": denominator, "sign": ""}),
                           recognizer=self.name)


@dataclass(frozen=True)
class DigitRun:
    """Each run of digits, which reads digit by digit."""
    name: str = "say_as_digits"
    form: Form = Form.IDENTIFIER

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in _DIGIT_RUN.finditer(fold_digits(text)):
            if one_digit_set(text[match.start():match.end()]):
                yield Span(match.start(), match.end(), Form.IDENTIFIER,
                           FrozenMap({"head": "", "digits": match.group()}), recognizer=self.name)


@dataclass(frozen=True)
class CharacterRun:
    """Each run of characters of which every one has a name: a letter of `letter_names` in any case, or a digit. In
    a language with no `letter_names`, or with `unnamed_letters`, each run of letters, their combining marks and
    digits."""
    name: str = "say_as_characters"
    form: Form = Form.LETTERS

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        names = request.data.get("letter_names")
        any_letter = names is None or request.data.get("unnamed_letters") is not None
        start = None
        for index, char in enumerate((*text, "")):
            if any_letter:
                named = bool(char) and (char.isdecimal() or char.isalpha() or (start is not None and is_mark(char)))
            else:
                named = bool(char) and (char.isdecimal() or char.casefold() in names)
            if named and start is None:
                start = index
            elif not named and start is not None:
                yield Span(start, index, Form.LETTERS,
                           FrozenMap({"letters": text[start:index], "reading": "characters", "clause": ()}),
                           recognizer=self.name)
                start = None


def digit_words(tag: str, language: LanguageSpec, data: Mapping) -> tuple[str, ...] | None:
    """The word of each digit for the core readings: the `digit_words` of the language file, else the cardinal of
    each digit (`cardinal_digit_words`). None when the language has no word for each digit."""
    table = data.get("digit_words")
    return tuple(table) if table is not None else cardinal_digit_words(tag, language)


def _spell(digits: str, request: Request) -> str:
    words = digit_words(request.tag, request.language, request.data)
    return " ".join(words[int(digit)] for digit in fold_digits(digits))


def speak_bare_ordinal(span: Span, context: SpanContext) -> str:
    """The ordinal through the ordinal speller of the language, with the `default_gender` of the params, else of
    the language (Note 3.6: "the best representation of the ordinal that it can").

    The markup sends any digit run to the speller, and a speller may raise `LookupError` or
    `TypeError` past a number of digits. Such a span declines, so that no say-as case raises (section 17.6)."""
    request = context.request
    language = request.language
    gender = request.params.default_gender.get(language.code) or language.default_gender
    features = Features(gender=gender) if gender is not None and language.genders else Features()
    try:
        return language.spellers[Form.ORDINAL].ordinal(span.fields["digits"], features, request)
    except (LookupError, TypeError) as error:
        raise DeclinedReading(f"the ordinal speller of {request.tag} fails on {len(span.fields['digits'])} digits: "
                              f"{type(error).__name__}: {error}") from error


def speak_digits(span: Span, context: SpanContext) -> str:
    return _spell(span.fields["digits"], context.request)


def speak_bare_telephone(span: Span, context: SpanContext) -> str:
    """The telephone verbalizer of the language. With none, each group digit by digit, the groups in the order the
    text writes them, as the `en` and `pt` files read them, after the `+` of `sign_words` and the country code. A
    language with no `+` in `sign_words` reads the country code without it and logs one warning; in strict mode the
    span declines."""
    request = context.request
    verbalizer = request.language.verbalizers.get(Form.TELEPHONE)
    if verbalizer is not None:
        return verbalizer(span, context)
    groups = [_spell(group, request) for group in span.fields["groups"]]
    country_code = span.fields["country_code"]
    if country_code:
        plus = request.data["sign_words"].get("+")
        if plus is None:
            if request.params.strict:
                raise DeclinedReading(f"{request.tag} has no sign word for the + of a country code")
            LOG.warning("%s has no sign word for the + of the country code %s; the code reads without it",
                        request.tag, country_code)
        groups.insert(0, _spell(country_code, request) if plus is None
                      else f"{plus} {_spell(country_code, request)}")
    return " ".join(groups)


def _characters(letters: str) -> Iterator[str]:
    """Each digit, and each letter with the combining marks after it."""
    start = 0
    for index in range(1, len(letters) + 1):
        if index == len(letters) or not is_mark(letters[index]):
            yield letters[start:index]
            start = index


def speak_characters(span: Span, context: SpanContext) -> str:
    """Each character by its name: a digit by `digit_words`, a letter in any case by `letter_names` (Note 3.4). In a
    language with no `letter_names`, a letter stays as written, alone, so a phonemizer reads it as one letter. With
    `unnamed_letters`, a letter with no name stays as written too, and the letters are read in their composed form
    (NFC), so both forms of a letter with a mark give its name."""
    request = context.request
    names, digits = request.data.get("letter_names"), digit_words(request.tag, request.language, request.data)
    letters = span.fields["letters"]
    if request.data.get("unnamed_letters") is not None:
        letters = unicodedata.normalize("NFC", letters)
    return " ".join(digits[int(fold_digits(char))] if char[0].isdecimal() else char if names is None
                    else names.get(char.casefold(), char) for char in _characters(letters))


READINGS = MappingProxyType({BareOrdinal.name: speak_bare_ordinal, DigitRun.name: speak_digits,
                             CharacterRun.name: speak_characters, BareTelephone.name: speak_bare_telephone,
                             StreetAbbreviation.name: speak_address})
"""The core readings, by the name of the recognizer whose spans they speak. Every other say-as span reads through
the verbalizer of the language."""


@dataclass(frozen=True, kw_only=True)
class ResolvedSayAs:
    """A say-as as one call reads it: the value of `VALUES`, the format and the detail that the language honours,
    the forms whose recognizers of the language read first, and the recognizer that takes the markup as evidence."""
    value: str
    format: str | None
    detail: str | None
    forms: frozenset[Form]
    forced: Recognizer | None
    plain: NormalizationParams | None = None
    """The params of the call with no say-as, for the plain reading when a say-as span declines."""

    def recognizers(self, language: LanguageSpec) -> tuple[Recognizer, ...]:
        """The recognizers that claim first, in claim order."""
        first = tuple(r for r in language.recognizers if r.form in self.forms)
        return first if self.forced is None else (*first, self.forced)

    def fits(self, span: Span) -> bool:
        """Whether a span agrees with the format: a numeric date in the field order of the format, and a time with
        no day period in the hours of the format. With `telephone`, a span that a recognizer keeps as written for
        want of evidence of a phone number does not fit: the markup is that evidence, so `912 345 678` reads as a
        phone number. Each other value keeps such a span, as `6.000` in Italian, where the plain reading has no
        evidence for the thousands or the decimal reading."""
        if span.keep and self.value == "telephone":
            return False
        if self.value == "date" and self.format in DATE_FORMATS and span.form is Form.DATE:
            return span.fields["month_written"] != "digits" or span.fields["written_order"] == DATE_FORMATS[self.format]
        if self.value == "time" and span.form is Form.TIME and span.fields["period"] is None:
            low, high = CLOCK_HOURS[self.format]
            return low <= span.fields["hour"] <= high
        return True

    def claims(self, span: Span, request: Request) -> bool:
        """Whether a recognizer of the say-as claimed the span in the call of the request."""
        return (span.start, span.end) in request.memo.get(SAY_AS_SPANS, ())

    def read_in(self, spans: Sequence[Span], request: Request) -> bool:
        """Whether one of the spans reads the say-as. An address with no abbreviation reads as written."""
        return self.value == "address" or any(self.claims(span, request) for span in spans)


def _reads(value: str, tag: str, language: LanguageSpec, data: FrozenMap) -> bool:
    """Whether the language reads the value with no format. `digits`, `telephone` and `characters` read in each
    language with a word for each digit, and `ordinal` in each language with an ordinal speller."""
    if value in ("digits", "telephone", "characters"):
        return digit_words(tag, language, data) is not None
    if value == "ordinal":
        return Form.ORDINAL in language.spellers
    if value == "address":
        return "address_suffixes" in data
    return all(form in language.verbalizers for form in VALUES[value] - {Form.DECIMAL})


def _decimal_mark(format: str | None, detail: str | None, language: LanguageSpec,
                  ignore: Callable[[str, str], None]) -> str | None:
    """The decimal mark of a `cardinal`: the format, or the other mark of a language that declares two marks when
    the detail names one as the group mark (Note 3.5)."""
    marks = language.options.get("decimal_mark", frozenset())
    mark = None
    if format is not None:
        if format in marks:
            mark = format
        else:
            ignore("format", format)
    if detail is not None:
        others = marks - {detail}
        if detail not in marks or len(others) != 1 or (mark is not None and mark != next(iter(others))):
            ignore("detail", detail)
        else:
            mark = next(iter(others))
    return mark


def read(say_as: SayAs, tag: str, language: LanguageSpec, data: FrozenMap,
         params: NormalizationParams) -> tuple[ResolvedSayAs | None, NormalizationParams]:
    """The say-as as the language reads it, and the params of the call with the decimal mark of a `cardinal` and
    the clock of a `time` in `hms24`.

    The value and its format are case-folded, with no white space at their edges. A value that the core does not
    read, or that names a form the language does not read, gives None: the call then gives the plain reading. A
    format or a detail that the language cannot honour is dropped, and the say-as reads without it. Each case
    warns with `ParameterNotHonouredWarning`, and raises `UnsupportedParameterError` in strict mode (section 17.6).
    """
    require_type(say_as, "say_as", SayAs)
    strict = params.strict
    value = _clean(say_as.interpret_as) or ""
    value = ALIASES.get(value, value)
    if value not in VALUES or not _reads(value, tag, language, data):
        if value == "ordinal" and value in VALUES:
            not_honoured(f"{tag!r} reads no say-as 'ordinal'; the digits stay as written", strict, 6)
        else:
            not_honoured(f"{tag!r} reads no say-as {say_as.interpret_as!r}; the text reads as if no say-as were given",
                         strict, 6)
            return None, params
    attributes = {"format": _clean(say_as.format), "detail": _clean(say_as.detail)}

    def ignore(name: str, written: str) -> None:
        attributes[name] = None
        not_honoured(f"{tag!r} cannot honour the {name} {written!r} of the say-as {value!r}; the say-as reads "
                     "without it", strict, 6)

    forms, forced = VALUES[value], None
    format, detail = attributes["format"], attributes["detail"]
    if value == "cardinal":
        mark = _decimal_mark(format, detail, language, ignore)
        if mark is not None:
            params = replace(params, decimal_mark=mark)
    else:
        if detail is not None:
            ignore("detail", detail)
        if value == "date":
            if format == "y" and Form.YEAR in language.verbalizers:
                forms, forced = frozenset({Form.YEAR}), BareYear()
            elif format is not None and format not in DATE_FORMATS:
                ignore("format", format)
            if forced is None:
                forced = NumericDate(DATE_FORMATS.get(attributes["format"]))
        elif value == "time":
            if format is not None and format not in CLOCK_HOURS:
                ignore("format", format)
            forced = BareClock(CLOCK_HOURS[attributes["format"]])
            # `hms24` asks for the 24-hour reading where the caller set no clock and the language has one.
            if (attributes["format"] == "hms24" and params.clock is None
                    and "24h" in language.options.get("clock", ())):
                params = replace(params, clock="24h")
        elif value == "telephone":
            if format is not None and not _PLAN_FORMAT.fullmatch(format):
                ignore("format", format)
            forced = BareTelephone()
        elif value == "characters":
            if format is not None and format != "characters":
                ignore("format", format)
            if "letter_names" not in data:
                not_honoured(f"{tag!r} has no letter_names table; each letter of the say-as {value!r} reads alone, "
                             "as written", strict, 6)
            forced = CharacterRun()
        elif format is not None:
            ignore("format", format)
        if value == "ordinal":
            forced = BareOrdinal()
        elif value == "digits":
            forced = DigitRun()
        elif value == "address":
            forced = StreetAbbreviation()
        elif value == "fraction":
            forced = PlusMixedNumber()
    return ResolvedSayAs(value=value, format=attributes["format"], detail=attributes["detail"], forms=forms,
                         forced=forced), params
