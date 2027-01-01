"""The shared recognizers, each with a name (design.md#design-4-2, #design-4-3, #design-5-3).

A recognizer reads characters, not tokens: money, telephone numbers and colours cross token gaps. Each
regular expression here uses the portable subset of section 8, and runs on the text with its digits folded to
ASCII, which keeps every offset.
"""
from __future__ import annotations

import re
import unicodedata
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from types import MappingProxyType

from text2spoken.core import parsers, roman
from text2spoken.core.color import COLOR
from text2spoken.core.currencies import cldr_part, currency_signs, currency_symbols, currency_table, words_only
from text2spoken.core.dates import date_locales, long_date
from text2spoken.core.dates import resolve as resolve_date
from text2spoken.core.electronic import ELECTRONIC, tld_after
from text2spoken.core.emoji import sequences_in, touched_words, written_text
from text2spoken.core.language import (LanguageSpec, Request, Variety, cldr_locale, lexicon_entries,
                                      number_grouping)
from text2spoken.core.letters import LETTERS
from text2spoken.core.numbers import (GROUP_SPACES, SIGNS, SPACE_GROUPS, Number, declared_marks, find_numbers,
                                      group_spaces, number_marks)
from text2spoken.core.spans import (FIELDS, Features, Recognizer, SpanContext, Span, Word, clause_breaks,
                                    clause_window, context_words)
from text2spoken.core.spellers import attributive_nouns, bounded_integer, spell_digits
from text2spoken.core.symbols import EMOJI, SYMBOL, named_pieces, reads_symbol
from text2spoken.core.times import clock_fields
from text2spoken.core.tokens import past_dropped_scheme
from text2spoken.core.tokens import (EMOJI_MARKS, Token, context_word, digit_script, fold_digits, is_bounded,
                                     is_mark, is_word_char, next_visible, one_digit_set)
from text2spoken.core.units import decimal_table, elided, joined_table, unit_table, units_at
from text2spoken.errors import DeclinedReading
from text2spoken.params import FrozenMap, Form, GrammaticalGender, freeze

_DATE_SEPARATORS = re.compile("[/.-]")
_PLUS_CODE = re.compile("[(]?[+] ?[(]?([0-9]+)")
_NON_DIGITS = re.compile("[^0-9]")
_AREA_MARK = re.compile(" [/–-] ?|[/–-] ")
_AREA_CODE = re.compile("[(]?0[0-9() ]*")
_RUN_PARTS = re.compile("[-–/()]")
_ZERO_GROUP = re.compile("000[^0-9]")
_SPACE_RUN = re.compile(" {2,}")

PHONE_PLANS = FrozenMap({
    "AE": FrozenMap({"country_code": "971", "trunk": "0", "lengths": (8, 9)}),
    "BR": FrozenMap({"country_code": "55", "trunk": "0", "lengths": (10, 11)}),
    "EG": FrozenMap({"country_code": "20", "trunk": "0", "lengths": (9, 10)}),
    "ES": FrozenMap({"country_code": "34", "trunk": "", "lengths": (9,)}),
    "FR": FrozenMap({"country_code": "33", "trunk": "0", "lengths": (9,)}),
    "GB": FrozenMap({"country_code": "44", "trunk": "0", "lengths": (10,)}),
    "PT": FrozenMap({"country_code": "351", "trunk": "", "lengths": (9,)}),
    "SA": FrozenMap({"country_code": "966", "trunk": "0", "lengths": (9,)}),
    "US": FrozenMap({"country_code": "1", "trunk": "1", "lengths": (10,)}),
})
"""Numbering plans by ISO 3166 region: the country calling code (ITU-T E.164), the trunk prefix and the
lengths of the national significant number. A partial table; a region with no plan gives no trunk evidence."""


def numbers_in(text: str, request: Request) -> tuple[Number, ...]:
    """The numbers of the text, found once for each text in one request."""
    key = ("numbers", text)
    if key not in request.memo:
        request.memo[key] = find_numbers(text, number_marks(request.data, request.params.decimal_mark),
                                         declared_marks(request.data), number_grouping(request.tag, request.language))
    return request.memo[key]


def _free_before(text: str, start: int, symbols) -> bool:
    """Whether no word character and no form symbol touches text[start:] from the left.

    `classify` refuses a span that one character joins to an unread digit run, because only it knows the spans.
    """
    return start == 0 or not (is_word_char(text[start - 1]) or text[start - 1] in symbols or text[start - 1] == "#")


def _free_after(text: str, end: int, symbols) -> bool:
    """Whether no word character and no form symbol touches text[:end] from the right."""
    return end == len(text) or not (is_word_char(text[end]) or text[end] in symbols)


def _currency_sign_touches(text: str, start: int, end: int, request: Request) -> bool:
    """Whether a currency sign (category `Sc`) that the `SYMBOL` form of the language does not read touches the
    number, as in `a¥5` and `¥-5`: such a number reads only as an amount (design.md#design-10)."""
    return any(0 <= index < len(text) and unicodedata.category(text[index]) == "Sc"
               and not (SYMBOL in request.language.recognizers and reads_symbol(text, index, request))
               for index in (start - 1, end))


def _affixes(text: str, start: int, end: int, data, symbols=None) -> tuple[int, int, str, str] | None:
    """The span with a declared proclitic before it and a declared case ending after it, or None when a
    letter that is neither touches it.

    `symbols` are the characters that may not touch the span. By default they are the `symbols` table of the
    language."""
    before = _prefix(text, start, data, symbols)
    after = _suffix(text, end, data, symbols)
    if before is None or after is None:
        return None
    return before[0], after[0], before[1], after[1]


def _prefix(text: str, start: int, data, symbols=None) -> tuple[int, str] | None:
    """The start of the span with a declared proclitic before text[start:], or None when other letters touch it."""
    symbols = data.get("symbols", FrozenMap()) if symbols is None else symbols
    prefix = next((p for p in sorted(data.get("proclitics", ()), key=len, reverse=True)
                   if start >= len(p) and text[start - len(p):start] == p
                   and _free_before(text, start - len(p), symbols)), "")
    if prefix:
        return start - len(prefix), prefix
    if not _free_before(text, start, symbols):
        return None
    return start, ""


def _suffix(text: str, end: int, data, symbols=None) -> tuple[int, str] | None:
    """The end of the span with a declared case ending after text[:end], or None when other letters touch it."""
    symbols = data.get("symbols", FrozenMap()) if symbols is None else symbols
    letters = end
    while letters < len(text) and (text[letters].isalpha() or is_mark(text[letters])):
        letters += 1
    suffix = text[end:letters]
    if suffix and suffix not in data.get("case_suffixes", ()):
        return None
    if not _free_after(text, letters, symbols):
        return None
    return letters, suffix


def _lead(text: str, start: int, leads) -> str:
    """The longest declared lead that ends right before the digits at `start`.

    No lead follows a digit or a lead with words, so `##5` stays as written, while `#1-#5` reads both numbers.
    A lead with words follows no word character either, so `C#5` stays as written, while a lead that stands for
    a space joins a word, as in `sub-23`.
    """
    for lead in sorted(leads, key=len, reverse=True):
        if not text.endswith(lead, 0, start):
            continue
        before = start - len(lead) - 1
        if before < 0 or not (text[before].isdecimal()
                              or any(leads[other] and text.endswith(other, 0, before + 1) for other in leads)
                              or (leads[lead] and is_word_char(text[before]))):
            return lead
    return ""


def _continued(text: str, end: int) -> bool:
    """Whether the run goes on after text[:end]: a format character, such as the zero-width joiner of
    `7pm\u200d9`, or one character that is not a space or a digit and then a digit."""
    return end < len(text) and (unicodedata.category(text[end]) == "Cf" or (
        end + 1 < len(text) and not text[end].isspace() and not text[end].isdecimal() and text[end + 1].isdecimal()))


def _sentence_period(text: str, end: int) -> bool:
    """Whether a period at text[end - 1] also ends the sentence: the text ends, or a capital letter follows."""
    following = next_visible(text, end)
    return following == "" or following.isupper()


def join_ranges(spans: Iterator[Span], text: str, request: Request) -> Iterator[Span]:
    """The spans, where a mark of the `range_marks` table alone between two of them joins them as a range, as in
    `9am-5pm` and `1939-1945`. The `join_range` hook of the language takes the pair and the `range_word`, which
    is empty when the language has none, and gives the joined pair: by default the first span takes the mark and a
    trail of the range word. A language that marks a range with case endings gives each span its ending.

    Spans that range marks chain join as one run, as in `9am-5pm-7pm`: the second span of each pair, as the hook
    gives it, is the first of the next pair. A joiner and a digit after the last span of the chain, as in
    `1990-91-92`, keep every span of it apart: they wait, and the run stays as written."""
    range_word = request.data.get("range_word", "")
    marks = request.data.get("range_marks", ())
    chains: list[list[Span]] = []
    for span in sorted(spans, key=lambda span: span.start):
        if chains and text[chains[-1][-1].end:span.start] in marks:
            chains[-1].append(span)
        else:
            chains.append([span])
    for chain in chains:
        joined = not _continued(text, chain[-1].end)
        span = chain[0]
        for following in chain[1:]:
            if joined and not span.trail:
                span, following = request.language.join_range(span, following, range_word)
            yield span
            span = following
        yield span


@dataclass(frozen=True)
class Lexicon:
    name: str = "lexicon"
    form: Form = Form.LEXICON

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        """The caller's keys match the text as written, so a key such as `#️⃣` matches. An emoji sequence that holds
        U+FE0E, U+FE0F or U+20E3 is one character, as `😀` is. A match neither starts nor ends inside it, so a key `1`
        leaves the `1` of `1️⃣`. Next to a key, the sequence is no word character, so a key `x` matches in `1️⃣x` as
        in `😀x`. A sequence that touches a word stays as written with that word (`touched_words`), so there it is a
        word character, and no match starts or ends inside the word or the sequence: a key `A` does not match in
        `A1️⃣`, the keys `org` and `x.org` do not match in `x.org1️⃣`, and a key `cats` does not match in `2,cats1️⃣`.
        A key `2` matches there, and the view keeps that `2` too."""
        entries = lexicon_entries(request.tag, request.params.lexicon)
        by_first = _keys_by_first_character(entries)
        text = written_text(text, request)
        sequences = [(start, end) for start, end in sequences_in(text, request.memo)
                     if any(char in EMOJI_MARKS for char in text[start:end])]
        touched = {start for _, start, _ in touched_words(text, request.memo)}
        inside = {index for start, end in sequences for index in range(start + 1, end)}
        apart = {start for start, _ in sequences} - touched

        def limit(index: int) -> bool:
            return index in apart or _lexicon_limit(text, index)

        position = 0
        while position < len(text):
            key = next((k for k in by_first.get(text[position], ()) if text.startswith(k, position)
                        and position not in inside and position + len(k) not in inside
                        and limit(position - 1) and limit(position + len(k))), None)
            if key is None:
                position += 1
                continue
            yield Span(position, position + len(key), Form.LEXICON, FrozenMap({"spoken": entries[key]}),
                       recognizer=self.name)
            position += len(key)


@lru_cache(maxsize=128)
def _keys_by_first_character(entries: FrozenMap) -> Mapping[str, tuple[str, ...]]:
    """The lexicon keys by their first character, the longest first, so that a lookup tries only the keys that
    can start at a position, in the order of the whole table. The cache shares the result, so it is read-only."""
    by_first: dict[str, list[str]] = {}
    for key in sorted(entries, key=len, reverse=True):
        by_first.setdefault(key[0], []).append(key)
    return MappingProxyType({first: tuple(keys) for first, keys in by_first.items()})


def _lexicon_limit(text: str, index: int) -> bool:
    return index < 0 or index >= len(text) or not is_word_char(text[index])


@dataclass(frozen=True)
class Cardinal:
    name: str = "cardinal"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        leads = request.data.get("leads", FrozenMap())
        sign_words = request.data.get("sign_words", FrozenMap())
        for number in numbers_in(text, request):
            if number.fraction is not None or (number.sign and number.sign not in sign_words) \
                    or _currency_sign_touches(text, number.start, number.end, request):
                continue
            bounds = _affixes(text, number.start, number.end, request.data)
            proclitic = bounds is not None and bounds[2]
            lead = "" if number.sign or proclitic else _lead(text, number.start, leads)
            if lead:
                after = _suffix(text, number.end, request.data)
                if after is None:
                    continue
                start, end, prefix, suffix = number.start - len(lead), after[0], "", after[1]
            elif bounds is None or (len(number.integer) > 1 and number.integer[0] == "0"):
                continue
            else:
                start, end, prefix, suffix = bounds
            yield Span(start, end, Form.CARDINAL,
                       FrozenMap({"digits": number.integer, "sign": number.sign, "lead": lead, "prefix": prefix,
                                  "suffix": suffix, "script": number.script}), recognizer=self.name)


_DASHES = "-\u2010\u2011\u2012\u2013\u2014\u2212"
"""The hyphen, the dashes and the minus sign."""

_SPACED_MINUS = re.compile("[ \t\u00a0\u202f]+[-\u2212]")
"""A space or a tab, then a minus, as after `5` in `5 -3.5`."""


def _rbnf_spans(text: str, tokens: Sequence[Token], request: Request) -> tuple[Span, ...]:
    """The cardinal and decimal spans of a language with no file (section 6.1), in text order, with each span whose
    minus may mark something else kept as written; `RbnfCardinal` names the cases."""
    key = ("rbnf numbers", text)
    if key in request.memo:
        return request.memo[key]
    symbols = request.data.get("symbols", FrozenMap())
    spans = sorted((*Cardinal.find(RBNF_CARDINAL, text, tokens, request),
                    *Decimal.find(RBNF_DECIMAL, text, tokens, request)), key=lambda span: span.start)
    kept = set()
    for index, span in enumerate(spans):
        minus = _SPACED_MINUS.match(text, span.end)
        if minus and minus.end() < len(text) and text[minus.end()].isdecimal():
            kept.add(index)
        if not span.fields["sign"]:
            continue
        sign = span.start + len(span.fields["prefix"])
        line_start = text.rfind("\n", 0, sign) + 1
        before = text[line_start:sign].rstrip()
        number_end = span.end - len(span.fields["suffix"])
        after = text[number_end:].lstrip()
        group = text[number_end:number_end + 2]
        neighbours = []
        if before and before[-1].isdecimal():
            neighbours.append((index - 1, line_start + len(before) - 1))
        if len(group) == 2 and group[0] in GROUP_SPACES and group[1].isdecimal():
            neighbours.append((index + 1, number_end + 1))
        if neighbours or (before and (before[-1] in _DASHES or before[-1] in symbols)) or after[:1] in symbols:
            kept.add(index)
        for other, digit in neighbours:
            if 0 <= other < len(spans) and spans[other].start <= digit < spans[other].end:
                kept.add(other)
    request.memo[key] = tuple(replace(span, keep=True) if index in kept else span for index, span in enumerate(spans))
    return request.memo[key]


ATTRIBUTIVE = "attributive_cardinal"


def _noun_after(text: str, index: int) -> str:
    """The word after one space at the index, in lowercase and composed letters, or "" with no such word."""
    if text[index:index + 1] not in tuple(GROUP_SPACES):
        return ""
    end = index + 1
    while end < len(text) and is_word_char(text[end]):
        end += 1
    return unicodedata.normalize("NFC", text[index + 1:end]).lower()


@dataclass(frozen=True)
class RbnfCardinal(Cardinal):
    """The cardinal of a language with no file (section 6.1), in the CLDR marks of the locale.

    Each mark reads in its CLDR role in the locale: `1.234` is a group in `tr`, `3,500` a decimal in `nb`. A
    number with a minus stays as written where the minus may mark something else, or where the number goes on past the
    span: a range or a code after a number or a dash, as in `5 -10`, `5--10` and `333 -1234567`; an amount next to
    a symbol of `symbols`, which the language keeps as written, as in `-50 €` and `€ -50`; or a number grouped with
    one of `GROUP_SPACES` that is no group mark of the locale, as in `-1 000`, where the span holds only the first
    group. A minus at the start of a line reads, as in a language file. A line break or a tab groups no digits, so
    in `-5\n10` the `10` of the next line reads.

    The number next to such a minus number stays as written too, so that a second pass finds the digit next to the
    minus again (section 11): `5` in `5 -10`, and `000` in `-1 000`. So does a number before a space, a minus and a
    digit that no number covers, as `5` in `5 -3.5` where the full stop groups. A dash is no digit, so `5` in
    `5--10` reads.

    2 to 19 and 100 with one space and a noun of `attributive_nouns` after them take the name `ATTRIBUTIVE`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        nouns = attributive_nouns(request.language.code)
        for span in _rbnf_spans(text, tokens, request):
            if span.form is not self.form:
                continue
            number = bounded_integer(span.fields["digits"]) if nouns else None
            attributive = number is not None and (2 <= number <= 19 or number == 100) \
                and _noun_after(text, span.end) in nouns
            yield replace(span, recognizer=ATTRIBUTIVE) if attributive else span


@dataclass(frozen=True)
class Decimal:
    name: str = "decimal"
    form: Form = Form.DECIMAL

    def numbers(self, text: str, request: Request) -> Sequence[Number]:
        return numbers_in(text, request)

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in self.numbers(text, request):
            if number.fraction is None or _currency_sign_touches(text, number.start, number.end, request):
                continue
            bounds = _affixes(text, number.start, number.end, request.data)
            if bounds is None:
                continue
            start, end, prefix, suffix = bounds
            yield Span(start, end, Form.DECIMAL, number.amount(prefix, suffix), recognizer=self.name)


@dataclass(frozen=True)
class RbnfDecimal(Decimal):
    """The decimal of a language with no file (section 6.1), in the CLDR marks of the locale, as `RbnfCardinal`
    reads a cardinal. A sign with no word in `sign_words` and an integer part with a leading zero, as in `03.5`, keep
    the number as written, as they keep a cardinal. So does a fraction of zeros, as in `3.0`: RBNF reads it as
    the integer, without the zeros that the text writes."""

    def numbers(self, text: str, request: Request) -> Sequence[Number]:
        sign_words = request.data.get("sign_words", FrozenMap())
        return tuple(number for number in numbers_in(text, request)
                     if not (number.sign and number.sign not in sign_words)
                     and not (len(number.integer) > 1 and number.integer[0] == "0")
                     and (number.fraction is None or number.fraction.strip("0")))

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return (span for span in _rbnf_spans(text, tokens, request) if span.form is self.form)


_FRACTION = re.compile("[-+−]?[0-9]+/[0-9]+")
_DATE = re.compile("[0-9]+/[0-9]+/[0-9]+|[0-9]+-[0-9]+-[0-9]+|[0-9]+[.][0-9]+[.][0-9]+")
_HOUR = re.compile("[0-9][0-9]?")
_JOINERS = "/:.,-–"
_JOINER_DIGIT = re.compile(f"[{re.escape(_JOINERS)}][0-9]")
_OPENERS = "([{«\"'“‘"
"""The opening brackets and quotes that may stand right before a word."""
_DIGIT_RUN = re.compile("[0-9]+")


@lru_cache(maxsize=8)
def _phone_pattern(spaces: str) -> re.Pattern:
    """A run of digit groups that a space of `spaces`, a full stop or a hyphen parts. A `+` and a space can start it,
    as can a group in brackets with a `+`, as `(+34)`, or with spaces, as `(0 57 42)`. A group in brackets can follow
    a space, with a space after it or not, as `(0)` in `+49 (0) 711` and `0049 (0)761 208-6000`. A run that starts
    with `+`, a bracket or `0` also takes a slash or a dash with a space beside it, as in `0211 / 160 90 157`."""
    space = f"[{re.escape(spaces)}]"
    lead = "(?:[(][+]?[0-9]+(?: [0-9]+)*[)] ?)?"
    joiner = f"{space}|[.-]|{space}[(][0-9]+[)] ?"
    # A run that starts with `+`, a bracket or `0` also takes a slash or a dash with a space beside it.
    wide = f"(?=[+(0])(?:[+] ?)?{lead}[0-9]+(?:(?:{joiner}| [/–-] ?|[/–-] )[0-9]+)*"
    return re.compile(f"{wide}|(?:[+] ?)?{lead}[0-9]+(?:(?:{joiner})[0-9]+)*")


@lru_cache(maxsize=8)
def _grouped_number(spaces: str) -> re.Pattern:
    return re.compile(f"0|[1-9][0-9]*|[1-9][0-9]{{0,2}}(?:[{re.escape(spaces)}][0-9]{{3}})+")


def _cluster_edge(text: str, start: int, end: int) -> bool:
    """Whether no digit, and no cluster mark between two digits, continues text[start:end] on either side.

    A mark before a sign joins no two digits, so `-1/2` in `$12.-1/2` has an edge. `classify` holds it until a
    span reads `12`, as on a second pass."""
    before_ok = start == 0 or not (text[start - 1].isdecimal()
                                   or (text[start - 1] in _JOINERS and start > 1 and text[start - 2].isdecimal()
                                       and text[start].isdecimal()))
    after_ok = end == len(text) or not (text[end].isdecimal()
                                        or (text[end] in _JOINERS and end + 1 < len(text) and text[end + 1].isdecimal()))
    return before_ok and after_ok


def _edge(text: str, start: int, end: int) -> bool:
    """Whether no word character, digit or cluster mark continues text[start:end] on either side."""
    return _cluster_edge(text, start, end) and is_bounded(text, start, end)


def digit_run_matches(pattern: re.Pattern | str, folded: str) -> Iterator[re.Match]:
    """The matches of `pattern.finditer(folded)`, for a pattern that starts with an optional character that is no
    digit and then `[0-9]+`, as `[-+−]?[0-9]+/[0-9]+`, or with `[0-9]{1,3}` and a character that is no digit, as
    `SPACE_GROUPS`.

    `finditer` tries each start inside a digit run, and each try reads to the end of the run, so one long run takes
    quadratic time. A `[0-9]+` match that starts inside a run also starts one digit earlier. A `[0-9]{1,3}` match
    starts in the last three digits of a run, and it also starts at the first of them. So the scan tries only the
    character before each run, its first digit and its third digit from the end, and takes linear time."""
    pattern = re.compile(pattern)
    end = 0
    for run in _DIGIT_RUN.finditer(folded):
        if run.end() <= end:
            continue
        first = max(run.start(), end)
        for start in (first - 1, first) if run.end() - first <= 3 else (first - 1, first, run.end() - 3):
            if start >= end and (match := pattern.match(folded, start)) is not None:
                yield match
                end = match.end()
                break


def grouped_matches(pattern: re.Pattern | str, text: str, request: Request) -> Iterator[tuple[str, int, int]]:
    """The matches of `digit_run_matches` in the folded text, each as the text it matched and its span in `text`.

    The pattern reads the text without the spaces that `find_numbers` reads as group marks (`group_spaces`), so a
    `[0-9]+` of the pattern reads `1 000` whole, as `find_numbers` does: `1 000-2 000` is one range of two numbers,
    and no match starts or ends inside `1 000`. A language with no space in a run of group marks reads the folded
    text as it is."""
    key = ("grouped", text)
    if key not in request.memo:
        folded = fold_digits(text)
        spaces = frozenset(group_spaces(text, number_marks(request.data, request.params.decimal_mark),
                                        declared_marks(request.data)))
        kept = tuple(i for i in range(len(text)) if i not in spaces)
        request.memo[key] = (folded, "".join(folded[i] for i in kept), kept) if spaces else (folded, folded, None)
    _, view, kept = request.memo[key]
    for match in digit_run_matches(pattern, view):
        start, end = match.span()
        if kept is not None:
            start, end = kept[start], kept[end - 1] + 1
        yield match.group(), start, end


def _affixed_matches(pattern: re.Pattern, text: str, request: Request) \
        -> Iterator[tuple[str, int, int, int, int, str, str]]:
    """The matches of `grouped_matches`, each with the span it matched, and the start and the end of the span with
    its declared affixes, which no word character, digit or cluster mark continues on either side."""
    for written, matched_start, matched_end in grouped_matches(pattern, text, request):
        bounds = _affixes(text, matched_start, matched_end, request.data)
        start, end, prefix, suffix = bounds if bounds is not None else (matched_start, matched_end, "", "")
        if _edge(text, start, end):
            yield written, matched_start, matched_end, start, end, prefix, suffix


GAPS = ("", " ", "\u00a0")
"""The gaps that may stand between a number and its unit, symbol, percent sign or scale word: none, a space and a
no-break space. A language that writes other gaps lists them all in `number_gaps`."""


def number_gaps(data) -> tuple[str, ...]:
    """The gaps of the language between a number and its unit, symbol, percent sign or scale word."""
    return tuple(data.get("number_gaps", GAPS))


def unit_after(text: str, end: int, units: Iterable[str], gaps: Sequence[str] = GAPS) -> bool:
    """Whether a unit of the language follows text[:end], attached or after one gap. A unit symbol before an
    apostrophe and a letter is an elided word."""
    return any(text.startswith(gap + unit, end) and is_bounded(text, end + len(gap), end + len(gap) + len(unit))
               and not elided(text, end + len(gap) + len(unit)) for gap in gaps for unit in units)


def proper_fraction(top: int | None, bottom: int | None) -> bool:
    """Whether a fraction may be the fraction of a mixed number: a denominator from 2 to 100 and a smaller numerator
    above zero."""
    return top is not None and bottom is not None and 2 <= bottom <= 100 and 0 < top < bottom


@lru_cache(maxsize=64)
def _currency_beside(pairs: tuple[tuple[str, str], ...],
                     gaps: tuple[str, ...]) -> tuple[re.Pattern, re.Pattern, int] | None:
    """A pattern of a currency symbol and a gap before a number, a pattern of a gap and a currency symbol after a
    number, and the most characters that the first one matches, or None with no symbol. The patterns run on the text
    with its digits folded. Group 1 of the first pattern and group 2 of the second hold a digit and a gap on the other
    side of the symbol, which make the symbol the symbol of that number, as `€` in `5€ 2 1/2`; the other group holds
    the symbol."""
    if not pairs:
        return None
    symbol = "|".join(re.escape(symbol) for symbol, _ in pairs)
    gap = "|".join(map(re.escape, sorted(gaps, key=len, reverse=True)))
    width = 1 + 2 * max(map(len, gaps), default=0) + max(len(symbol) for symbol, _ in pairs)
    before = re.compile(f"([0-9](?:{gap}))?({symbol})(?:{gap})")
    return before, re.compile(f"(?:{gap})({symbol})((?:{gap})[0-9])?"), width


MIXED_GAPS = (" ", "\u00a0")
"""The gaps between the whole part and the fraction of a mixed number: a space and a no-break space."""


def whole_part(text: str, start: int, end: int, gaps: Sequence[str] = MIXED_GAPS) -> int | None:
    """The start of the whole part of a mixed number whose fraction is text[start:end], as `2` in `2 1/2`, or None.

    The whole part is a run of digits, then one gap of `gaps`. It is no whole part when a word character or a
    cluster mark between two digits touches it, as in `A2 1/2`, `1,2 1/2`, `1:2 1/2` and `3-2 1/2`, or when another
    group of digits and a gap stand before it or after the fraction, as in `5 1 1/2` and `1 1/2 3`."""
    gap = start - 1
    if gap < 1 or text[gap] not in gaps or not text[gap - 1].isdecimal():
        return None
    begin = gap - 1
    while begin and text[begin - 1].isdecimal():
        begin -= 1
    longer = (begin >= 2 and text[begin - 1] in gaps and text[begin - 2].isdecimal()) \
        or (end + 1 < len(text) and text[end] in gaps and text[end + 1].isdecimal())
    if longer or (begin and is_word_char(text[begin - 1])) or not _cluster_edge(text, begin, gap):
        return None
    return begin


VULGAR_FRACTIONS = {"¼": ("1", "4"), "½": ("1", "2"), "¾": ("3", "4"), "⅐": ("1", "7"), "⅑": ("1", "9"),
                    "⅒": ("1", "10"), "⅓": ("1", "3"), "⅔": ("2", "3"), "⅕": ("1", "5"), "⅖": ("2", "5"),
                    "⅗": ("3", "5"), "⅘": ("4", "5"), "⅙": ("1", "6"), "⅚": ("5", "6"), "⅛": ("1", "8"),
                    "⅜": ("3", "8"), "⅝": ("5", "8"), "⅞": ("7", "8")}
"""The vulgar fractions of Unicode 17.0 `UnicodeData.txt` with a numerator above zero, as their decompositions
give them: `00BD;VULGAR FRACTION ONE HALF;...;<fraction> 0031 2044 0032`."""


@dataclass(frozen=True)
class Fraction:
    name: str = "fraction"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        """A symbol of the language next to the fraction or a unit after it leaves a reading that is not clear,
        as in `$5/6` and `3/4 kg`, so the fraction stays as written, as do digits from two digit sets.

        A proper fraction after a whole part (`whole_part`) is a mixed number, as `2 1/2`, and its span holds the
        whole part in the field `whole`. A leading zero in a field, a sign before the whole part, a symbol next to
        the span, a unit after it, a currency symbol next to it that no other number holds and that `SYMBOL` does not
        read in part, as in `2 1/2 €`, or digits from two digit sets keep the mixed number as written. The span of
        the fraction alone follows, and it reads only where another span claims the whole part first."""
        symbols = request.data.get("symbols", FrozenMap())
        units = unit_table(request)
        reads = SYMBOL in request.language.recognizers
        for written, matched_start, matched_end, start, end, prefix, suffix in _affixed_matches(_FRACTION, text,
                                                                                                 request):
            sign = "-" if written[0] in "-−" else "+" if written[0] == "+" else ""
            numerator, denominator = written.lstrip("-+−").split("/")
            if sign and matched_start > 0 and is_word_char(text[matched_start - 1]):
                continue
            unit = unit_after(text, end, units, number_gaps(request.data))
            unclear = (not (_free_before(text, start, symbols) and _free_after(text, end, symbols)) or unit
                       or not one_digit_set(text[matched_start:matched_end]))
            top, bottom = bounded_integer(numerator), bounded_integer(denominator)
            begin = None if sign or prefix or not proper_fraction(top, bottom) else whole_part(text, start, end)
            if begin is not None:
                patterns = _currency_beside(currency_symbols(request), number_gaps(request.data))
                currency = False
                if patterns is not None:
                    before, after, width = patterns
                    folded = request.memo[("grouped", text)][0]
                    beside = ((next((match for match in before.finditer(folded, max(0, begin - width), begin)
                                     if match.end() == begin), None), 2, 1), (after.match(folded, end), 1, 2))
                    currency = any(match is not None and match.group(other) is None
                                   and not (reads and any(reads_symbol(text, index, request)
                                                          for index in range(*match.span(symbol))))
                                   for match, symbol, other in beside)
                signed_whole = begin and text[begin - 1] in SIGNS and not (begin > 1 and text[begin - 2].isdecimal())
                keep = ("0" in (fold_digits(text[begin]), numerator[0], denominator[0]) or signed_whole or unit
                        or not (_free_before(text, begin, symbols) and _free_after(text, end, symbols))
                        or currency
                        or not one_digit_set(text[begin:start - 1] + text[matched_start:matched_end]))
                yield Span(begin - 1 if signed_whole else begin, end, Form.FRACTION,
                           FrozenMap({"whole": fold_digits(text[begin:start - 1]), "numerator": numerator,
                                      "denominator": denominator, "sign": "", "suffix": suffix}),
                           recognizer=self.name, keep=keep)
            denominators = request.data.get("fraction_denominators", ())
            if unclear or (bottom is not None and (2 <= bottom <= 100 or denominator in denominators)
                           and top is not None and top < bottom):
                yield Span(start, end, Form.FRACTION,
                           FrozenMap({"whole": "", "numerator": numerator, "denominator": denominator, "sign": sign,
                                      "prefix": prefix, "suffix": suffix}), recognizer=self.name, keep=unclear)


@dataclass(frozen=True)
class Idiom:
    name: str = "idiom"
    form: Form = Form.IDIOM

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for key in request.data.get("idioms", FrozenMap()):
            position = text.find(key)
            while position != -1:
                end = position + len(key)
                bounds = _affixes(text, position, end, request.data, ())
                if bounds is not None and not (bounds[1] < len(text) and text[bounds[1]] == "/"):
                    start, stop, prefix, suffix = bounds
                    yield Span(start, stop, Form.IDIOM, FrozenMap({"key": key, "prefix": prefix, "suffix": suffix}),
                               recognizer=self.name)
                position = text.find(key, end)


@lru_cache(maxsize=16)
def _range_patterns(marks: tuple[str, ...]) -> tuple[re.Pattern, re.Pattern]:
    """The pattern of two numbers that one of the marks joins, and the pattern of the marks."""
    mark = "|".join(map(re.escape, marks))
    return re.compile(f"[0-9]+(?:{mark})[0-9]+"), re.compile(mark)


@dataclass(frozen=True)
class Range:
    name: str = "range"
    form: Form = Form.RANGE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        """Two numbers that a mark of the `range_marks` table joins. A pair that does not go up, as in `2024-25`,
        and digits from two digit sets keep the whole range as written."""
        marks = request.data.get("range_marks", ())
        if not marks:
            return
        pattern, split = _range_patterns(marks)
        for written, matched_start, matched_end, start, end, prefix, suffix in _affixed_matches(pattern, text, request):
            low, high = split.split(written)
            low_value, high_value = bounded_integer(low), bounded_integer(high)
            descending = high_value is not None and (low_value is None or low_value >= high_value)
            yield Span(start, end, Form.RANGE,
                       FrozenMap({"low": low, "high": high, "prefix": prefix, "suffix": suffix}), recognizer=self.name,
                       keep=descending or not one_digit_set(text[matched_start:matched_end]))


@dataclass(frozen=True)
class DateNumeric:
    name: str = "date_numeric"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        folded = fold_digits(text)
        for match in digit_run_matches(_DATE, folded):
            start, end = match.span()
            if not (_cluster_edge(text, start, end) and one_digit_set(text[start:end])):
                continue
            fields = tuple(_DATE_SEPARATORS.split(match.group()))
            resolved = resolve_date(fields, request.params.date_order)
            bounds = _affixes(text, match.start(), match.end(), request.data)
            if resolved is None or bounds is None:
                continue
            year, month, day, order = resolved
            start, end, prefix, suffix = bounds
            yield Span(start, end, Form.DATE,
                       FrozenMap({"year": year, "month": month, "day": day, "written_order": order,
                                  "month_written": "digits", "era": "", "prefix": prefix, "suffix": suffix}),
                       recognizer=self.name)


def _period_after(text: str, end: int, periods) -> tuple[str, int] | None:
    """The day period written after a time, with its end: `pm` in `2:30 pm`, `am` in `9am`."""
    rest = text[end:]
    gap = len(rest) - len(rest.lstrip(" "))
    if gap > 1:
        return None
    for period, spellings in periods.items():
        for spelling in sorted(spellings, key=len, reverse=True):
            stop = end + gap + len(spelling)
            if text.startswith(spelling, end + gap) and (stop == len(text) or not is_word_char(text[stop])):
                return period, stop
    return None


@lru_cache(maxsize=32)
def _clock_pattern(mark: str, seconds: bool, closes_hour: bool) -> re.Pattern:
    mark = re.escape(mark)
    minutes = "[0-9][0-9]" + (f"(?:{mark}[0-9][0-9])?" if seconds else "")
    if closes_hour:
        minutes = f"(?:{minutes})?"
    return re.compile(f"[0-9][0-9]?{mark}{minutes}")


@dataclass(frozen=True)
class TimeClock:
    """`at 14:30`, `at 14:30:05`, `2:30 pm`, `9am`, with the evidence rule of section 4.2, and `9am-5pm`.

    The `clock_marks` table gives each mark between the hour and the minutes, whether a seconds field may follow
    with the same mark, and the evidence that the time needs: `evidence` (a time word, a time suffix or a day
    period), `day_period` (a written day period, as for `9.30 am` in English, where `9.30` alone is a decimal) or
    `none` (the mark itself, as for `14h30` in Portuguese). A mark with `closes_hour` may also close an hour with
    no minutes, as for `14h` in Portuguese. A seconds field is no evidence, because a duration such as `1:23:45`
    has one. Any other hour with no minutes needs a written day period, as in `9am`. A time word is no evidence
    when a word of `time_vetoes` comes after the number, as in Dutch `om 1.15 euro`. A phrase of `time_leads` right
    before the number is evidence as a time word is, as Dutch `het is` in `Het is 2:30`. A word of `time_after_words` right after the number is evidence too."""
    name: str = "time_clock"
    form: Form = Form.TIME

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._times(text, tokens, request), text, request)

    def _times(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        time_words = frozenset(w.lower() for w in data.get("time_words", ()))
        time_leads = tuple(tuple(lead.split()) for lead in data.get("time_leads", ()))
        lead_limit = max((len(lead) for lead in time_leads), default=1)
        vetoes = frozenset(data.get("time_vetoes", ()))
        after_words = frozenset(data.get("time_after_words", ()))
        periods = data.get("day_periods", FrozenMap())
        suffixes = data.get("time_suffixes", ())
        folded = fold_digits(text)
        clocks = []
        for clock in data.get("clock_marks", ()):
            pattern = _clock_pattern(clock["mark"], clock["seconds"], clock.get("closes_hour", False))
            clocks.append((pattern, clock["mark"], clock["needs"]))
        for pattern, mark, needs in (*clocks, (_HOUR, "", "day_period")):
            for match in pattern.finditer(folded):
                start, end = match.span()
                if (not _cluster_edge(text, start, end) or (start and is_word_char(text[start - 1]))
                        or not one_digit_set(text[start:end])):
                    continue
                if mark:
                    parts = match.group().split(mark)
                    fields = clock_fields(parts[0], parts[1] or "00", parts[2] if len(parts) == 3 else None)
                else:
                    fields = (int(match.group()), 0, None)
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
                elif needs == "day_period":
                    continue
                suffix = next((s for s in suffixes if text.startswith(s, end)), "")
                if end + len(suffix) < len(text) and is_word_char(text[end + len(suffix)]):
                    continue
                before = tuple(w.lower() for w in clause_window(text, words, start, end, -1, limit=lead_limit,
                                                               breaks=breaks))
                if not (needs == "none" or period is not None or suffix):
                    after = clause_window(text, words, start, end, 1, limit=1, breaks=breaks)
                    if not (before and before[-1] in time_words
                            or any(before[-len(lead):] == lead for lead in time_leads)
                            or after and after[0].lower() in after_words):
                        continue
                    if after and after[0] in vetoes:
                        continue
                yield Span(start, end + len(suffix), Form.TIME,
                           FrozenMap({"hour": hour, "minute": minute, "second": second, "period": period,
                                      "suffix": suffix}), trail=trail, recognizer=self.name)


def _starts_word(text: str, start: int) -> bool:
    """Whether text[start] starts a word: the start of the text, a space or an opening bracket or quote comes before
    it, or a dash right after a digit, which joins a range as in `%10-%20`."""
    before = text[start - 1] if start else " "
    return before.isspace() or before in _OPENERS \
        or before in "-\u2013" and start >= 2 and text[start - 2].isdecimal()


def _size(number: Number) -> tuple[int, str, str]:
    """A key that orders unsigned numbers by value, with no limit on their digits."""
    integer = number.integer.lstrip("0")
    return len(integer), integer, (number.fraction or "").rstrip("0")


def number_pairs(text: str, request: Request) -> Iterator[tuple[Number, Number]]:
    """The pairs of unsigned numbers that a mark of the `range_marks` table joins with no space, the lower one first,
    as `10-20` in `10-20%` and in `$10-20`. A pair that a joiner and a digit continue, as in `10-20-30%`, a pair of
    two digit sets and a number with a leading zero, as in `05-10%`, give nothing."""
    numbers = [number for number in numbers_in(text, request) if not number.sign]
    by_start = {number.start: number for number in numbers}
    for low in numbers:
        for mark in request.data.get("range_marks", ()):
            high = by_start.get(low.end + len(mark))
            if (high is not None and text.startswith(mark, low.end) and one_digit_set(text[low.start:high.end])
                    and not any(_zero_padded(text, number) for number in (low, high))
                    and _size(low) < _size(high)
                    and _cluster_edge(text, low.start, high.end) and not _continued(text, high.end)):
                yield low, high


def _closes_amount(text: str, end: int, request: Request) -> bool:
    """Whether an amount, and at most one gap, ends text[:end], so that a symbol there belongs to it, as `€` in
    `5 € 10-20`, `2½ € 10-20`, `5 million € 10-20` and `cinq € 10-20`."""
    def less_gap(at: int) -> int:
        return at - next((len(gap) for gap in number_gaps(request.data) if gap and text.endswith(gap, 0, at)), 0)

    def digits_end(at: int) -> bool:
        return at > 0 and (text[at - 1].isdecimal() or text[at - 1] in VULGAR_FRACTIONS)

    end = less_gap(end)
    return (digits_end(end)
            or any(text.endswith(scale, 0, end) and digits_end(less_gap(end - len(scale)))
                   for scale in request.data.get("scales", ()))
            or end > 0 and end in _number_words(text, request))


def _stands_alone(text: str, start: int, end: int, marks: Sequence[str], request: Request) -> bool:
    """Whether the range text[start:end] has no other currency symbol or percent sign of `marks` beside it, as in
    `$5-10 CAD`, `USD $5-10` and `10-20 % %`, and no fraction that goes on after it, as in `$2-3½` and `$2-3 1/2`. A mark of
    the amount before it or after it, as in `5 € 10-20 $` and `$10-20 €5`, is no mark of the range."""
    gaps = ("", *(gap for gap in number_gaps(request.data) if gap))
    for gap in gaps:
        after = end + len(gap)
        if text.startswith(gap, end) and (text[after:after + 1] in VULGAR_FRACTIONS or _FRACTION.match(text, after)):
            return False
        for mark in marks:
            stop, begin = after + len(mark), start - len(gap) - len(mark)
            if text.startswith(gap + mark, end) and not text[stop:stop + 1].isdecimal() \
                    and not (mark[-1].isalpha() and is_word_char(text[stop:stop + 1] or " ")):
                return False
            if begin >= 0 and text.startswith(mark + gap, begin) and not _closes_amount(text, begin, request) \
                    and not (mark[0].isalpha() and begin and is_word_char(text[begin - 1])):
                return False
    return True


@dataclass(frozen=True)
class PercentRange:
    """`10-20%`: two numbers that a range mark joins and one percent sign after them, which belongs to both. The
    `10%-20%` that writes the sign twice reads through `Percent`. A range with another sign beside it, as in `10-20 % %`,
    is no range of this form (`_stands_alone`). In a language with no `range_word` the range stays as written."""
    name: str = "percent_range"
    form: Form = Form.PERCENT

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        signs = request.data["percent"]["signs"]
        marks = (*signs, *(char for char in dict.fromkeys(text) if unicodedata.category(char) == "Sc"))
        for low, high in number_pairs(text, request):
            for mark in (gap + sign for gap in number_gaps(request.data) for sign in signs):
                end = high.end + len(mark)
                if text.startswith(mark, high.end) and _stands_alone(text, low.start, end, marks, request) \
                        and (bounds := _affixes(text, low.start, end, request.data, ())) is not None:
                    yield Span(bounds[0], bounds[1], Form.PERCENT,
                               FrozenMap({"amount": (low.amount(), high.amount()), "sign_position": "after",
                                          "prefix": bounds[2], "suffix": bounds[3]}), recognizer=self.name,
                               keep=not request.data.get("range_word"))
                    break


def _spaced_capital(text: str, end: int) -> bool:
    """Whether one space and a capital letter that can be a scale follow text[:end], with no more of a word after it, as
    in `$5-10 M` and not in `$10-20 T-shirts` and `$5-10 B&B`."""
    return (text[end:end + 1] in tuple(GROUP_SPACES) and text[end + 1:end + 2] in tuple("KMBT")
            and text[end + 2:end + 3] not in tuple("-\u2011&'\u2019") and not is_word_char(text[end + 2:end + 3] or " "))


@dataclass(frozen=True)
class MoneyRange:
    """`$10-20` and `10-20 €`: two numbers that a range mark joins and one currency symbol, before them or after them,
    which belongs to both. A scale word after the second number belongs to both too, as in `$10-20 million`. A pair
    before a percent sign is no amount, and neither is a pair with a second currency sign beside it, as in `0–2$€0`.
    The `$10-$20` that writes the symbol twice reads through `Money`, and so does a range with a second symbol or code, as
    in `$1-5 USD`, or with the symbol of the amount before it, as in `5 € 10-20` (`_stands_alone`, `_closes_amount`). A
    sign before the symbol, as in `-$10-20`, leaves open whether it belongs to both numbers, so the range stays as written,
    and so it does with no `range_word`.
    With `capitals_touch`, a scale in capitals counts only when it touches the number: English `$10-20 T-shirts` writes
    a word of its own after the space, `$5-10 M` is not clear, and French `10-20 M€` writes the scale there."""
    name: str = "money_range"
    form: Form = Form.MONEY
    capitals_touch: bool = False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        symbols = tuple(pair for pair in currency_symbols(request) if pair[0] in text)
        pairs = tuple(number_pairs(text, request)) if symbols else ()
        if not pairs:
            return
        codes = (code for code in currency_table(request) if code in text)
        marks = (*dict.fromkeys((*(symbol for symbol, _ in symbols), *codes)), *request.data["percent"]["signs"])
        for low, high in pairs:
            if self.capitals_touch and _spaced_capital(text, high.end):
                continue
            span = next(self._candidates(text, low, high, symbols, marks, request), None)
            if span is not None:
                yield span

    def _candidates(self, text: str, low: Number, high: Number, symbols: Sequence[tuple[str, str]],
                    marks: Sequence[str], request: Request) -> Iterator[Span]:
        """The readings of one pair, each with a symbol that belongs to it, the longest symbol first."""
        for symbol, code in symbols:
            for start, end, scale in self._sides(text, low.start, high.end, symbol, request):
                if not _stands_alone(text, start, end, marks, request):
                    continue
                signed_symbol = 0 < start < low.start and text[start - 1] in SIGNS and _free_before(text, start - 1, ())
                start -= signed_symbol
                bounds = _affixes(text, start, end, request.data, ())
                if bounds is not None and not any(unicodedata.category(char) == "Sc"
                                                  for char in text[max(start - 1, 0):start] + text[end:end + 1]):
                    yield Span(bounds[0], bounds[1], Form.MONEY,
                               FrozenMap({"amount": (low.amount(), high.amount()), "currency": code,
                                          "written_symbol": symbol, "scale": scale, "prefix": bounds[2],
                                          "suffix": bounds[3]}), recognizer=self.name,
                               keep=signed_symbol or not request.data.get("range_word"))

    def _sides(self, text: str, start: int, end: int, symbol: str,
               request: Request) -> Iterator[tuple[int, int, str]]:
        """The bounds and the scale of the numbers text[start:end] with the symbol before them, then after them."""
        gaps = number_gaps(request.data)
        scale, scaled = _scale(text, end, sorted(request.data.get("scales", ()), key=len, reverse=True), gaps)
        if self.capitals_touch and scale.isupper() and scaled > end + len(scale):
            scale, scaled = "", end
        lead = next((symbol + gap for gap in gaps if text.endswith(symbol + gap, 0, start)), "")
        if lead and (lead == symbol or not _closes_amount(text, start - len(lead), request)):
            yield start - len(lead), scaled, scale
        for at, held in dict.fromkeys(((scaled, scale), (end, ""))):
            for gap in gaps:
                if text.startswith(gap + symbol, at):
                    yield start, at + len(gap + symbol), held
                    return


@dataclass(frozen=True)
class Percent:
    """`20%`, and `10%-20%`, where a dash alone between two percentages reads the range word. A dash right after
    a percent sign is no minus sign. A sign before its number starts a word (`_starts_word`), so the escape `%20` in
    `?q=%20` stays as written."""
    name: str = "percent"
    form: Form = Form.PERCENT

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._percents(text, request), text, request)

    def _percents(self, text: str, request: Request) -> Iterator[Span]:
        percent = request.data.get("percent")
        if percent is None:
            return
        for number in numbers_in(text, request):
            if number.sign and any(text.endswith(sign, 0, number.start) for sign in percent["signs"]):
                number = replace(number, start=number.start + 1, sign="")
            sides = []
            if percent["position"] in ("after", "either"):
                for sign in percent["signs"]:
                    for gap in number_gaps(request.data):
                        end = number.end + len(gap) + len(sign)
                        if text.startswith(gap + sign, number.end) \
                                and (bounds := _affixes(text, number.start, end, request.data, ())) is not None:
                            sides.append(("after", bounds))
            if percent["position"] in ("before", "either"):
                for sign in percent["signs"]:
                    start = number.start - len(sign)
                    if start >= 0 and text[start:number.start] == sign and _starts_word(text, start) \
                            and (bounds := _affixes(text, start, number.end, request.data, ())) is not None:
                        sides.append(("before", bounds))
            for side, (start, end, prefix, suffix) in sides:
                yield Span(start, end, Form.PERCENT,
                           FrozenMap({"amount": number.amount(), "sign_position": side, "prefix": prefix,
                                      "suffix": suffix}), recognizer=self.name)


@dataclass(frozen=True)
class Money:
    """With `scale_before_symbol`, a scale word may also stand between a number and a symbol after it, as in
    `180 mil €`."""
    name: str = "money"
    form: Form = Form.MONEY
    scale_before_symbol: bool = False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._amounts(text, tokens, request), text, request)

    def _amounts(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        """A currency symbol before or after a number. Before a symbol that comes first, a sign may stand, and
        after its number a scale word of the language, attached or after one space: `-$5`, `$2 million`, `$1m`.

        Each symbol next to a number gives a candidate, before the number and after it, and the claim takes the first
        that no earlier span holds. So a symbol that one amount reads is not the symbol of the next number: in
        `5 R$ 10£` the second amount is `10£`. A symbol that a phone number holds is still free for the amount after
        it: `Call 999 £ 5 now.` reads "five pounds". A number with a decimal comma in a variety with the decimal
        point reads only next to `€` (`_comma_decimals`). The whole part of a mixed number, as `$2` in `$2 1/2`, is no
        amount."""
        every_symbol = tuple(pair for pair in currency_symbols(request) if pair[0] in text)
        euro = tuple((symbol, code) for symbol, code in every_symbol if code == "EUR")
        scales = sorted(request.data.get("scales", FrozenMap()), key=len, reverse=True)
        numbers = [(number, every_symbol) for number in self.numbers(text, tokens, request)]
        numbers += [(number, euro) for number in _comma_decimals(text, request)]
        folded = fold_digits(text) if "/" in text else text
        for number, symbols in numbers:
            fraction = _FRACTION.match(folded, number.end + 1)
            if fraction and fraction.group()[0] not in SIGNS:
                if (proper_fraction(*map(bounded_integer, fraction.group().split("/")))
                        and whole_part(text, fraction.start(), fraction.end()) == number.start):
                    continue
            if number.sign:
                continue
            for symbol, code in symbols:
                for (start, end, prefix, suffix), sign, scale in self._sides(text, number, symbol, scales, request):
                    yield Span(start, end, Form.MONEY,
                               FrozenMap({"amount": FrozenMap({**number.amount(), "sign": sign}), "currency": code,
                                          "written_symbol": symbol, "scale": scale, "prefix": prefix,
                                          "suffix": suffix}), recognizer=self.name)

    def numbers(self, text: str, tokens: Sequence[Token], request: Request) -> Sequence[Number]:
        """The numbers that a currency symbol may stand next to."""
        return numbers_in(text, request)

    def _sides(self, text: str, number: Number, symbol: str, scales: Sequence[str],
               request: Request) -> Iterator[tuple[tuple[int, int, str, str], str, str]]:
        """The bounds, the sign and the scale of the amount with the symbol before the number, then of the amount
        with the symbol after it, for each side where the symbol stands."""
        gaps = number_gaps(request.data)
        for gap in gaps:
            start = number.start - len(gap) - len(symbol)
            if start >= 0 and text[start:number.start] == symbol + gap:
                sign = SIGNS.get(text[start - 1], "") if start else ""
                if sign and _free_before(text, start - 1, ()):
                    start -= 1
                else:
                    sign = ""
                scale, end = _scale(text, number.end, scales, gaps)
                if (bounds := _affixes(text, start, end, request.data, ())) is not None:
                    yield bounds, sign, scale
                    break
        scaled = _scale(text, number.end, scales, gaps) if self.scale_before_symbol else ("", number.end)
        for gap in gaps:
            for scale, after in dict.fromkeys((scaled, ("", number.end))):
                end = after + len(gap) + len(symbol)
                if text.startswith(gap + symbol, after) \
                        and (bounds := _affixes(text, number.start, end, request.data, ())) is not None:
                    yield bounds, "", scale
                    return


def _comma_decimals(text: str, request: Request) -> tuple[Number, ...]:
    """In a variety whose decimal mark is the point, the numbers with a decimal comma and one or two digits after
    it, as in `23,88`. The marks of the variety do not parse such a number, because a group has three digits (CLDR
    49 decimal format `#,##0.###` of en, es and de), and only a script that declares the decimal comma gives one.
    CLDR 49 writes a euro amount with this comma in de, es, fr and it (currency format `#,##0.00 ¤`, decimal mark
    `,`)."""
    if request.params.decimal_mark != ".":
        return ()
    comma = tuple(marks for marks in number_marks(request.data, ",") if marks[1] == ",")
    if not comma:
        return ()
    return tuple(number for number in find_numbers(text, comma, declared_marks(request.data))
                 if number.fraction is not None and len(number.fraction) <= 2)


def _scale(text: str, end: int, scales: Sequence[str], gaps: Sequence[str] = GAPS) -> tuple[str, int]:
    """The scale word written after text[:end], attached or after one gap, and the end of the span."""
    for gap in gaps:
        for scale in scales:
            stop = end + len(gap) + len(scale)
            if text.startswith(gap + scale, end) and (stop == len(text) or not is_word_char(text[stop])):
                return scale, stop
    return "", end


def unit_after_number(text: str, end: int, fractional: bool, request: Request,
                      gaps: Sequence[str] | None = None) -> tuple[str, int, str] | None:
    """The unit that follows a number that ends at `end`, after one of the `gaps` (by default `number_gaps`), as its
    symbol, the end of the span with a declared case ending, and that ending."""
    data = request.data
    for gap in number_gaps(data) if gaps is None else gaps:
        if not text.startswith(gap, end):
            continue
        candidates = units_at(text, end + len(gap), request)
        if not gap:
            candidates = (*candidates, *(u for u in joined_table(request) if text.startswith(u, end)))
        if fractional:
            at = end + len(gap)
            candidates = (*candidates, *(u for u in decimal_table(request) if text.startswith(u, at)
                                         and not is_word_char(text[at + len(u):at + len(u) + 1] or " ")))
        found = next(((unit, ending) for unit in candidates
                      if (ending := _suffix(text, end + len(gap) + len(unit), data)) is not None
                      and not (not gap and unit in data.get("spaced_unit_symbols", ()))
                      and not _per_unit(text, end + len(gap) + len(unit))
                      and not _elided(text, end + len(gap) + len(unit), data)), None)
        if found is not None:
            return found[0], found[1][0], found[1][1]
    return None


@dataclass(frozen=True)
class Measure:
    """`10kg`, `25°C`, `5 km/h`, `15x8 cm` and `10 × 20 cm`, where a dimension mark reads as the language's
    word for "by", and `20-25°C`, where a range mark reads as its range word."""
    name: str = "measure"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        relations = {"dimension": data.get("dimension_marks", ()), "range": data.get("range_marks", ())}
        every_mark = tuple(mark for marks in relations.values() for mark in marks)
        numbers = numbers_in(text, request)
        by_start = {n.start: n for n in numbers}
        for index, number in enumerate(numbers):
            before = _prefix(text, number.start, data)
            if before is None or (index and _linked(text, numbers[index - 1].end, every_mark, by_start) is number):
                continue
            amounts, end, relation = [number], number.end, ""
            for kind, marks in relations.items():
                while relation in ("", kind) and (following := _linked(text, end, marks, by_start)) is not None:
                    relation = kind
                    amounts.append(following)
                    end = following.end
            found = unit_after_number(text, end, bool(amounts[-1].fraction), request)
            if found is not None:
                unit, stop, suffix = found
                amount = amounts[0].amount() if len(amounts) == 1 else tuple(a.amount() for a in amounts)
                yield Span(before[0], stop, Form.MEASURE,
                           FrozenMap({"amount": amount, "relation": relation, "unit": unit,
                                      "prefix": before[1], "suffix": suffix}), recognizer=self.name)


@dataclass(frozen=True)
class WordMeasure:
    """`cinque mm`, `un mm` and `tre virgola cinque cm`: a unit of `number_word_units` after a number written in
    words, which numtag reads. A unit after any other word stays as written."""
    name: str = "word_measure"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        listed = data["number_word_units"]
        gap = text.find(" ")
        while gap != -1:
            unit = next(units_at(text, gap + 1, request), None)
            if unit in listed and not text[gap - 1:gap].isdigit() and is_bounded(text, gap + 1, gap + 1 + len(unit)):
                mention = _number_words(text, request).get(gap)
                if mention is not None:
                    integer, _, fraction = mention.value.partition(".")
                    amount = Number(*mention.char_span, "", integer, fraction, "Latn").amount()
                    yield Span(mention.char_span[0], gap + 1 + len(unit), Form.MEASURE,
                               FrozenMap({"amount": amount, "relation": "", "unit": unit}), recognizer=self.name)
            gap = text.find(" ", gap + 1)


def _number_words(text: str, request: Request) -> dict[int, object]:
    """The cardinals and decimals that numtag reads in words, by the end of their words."""
    key = ("number words", text)
    if key not in request.memo:
        from numtag import Form as WordForm, Kind, tag_numbers
        request.memo[key] = {m.char_span[1]: m for m in tag_numbers(text, request.variety.tag)
                             if m.form is WordForm.WORDS and m.kind in (Kind.CARDINAL, Kind.DECIMAL)
                             and is_bounded(text, *m.char_span)}
    return request.memo[key]


@dataclass(frozen=True)
class UnitFirstMeasure:
    """`mm 5`, `cm 3,5` and `kg 70`: a symbol of `unit_first_symbols`, written in lowercase, and then a number.
    The span keeps the order, and the verbalizer reads the unit in the plural form whatever the number. After a word
    of `label_determiners`, as in `al cm 5`, the plural name would not agree, so the symbol stays as written. With
    `stop`, the symbol may carry a full stop, as in `mm. 5`, unless a number comes before it: in `5 mm. 3 volte` the
    stop ends the sentence."""
    name: str = "unit_first_measure"
    form: Form = Form.MEASURE
    stop: bool = False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        by_start = {n.start: n for n in numbers_in(text, request)}
        determiners = request.data["label_determiners"]
        for symbol in request.data["unit_first_symbols"]:
            at = text.find(symbol)
            while at != -1:
                end = at + len(symbol)
                stop = self.stop and text.startswith(". ", end) and not text[:at].rstrip(" ")[-1:].isdigit()
                number = by_start.get(end + 1 + stop)
                if (number is not None and (stop or text[end] == " ") and not number.sign and is_bounded(text, at, end)
                        and _edge(text, number.start, number.end) and not _zero_padded(text, number)
                        and text[:at].rstrip(" ").rsplit(" ", 1)[-1].lower() not in determiners):
                    yield Span(at, number.end, Form.MEASURE,
                               FrozenMap({"amount": number.amount(), "relation": "unit_first", "unit": symbol}),
                               recognizer=self.name)
                at = text.find(symbol, end)


def _zero_padded(text: str, number: Number) -> bool:
    """Whether the number is written with a leading zero before another digit, as `070`: a code, not an amount."""
    head = fold_digits(text[number.start:number.start + 2])
    return head[0] == "0" and head[1:].isdigit()


def _per_unit(text: str, end: int) -> bool:
    """Whether a slash and a letter continue a unit, as in `m/s` when the table holds only `m`."""
    return end + 1 < len(text) and text[end] == "/" and text[end + 1].isalpha()


def _elided(text: str, end: int, data) -> bool:
    """Whether a mark of `elision_marks` and a letter continue a unit, as in `l'eau` after `3 l` in French: the
    unit symbol is the first letter of an elided word."""
    return end + 1 < len(text) and text[end] in data.get("elision_marks", ()) and text[end + 1].isalpha()


def _linked(text: str, end: int, marks: Sequence[str], by_start: dict[int, Number]) -> Number | None:
    """The unsigned number that one of the marks joins to text[:end], with no space or one space on each side."""
    for mark in marks:
        for gap in ("", " "):
            following = by_start.get(end + 2 * len(gap) + len(mark))
            if following is not None and not following.sign and text.startswith(gap + mark + gap, end):
                return following
    return None


def _spoken_words(text: str, tokens: Sequence[Token], marks: Sequence[tuple[int, int, str]],
                  memo: dict) -> tuple[Word, ...]:
    """The context words of the text, where each piece of `marks`, as the characters that `SYMBOL` reads, stands for
    its name. A sequence of such pieces that only spaces part is one word, whose text is the names, so it fills one
    slot of a window however many words the names hold."""
    if not marks:
        return context_words(tokens, memo)
    runs: list[list[tuple[int, int, str]]] = []
    for mark in marks:
        if runs and not text[runs[-1][-1][1]:mark[0]].strip():
            runs[-1].append(mark)
        else:
            runs.append([mark])
    found = [Word(run[0][0], run[-1][1], " ".join(name for _, _, name in run), False) for run in runs]
    starts = [start for start, _, _ in marks]
    for token in tokens:
        first, piece = len(found), token.start
        for start, end, _ in (*marks[bisect_left(starts, token.start):bisect_left(starts, token.end)],
                              (token.end, token.end + 1, "")):
            word = context_word(text[piece:start])
            if word is not None:
                offset = text.index(word, piece)
                found.append(Word(offset, offset + len(word), word, False))
            piece = end
        if len(found) > first:
            found[-1] = replace(found[-1], clause_end=token.clause_end)
    return tuple(sorted(found, key=lambda word: word.start))


def _last_parts(words: str) -> list[str]:
    """The words of a window slot in lower case, each hyphenated word as its last part."""
    return [word.rsplit("-", 1)[-1] for word in words.lower().split()]


_CLOSERS = ".,;:!?)]}»\"'”’…"
_GAP = re.compile("[ \t\n\u00a0\u202f:.()\\[\\]–—-]*")
"""The marks that may stand between a phone word, the function words after it and the run it names."""
_HOUR_GROUP = re.compile("([0-9]{1,2})(?:[.][0-9]{2})?")
"""A last group that may be the hour of a time or a count, as `8` in `0800 123 456 8 am`."""


def _clean_start(text: str, start: int) -> bool:
    """Whether no word character, and no mark after a digit, touches the run from the left."""
    return start == 0 or not (is_word_char(text[start - 1])
                              or (text[start - 1] in _JOINERS and start > 1 and text[start - 2].isdecimal()))


def _clean_end(text: str, end: int) -> bool:
    """Whether the run ends the text, or a space follows it, or a closing mark and then no digit and no mark of a
    number. A digit after a space that is no group space does not join the run, and a first pass reads it, so a second
    pass would see a word there: `0800 123 456` reads in `Call 0800 123 456\xa024 hours`."""
    if end == len(text) or text[end].isspace():
        return True
    return text[end] in _CLOSERS and (end + 1 == len(text) or text[end + 1] in _CLOSERS
                                      or not (text[end + 1].isdecimal() or text[end + 1] in _JOINERS + "+"))


def _glued_extent(text: str, start: int, end: int, symbols: frozenset[int] = frozenset()) -> tuple[int, int]:
    """The run and the digits and marks glued to it on each side, up to a space, a letter or a symbol that reads as
    words after it, less the opening marks before it and the closing marks after it."""
    first, last = start, end
    while first and not (text[first - 1].isspace() or text[first - 1].isalpha()):
        first -= 1
    while first < start and text[first] in _OPENERS:
        first += 1
    while last < len(text) and not (text[last].isspace() or text[last].isalpha() or last in symbols):
        last += 1
    while last > end and text[last - 1] in _CLOSERS:
        last -= 1
    return first, last


@dataclass(frozen=True)
class Telephone:
    """A digit run with phone evidence (section 4.3): `+` or `00` and a country code, a trunk prefix of a region in
    `phone_regions`, a shape of the `phone_shapes` table, or a phone word that names the run.

    A phone word names the run right after it. Function words may stand between them, and then the run needs a group
    mark, a leading `0` or a `+`, as in `Call me at 555 1234.` A run that a word of `list_links` or a comma joins to
    a named run is named too. A named run of 7 to 15 digits is a phone number; a shorter one only when it is a short
    code. A run that a shape of `no_phone_shapes` matches has no evidence.

    A run with evidence reads digit by digit when nothing is glued to it: a space and no digit, a closing mark, or
    the end of the text follow it, and no word character or mark after a digit precedes it. Otherwise the run and
    the characters glued to it up to a space stay as written, and so does a named run that no plan reads: more than
    15 digits, a `+` with no known country code, or digits of two digit sets. The recognizer with `declines` yields
    only these kept spans, and a language places it before the forms that could read a part of the run. A run with
    no evidence gives no span."""
    name: str = "telephone"
    form: Form = Form.TELEPHONE
    declines: bool = False
    spaces: str = " "
    plans: FrozenMap = PHONE_PLANS

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        key = ("telephone", text, self.spaces)
        if key not in request.memo:
            request.memo[key] = tuple(self._runs(text, tokens, request))
        return (span for span, early in request.memo[key] if early == self.declines)

    @staticmethod
    def _reach(text: str, words: Sequence[Word], symbols: frozenset[int], phone_words: frozenset[str],
               function_words: frozenset[str], spoken: dict[int, str]) -> list[tuple[bool, bool, bool] | None]:
        """For each word, where a walk back from it over function words, bracketed words and symbols ends: None when
        it ends before a phone word, else whether the word itself is the phone word, and whether the walk passed a
        function word and a symbol. Each word extends the walk of the word before it, so all runs take linear time.
        A lexicon key counts by its value, as a second pass sees it."""
        reach: list[tuple[bool, bool, bool] | None] = []
        for index, word in enumerate(words):
            # Only the last name of a run of symbols stands right before the next word, as on a second pass.
            if phone_words.intersection(_last_parts(spoken.get(word.end, word.text))[-1:]):
                reach.append((True, False, False))
                continue
            symbol = word.start in symbols
            # A word in square brackets is a reference, as `[1]`, which reads `[um]` on a second pass.
            function = not symbol and (text[word.start - 1:word.start] == "[" and text[word.end:word.end + 1] == "]"
                                       or function_words.issuperset(word.text.lower().split()))
            before = reach[index - 1] if index and _GAP.fullmatch(text, words[index - 1].end, word.start) else None
            reach.append((False, before[1] or function, before[2] or symbol)
                         if before and (symbol or function) else None)
        return reach

    @staticmethod
    def _named(text: str, words: Sequence[Word], reach: Sequence[tuple[bool, bool, bool] | None], start: int,
               end: int, shaped: bool, short_code: bool, function_words: frozenset[str]) -> tuple[bool, bool]:
        """Whether a phone word names the run text[start:end], and whether it names it firmly, so that a second pass
        sees the same words: right before the run, or with only function words between when the run is shaped or a
        short code. A symbol between names it, not firmly, because a first pass reads the symbol as words."""
        index = bisect_right(words, start, key=lambda word: word.end) - 1
        if index < 0 or not _GAP.fullmatch(text, words[index].end, start) or reach[index] is None:
            return False, False
        direct, function, symbol = reach[index]
        if direct:
            return True, True
        after = re.match(r"[^\w\s]*\s*(\w*)", text[end:])
        # A short code past other words needs a function word or the end of its clause after it, so that
        # `Appel du 18 mai` reads a date.
        coded = short_code and (not after[1] or after[1].lower() in function_words)
        return shaped or coded or not function, (shaped or coded) and not symbol

    def _coded(self, written: str, digits: str, codes: Sequence[str]) -> str:
        """The country code after a written `+` or `00`, or "". After `+`, alone or in brackets, a first group of up to
        three digits is the country code as written. After `00`, only a country code of the numbering plans counts,
        so `ISBN 0061959502` has none."""
        plus = _PLUS_CODE.match(written)
        if plus:
            first = plus[1]
            if 1 <= len(first) <= 3 and len(first) < len(digits):
                return first
            return next((code for code in codes if digits.startswith(code)), "")
        if written.startswith("00"):
            return next((code for code in codes if digits.startswith(code, 2)), "")
        return ""

    def _in_run(self, written: str, codes: Sequence[str], shapes: Sequence[re.Pattern], plans) -> bool:
        """Whether a run of 7 to 15 digits holds its own evidence: a country code, a phone shape, or a trunk prefix
        and a length of a numbering plan of the region. A national number after the trunk prefix does not start with
        `0`, so `000 000 000` has no trunk evidence."""
        digits = _NON_DIGITS.sub("", written)
        if not 7 <= len(digits) <= 15:
            return False
        # An area code in brackets with no `0` before other groups, as `(30) 22 48 93 52`, less a year, as
        # `(2012)` in `COM (2012) 139`.
        if re.match("[(](?!(?:1[0-9]|20)[0-9]{2}[)])[1-9][0-9][0-9 ]*[)] ?[0-9]", written):
            return True
        return bool(self._coded(written, digits, codes)) or self._area(written) \
            or any(shape.fullmatch(written) for shape in shapes) or any(
            plan["trunk"] and digits.startswith(plan["trunk"]) and digits[len(plan["trunk"])] != "0"
            and len(digits) - len(plan["trunk"]) in plan["lengths"] for plan in plans)

    @staticmethod
    def _area(written: str) -> bool:
        """Whether a run opens with an area code of 2 to 6 digits that starts with `0`, in any groups, then a slash or a
        dash with a space beside it, and a number of 5 digits or more, as in `0 40 / 33 44 11 33 50`. So
        `0930 – 1500`, `ISSN 0717 - 2877` and `010 001 001 - 3 7 1` have no such evidence."""
        mark = _AREA_MARK.search(written)
        if not mark or not _AREA_CODE.fullmatch(written[:mark.start()]):
            return False
        area, number = (_NON_DIGITS.sub("", part) for part in (written[:mark.start()], written[mark.end():]))
        return 2 <= len(area) <= 6 and len(number) >= 5

    def _grouped(self, written: str) -> bool:
        """Whether each part of a run between its dashes, slashes and brackets reads as one number: one group, or a
        head of 1 to 3 digits and groups of 3 that a group space joins, as `1 500 000` and `2010-2020`."""
        number = _grouped_number(self.spaces)
        return all(number.fullmatch(part.strip(self.spaces))
                   for part in _RUN_PARTS.split(written) if part.strip(self.spaces))

    def _parts(self, written: str) -> Iterator[str]:
        """The parts of the run between its spaces that hold 7 to 15 digits, less the whole run and the parts that
        start with a thousands group of zeros, as `000 000 000` in `1 000 000 000`."""
        edges = [-1, *(index for index, char in enumerate(written) if char in self.spaces), len(written)]
        for left, first in enumerate(edges[:-1]):
            for last in edges[left + 1:]:
                part = written[first + 1:last]
                digits = sum(char.isdigit() for char in part)
                if digits > 15:
                    break
                if digits >= 7 and len(part) < len(written) and not _ZERO_GROUP.match(part):
                    yield part

    def _runs(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[tuple[Span, bool]]:
        """Each span with whether it claims early: a run kept as written for its phone evidence claims before the
        forms that could read a part of it."""
        data = request.data
        folded = fold_digits(text)
        runs = list(_phone_pattern(self.spaces).finditer(folded))
        if not runs:
            return
        phone_words = frozenset(w.lower() for w in data.get("phone_words", ()))
        function_words = frozenset(w.lower() for w in data.get("function_words", ()))
        # A `1` that reads as a function word, as the article `un` or `um`, is one already on the first pass.
        if data.get("digit_words", ("", ""))[1].lower() in function_words:
            function_words |= {"1"}
        pieces = named_pieces(text, request)
        symbols = frozenset(start for start, _, _ in pieces)
        # In a language that reads abbreviations, a key of an abbreviation table counts by its reading, as a second
        # pass sees it: `i.e.` is "that is".
        readings = {key: value for table in ("number_abbreviations", "abbreviations")
                    for key, value in data.get(table, {}).items() if value is not None} \
            if Form.ABBREVIATION in request.params.forms else {}
        abbreviations = [(span.start, span.end, readings[span.fields["key"]])
                         for span in (Abbreviation().find(text, tokens, request) if readings else ())
                         if span.fields["key"] in readings and span.start not in symbols]
        words = _spoken_words(text, tokens, sorted(pieces + abbreviations), request.memo)
        covered = frozenset(index for start, end, _ in pieces for index in range(start, end))
        shapes = [re.compile(shape) for shape in data.get("phone_shapes", ())]
        unit_shapes = [re.compile(shape) for shape in data.get("phone_unit_shapes", ())]
        kept_shapes = [re.compile(shape) for shape in data.get("phone_kept_shapes", ())]
        no_shapes = [re.compile(shape) for shape in data.get("no_phone_shapes", ())]
        short_codes = frozenset(data.get("short_codes", ()))
        codes = sorted((plan["country_code"] for plan in self.plans.values()), key=len, reverse=True)
        plans = [self.plans[r] for r in sorted(request.params.phone_regions or ()) if r in self.plans]
        marks = sorted({mark.strip() for periods in data.get("day_periods", {}).values() for mark in periods}
                       | {mark.strip() for mark in (*data.get("time_suffixes", ()), *data.get("time_symbols", ()))}
                       - {""}, key=len, reverse=True)
        clock_hour = data.get("patterns", {}).get("clock_hour")
        clock_marks = "|".join(re.escape(clock["mark"]) for clock in data.get("clock_marks", ()))
        links = "|".join(map(re.escape, data.get("list_links", ())))
        listed = re.compile(f",? (?:{links}) |, " if links else ", ")
        mark_patterns = [re.compile(f" ?{re.escape(mark)}(?![^\\W_])") for mark in marks]
        clock_mark_pattern = re.compile(f"(?:{clock_marks})[0-9]{{2}}") if clock_marks else None
        clock_hour_pattern = re.compile(f"(?:{clock_hour})(?![^\\W\\d_])") if clock_hour else None
        spoken = {span.end: span.fields["spoken"] for span in Lexicon().find(text, tokens, request)} \
            if Form.LEXICON in request.params.forms else {}
        reach = self._reach(text, words, symbols, phone_words, function_words, spoken)
        named_end = None
        for match in runs:
            start, end, written = match.start(), match.end(), match.group()
            if any(shape.fullmatch(written) for shape in no_shapes):
                named_end = None
                continue
            cut = max(written.rfind(space) for space in self.spaces)
            tail = _HOUR_GROUP.fullmatch(written, cut + 1) if cut != -1 else None
            # A last group that a clock mark of the language follows leaves the run and reads as the time, as `8`
            # in `0800 123 456 8am` and `9` in `Sep 01 2012 9:41 PM`.
            clock = bool(tail and _DIGIT_RUN.search(written, 0, cut) and (
                any(pattern.match(text[end:]) for pattern in mark_patterns)
                or (clock_mark_pattern and clock_mark_pattern.match(text[end:]))
                or (clock_hour_pattern and (hour := clock_hour_pattern.match(text[start + cut + 1:]))
                    and hour.end() > len(tail[0]))))
            if clock:
                end, written = start + cut, written[:cut]
                cut = max(written.rfind(space) for space in self.spaces)
                tail = _HOUR_GROUP.fullmatch(written, cut + 1) if cut != -1 else None
            groups = _DIGIT_RUN.findall(written)
            digits = "".join(groups)
            plus = written.lstrip("(").startswith("+")
            country_code = self._coded(written, digits, codes) if plus else ""
            if country_code:
                groups[0] = groups[0][len(country_code):]
                groups = [group for group in groups if group]
            shaped = written.startswith(("+", "0")) or any(c in self.spaces + ".()-" for c in written)
            short_code = "".join(groups) in short_codes
            loose, direct = self._named(text, words, reach, start, end, shaped, short_code, function_words)
            gap = "" if named_end is None else "".join(c for i, c in enumerate(text[named_end:start], named_end)
                                                       if i not in covered)
            named = loose or (named_end is not None and listed.fullmatch(_SPACE_RUN.sub(" ", gap)) is not None)
            named_end = end if named else None
            unreadable = (plus and not country_code) or len(digits) > 15
            before = _DIGIT_RUN.findall(written, 0, cut)
            # A last group of one or two digits, shorter than the group before and with a word after it, is often a
            # count, as `24` in `0800 123 456 24 hours`: the run does not read. A clock time that the cut leaves after
            # the run reads as words, so it counts as such a word.
            short_tail = bool(tail and before and len(tail[1]) < len(before[-1])
                              and (clock or re.match(r"\s+[^\W\d_]", text[end:])))
            # A run that no plan reads keeps its own evidence when it holds a country code.
            in_run = bool(self._coded(written, digits, codes)) if unreadable \
                else self._in_run(written, codes, [*shapes, *unit_shapes], plans)
            readable = not unreadable and (len(digits) >= 7 or short_code)
            # A part before or after a space with evidence of its own, as `0 800 123 456` in `3,5 0 800 123 456`: a
            # first pass may read the other groups as another number, and a second pass would then read the part.
            part = not (in_run or (named and readable)) and any(
                self._in_run(piece, codes, [*shapes, *unit_shapes], plans) for piece in self._parts(written))
            # A symbol that reads as words after the run gives a second pass a space and a word there.
            clean = (one_digit_set(text[start:end]) and _clean_start(text, start)
                     and (clock or end in symbols or _clean_end(text, end)) and not short_tail)
            if readable and clean and (in_run or named) and not part:
                yield Span(start, end, Form.TELEPHONE,
                           FrozenMap({"country_code": country_code, "groups": tuple(groups)}),
                           recognizer=self.name), False
            elif in_run or part or (direct and (unreadable or readable or (shaped and len(digits) >= 3 and not clean))):
                first, last = _glued_extent(text, start, end, symbols)
                yield Span(first, last, Form.TELEPHONE,
                           FrozenMap({"country_code": "", "groups": tuple(_DIGIT_RUN.findall(written))}),
                           recognizer=self.name, keep=True), True
            else:
                # Thousands that spaces group stay as written, as `1 000 000` in `1 000 000 2nd`, less a last group
                # that may be an hour or a count, as `8` in `US$5 023 8am`. Any other run of 7 to 15 digits that no
                # number reading groups stays as written too (design.md#design-10): read group by group, `31 3330 5200`
                # and `030-477 05 342` would give quantities that the text does not hold. Such a run keeps a last
                # group that may be a count, so that a second pass sees the same run, and the run is such a run with
                # or without that group, as `(01 60) 9 76`.
                if _JOINER_DIGIT.match(text[end:]):
                    continue
                stop = next((stop for stop in (end, start + cut if tail else None) if stop and _clean_start(text, start)
                             and any(shape.fullmatch(text, start, stop) for shape in kept_shapes)), None)
                if stop is None and not any(
                        len(parts := _DIGIT_RUN.findall(judged)) >= 2 and 7 <= len("".join(parts)) <= 15
                        and "." not in judged and not self._grouped(judged)
                        for judged in (written, written[:cut] if tail else None) if judged):
                    continue
                stop = stop or end
                yield Span(start, stop, Form.TELEPHONE,
                           FrozenMap({"country_code": "", "groups": tuple(_DIGIT_RUN.findall(text, start, stop))}),
                           recognizer=self.name, keep=True), False


def speak_lexicon(span: Span, context: SpanContext) -> str:
    return span.fields["spoken"]


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A cardinal through the language's cardinal speller, with the sign words and the lead words of its data.

    A lead word of "" stands for a space. Digits with a leading zero, which only a lead admits, read one by one.
    """
    fields, request = span.fields, context.request
    digits = fields["digits"]
    if len(digits) > 1 and digits[0] == "0":
        words = spell_digits(digits, request)
    else:
        words = request.language.spellers[Form.CARDINAL].cardinal(digits, Features(), request)
    words = signed(words, fields["sign"], request)
    if fields["lead"]:
        lead = request.data["leads"][fields["lead"]]
        words = f"{lead} {words}" if lead else f" {words}"
    return words


def check_sign(sign: str, request: Request) -> None:
    """A sign with no word in `sign_words`, as `+`, keeps the form as written: no source of the file gives the word."""
    if sign and sign not in request.data["sign_words"]:
        raise DeclinedReading(f"no word for the sign {sign!r}")


def signed(words: str, sign: str, request: Request) -> str:
    """The words of a number after the word of its sign in `sign_words`."""
    check_sign(sign, request)
    return f"{request.data['sign_words'][sign]} {words}" if sign else words


def speak_rbnf_cardinal(span: Span, context: SpanContext) -> str:
    """The cardinal of a language with no file (section 6.1). A number with a minus reads through the `-x` rule of
    the RBNF cardinal rule set, which writes the sign word before or after the number, with or without a space. A
    number that `RbnfCardinal` finds before a noun reads in the form that stands before a noun."""
    fields, request = span.fields, context.request
    if span.recognizer == ATTRIBUTIVE:
        return request.language.spellers[Form.CARDINAL].attributive(fields["sign"], fields["digits"], request)
    if fields["sign"] == "-":
        return request.language.spellers[Form.CARDINAL].negative_cardinal(span.fields["digits"], Features(), request)
    return speak_cardinal(span, context)


def speak_rbnf_decimal(span: Span, context: SpanContext) -> str:
    """The decimal of a language with no file (section 6.1). A number with a minus reads through the speller, which
    places the sign word as its rules write it."""
    fields = span.fields
    if fields["sign"] == "-":
        request = context.request
        return request.language.spellers[Form.DECIMAL].negative_decimal(fields["integer"], fields["fraction"],
                                                                        Features(), request)
    return speak_decimal(span, context)


def speak_spoken_date(span: Span, context: SpanContext) -> str:
    """The date words of `chronologia.spoken.spoken_date`, as "negen november tweeduizend zesentwintig"."""
    fields = span.fields
    try:
        return parsers.spoken_date(context.request.variety.tag, day=fields["day"], month=fields["month"],
                                   year=fields["year"])
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no date {fields['day']}/{fields['month']}: {error}") from error


def speak_cldr_date(span: Span, context: SpanContext) -> str:
    """A date of a language with no file, by the parts of its CLDR `long` date pattern (`long_date`): the literal
    text as CLDR writes it, the month name of CLDR with each number in it read as a cardinal, as `11월` in
    Korean, an ordinal day or year through the ordinal speller with the endings of its form, and the day, a month
    number through the cardinal speller (section 17.5). The year reads through the year form of numtag where the
    language has one, as hu "kétezerhuszonhat", else as a cardinal where no form makes it an ordinal: unicode_rbnf
    drops the zeros of the RBNF `zh` and `ja` rule set `spellout-numbering-year`, which reads 2026 "二二六"."""
    fields, request = span.fields, context.request
    spellers = request.language.spellers
    parts, months, forms = long_date(cldr_locale(request.tag, date_locales(), request.language))

    def cardinal(number: object) -> str:
        return spellers[Form.CARDINAL].cardinal(str(number), Features(), request)

    def ordinal(field: str) -> str:
        words = spellers[Form.ORDINAL].ordinal(str(fields[field]), Features(), request).split()
        form = forms.get(field, {})
        for index in range(len(words)) if form.get("declines") == "every" else (len(words) - 1,):
            for ending, replacement in form.get("endings", ()):
                if words[index].endswith(ending):
                    words[index] = words[index].removesuffix(ending) + replacement
                    break
            else:
                if form.get("endings"):
                    raise DeclinedReading(f"no date form of the ordinal {' '.join(words)!r}")
        return " ".join(words)

    readings = {
        "day": lambda: cardinal(fields["day"]),
        "ordinal_day": lambda: ordinal("day"),
        "month": lambda: cardinal(fields["month"]),
        "month_name": lambda: _DIGIT_RUN.sub(lambda number: cardinal(number.group()),
                                             months[fields["month"] - 1]),
        "year": lambda: (spellers[Form.YEAR].year(str(fields["year"]), Features(), request)
                         if Form.YEAR in spellers else cardinal(fields["year"])),
        "ordinal_year": lambda: ordinal("year"),
    }
    return "".join(literal if name == "text" else readings[name]() for name, literal in parts)


def amount_words(amount: FrozenMap, request: Request, features: Features = Features()) -> str:
    """A `DECIMAL` record through the spellers of the language, with its sign: the decimal speller when the record
    has fraction digits, else the cardinal speller with `features`."""
    spellers = request.language.spellers
    if amount["fraction"]:
        words = spellers[Form.DECIMAL].decimal(amount["integer"], amount["fraction"], features, request)
    else:
        words = spellers[Form.CARDINAL].cardinal(amount["integer"] or "0", features, request)
    return signed(words, amount["sign"], request)


def speak_decimal(span: Span, context: SpanContext) -> str:
    return amount_words(span.fields, context.request)


def speak_mixed_half(span: Span, context: SpanContext) -> str:
    """A mixed number of a half, in a language whose data gives `mixed_word` and `mixed_half`: the whole part, the
    word and the half, both in the gender of `default_gender` (design.md#design-5-6), as pt "dois e meio" and es "dos
    y medio". `mixed_half` gives the half by gender, and under "other" for any other gender or none. A language
    with no grammatical gender takes no gender (design.md#design-2-3), so nl reads "twee en een half" for any
    `default_gender`. The noun that the number counts sets the gender of the half, and in pt, es, fr and it it stands
    between the whole part and the half, as in pt "uma página e meia", so a mixed number before a word declines, as
    does any other fraction and any language with no `mixed_half`."""
    fields, request = span.fields, context.request
    language = request.language
    halves = request.data.get("mixed_half")
    if halves is None or fields["denominator"] != "2":
        raise DeclinedReading("the language gives no reading of this mixed number")
    if context.after and context.after[0][:1].isalpha():
        raise DeclinedReading(f"a counted noun stands between the parts of a mixed number, and {context.after[0]!r} "
                              "follows it")
    gender = request.params.default_gender.get(language.code) or language.default_gender
    if gender not in language.genders:
        gender = None
    whole = language.spellers[Form.CARDINAL].cardinal(fields["whole"], Features(gender=gender), request)
    half = halves.get(gender.value if gender is not None else "other", halves["other"])
    return f"{whole} {request.data['mixed_word']} {half}"


def speak_fraction(span: Span, context: SpanContext) -> str:
    """A fraction through the fraction speller of the language, and a mixed number through `speak_mixed_half`."""
    fields, request = span.fields, context.request
    if fields["whole"]:
        return speak_mixed_half(span, context)
    words = request.language.spellers[Form.FRACTION].fraction(fields["numerator"], fields["denominator"], Features(),
                                                              request)
    return signed(words, fields["sign"], request)


def speak_ordinal(span: Span, context: SpanContext) -> str:
    return context.request.language.spellers[Form.ORDINAL].ordinal(span.fields["digits"], Features(), context.request)


def speak_range(span: Span, context: SpanContext) -> str:
    """The two ends as cardinals, with the `range_word` between them."""
    request = context.request
    cardinal = request.language.spellers[Form.CARDINAL].cardinal
    low, high = (cardinal(span.fields[end], Features(), request) for end in ("low", "high"))
    return f"{low} {request.data['range_word']} {high}"


def speak_percent(span: Span, context: SpanContext) -> str:
    """The amount, then the word of the `percent` table. The two amounts of a range, as in `10-20%`, take the
    `range_word` between them."""
    request = context.request
    amounts = span.fields["amount"]
    if isinstance(amounts, tuple):
        words = f" {request.data['range_word']} ".join(amount_words(amount, request) for amount in amounts)
        return f"{words} {request.data['percent']['word']}"
    return f"{amount_words(span.fields['amount'], request)} {request.data['percent']['word']}"


def speak_expression(span: Span, context: SpanContext) -> str:
    """Each operand as a cardinal with its sign, and the word of each operator from `operators`: `-2+3=1` reads
    "minus two plus three equals one", and `3 − −3` "three minus minus three"."""
    request = context.request
    cardinal = request.language.spellers[Form.CARDINAL].cardinal

    def operand(written: str) -> str:
        return signed(cardinal(written.lstrip(_OPERAND_SIGNS), Features(), request), SIGNS.get(written[0], ""),
                      request)

    operands = span.fields["operands"]
    words = [operand(operands[0])]
    for operator, written in zip(span.fields["operators"], operands[1:]):
        words += [request.data["operators"][operator], operand(written)]
    return " ".join(words)


def speak_telephone(span: Span, context: SpanContext) -> str:
    """Each group digit by digit, after the sign word of `+` and the country code when the number has one."""
    request = context.request
    groups = [spell_digits(group, request) for group in span.fields["groups"]]
    if span.fields["country_code"]:
        groups.insert(0, f"{request.data['sign_words']['+']} {spell_digits(span.fields['country_code'], request)}")
    return " ".join(groups)


def speak_abbreviation(span: Span, context: SpanContext) -> str:
    """The reading of the key in the first of `titles`, `abbreviations` and `number_abbreviations` that holds it."""
    data = context.request.data
    key = span.fields["key"]
    for table in ("titles", "abbreviations", "number_abbreviations"):
        if data[table].get(key) is not None:
            return data[table][key]
    raise LookupError(f"no abbreviation {key!r} for {context.request.tag}")


def speak_idiom(span: Span, context: SpanContext) -> str:
    return context.request.data["idioms"][span.fields["key"]]


@dataclass(frozen=True)
class OrdinalStop:
    """A digit run and a full stop that a letter follows, as in `1.º` and `1.er`. With `bare_stop`, also a full
    stop that a space and more text follow, as in `am 3. Mai`: the CLDR root rule `digits-ordinal`, `=#,##0=.`,
    writes an ordinal as the number and a full stop, and a locale with no rule of its own keeps it. There, the
    stop does not tell an ordinal from the end of a sentence."""
    bare_stop: bool = False
    name: str = "ordinal_stop"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in numbers_in(text, request):
            stop = number.end
            if number.fraction is not None or not text.startswith(".", stop) \
                    or not _cluster_edge(text, number.start, stop):
                continue
            end = stop + 1
            while end < len(text) and (text[end].isalpha() or is_mark(text[end])):
                end += 1
            if end > stop + 1 or (self.bare_stop and text[end:end + 1].isspace() and next_visible(text, end)):
                yield Span(number.start, end, Form.ORDINAL,
                           FrozenMap({"digits": number.integer, "marker": text[stop:end],
                                      "script": number.script}), recognizer=self.name)


@lru_cache(maxsize=32)
def _longest_first(tables: tuple) -> tuple[str, ...]:
    return tuple(sorted({mark for table in tables for mark in table}, key=len, reverse=True))


@dataclass(frozen=True)
class OrdinalMark:
    """A whole number with no sign and no fraction that a mark of the `ordinal_marks` table follows with no space, as
    `1º`, `3rd` and `21ste`. The longest mark that fits is the one, and no word character may touch the span. The
    `accept` function tells whether the mark fits the number, with the text, the number, the mark and the request.
    The `claim` function gives the end of the span and whether it stays as written; without it the span ends with
    the mark and reads. A language with `tables` reads the marks of each table."""
    accept: Callable[[str, Number, str, Request], bool] | None = None
    claim: Callable[[str, Number, str, Request], tuple[int, bool]] | None = None
    tables: tuple[str, ...] = ("ordinal_marks",)
    name: str = "ordinal"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        marks = _longest_first(tuple(request.data[table] for table in self.tables))
        for number in numbers_in(text, request):
            if number.sign or number.fraction is not None:
                continue
            mark = next((m for m in marks if text.startswith(m, number.end)), None)
            if mark is None or (number.start and is_word_char(text[number.start - 1])) \
                    or (self.accept and not self.accept(text, number, mark, request)):
                continue
            end, keep = self.claim(text, number, mark, request) if self.claim else (number.end + len(mark), False)
            if end < len(text) and is_word_char(text[end]):
                while end < len(text) and is_word_char(text[end]):
                    end += 1
                keep = True
            yield Span(number.start, end, Form.ORDINAL,
                       FrozenMap({"digits": number.integer, "marker": mark, "script": number.script}),
                       recognizer=self.name, keep=keep)


@dataclass(frozen=True)
class Written:
    """The spans of a shape recognizer, kept as written. A language with no file reads no money, percent,
    measure, numeric date or ordinal, so these spans claim the digits of each such form before the cardinal
    recognizer reads them (section 6.1). The form is `CARDINAL`, the reading that the spans guard."""
    shape: Recognizer
    form: Form = Form.CARDINAL

    @property
    def name(self) -> str:
        return self.shape.name

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return (replace(span, keep=True) for span in self.shape.find(text, tokens, request))


KEPT_FIELDS = freeze(dict.fromkeys(FIELDS[Form.CARDINAL], ""))


class KeptCardinal(Written):
    """`Written` with cardinal spans: the language file contract (design.md#design-5-2) asks that each span has the
    form of its recognizer."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in self.shape.find(text, tokens, request):
            yield replace(span, form=Form.CARDINAL, fields=KEPT_FIELDS, recognizer=self.name, keep=True)


_KEPT_MONEY_KEYS = ("number_marks", "number_gaps", "proclitics", "case_suffixes")


@lru_cache(maxsize=128)
def _kept_money_language(language: LanguageSpec, data: FrozenMap) -> LanguageSpec:
    """The language with only the marks of `data` and the currencies of every language. One object for each language
    and data, so that a cache keyed on the language keeps one entry for it, not one for each call."""
    table = FrozenMap({**{key: data[key] for key in _KEPT_MONEY_KEYS if key in data},
                       "currencies": written_shapes()["currencies"]})
    return replace(language, data=table)


@dataclass(frozen=True)
class KeptMoney:
    """An amount next to a currency sign that the money recognizers of the language do not read stays as
    written, with its number, as `¥5` does in a language whose currency table has no yen. The language has no name
    for the currency, so the amount is a decline of section 10, and a reading of the number alone would glue the sign
    to a word (`¥fünf`). The signs are those of `written_shapes`, less a sign whose reading the language decides
    (`_read_by_the_language`), as `₿1` reads "bitcoin one" in English. A signed number right after such a sign stays
    with it, as `¥-5` does. A language file puts this recognizer after its money recognizers, so that a sign they
    read claims first."""
    name: str = "kept_money"
    form: Form = Form.MONEY

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        kept = Request(request.tag, Variety(request.variety.tag), _kept_money_language(request.language, request.data),
                       request.params)
        for span in SHARED["money"].find(text, tokens, kept):
            if not _read_by_the_language(span.fields["written_symbol"], request):
                yield replace(span, keep=True)
        signs = written_shapes()["symbols"]
        for number in numbers_in(text, kept):
            sign = text[number.start - 1:number.start]
            if number.sign and signs.get(sign) == "money" and not _read_by_the_language(sign, request):
                yield Span(number.start - 1, number.end, Form.MONEY,
                           FrozenMap({"amount": number.amount(), "currency": "Sc", "written_symbol": sign,
                                      "scale": ""}), recognizer=self.name, keep=True)


def _read_by_the_language(sign: str, request: Request) -> bool:
    """Whether the language decides the reading of a currency sign itself. Its currency table lists the sign, so its
    money recognizers read the amount or keep the sign as section 4.7 says (`5 ¤` reads "five ¤"). Or the `SYMBOL`
    form of the language reads the sign by its CLDR name or its `symbol_names` entry, and no other table of the
    language holds the sign (`symbol_name`)."""
    if sign in currency_signs(request):
        return True
    if Form.SYMBOL not in request.params.forms or SYMBOL not in request.language.recognizers:
        return False
    data = request.data
    names = {**cldr_part(request.variety.tag, "symbols").get("symbols", FrozenMap()), **data.get("symbol_names", {})}
    name = names.get(sign)
    return name is not None and words_only(name) and sign not in data["symbols"]


UNIT_SYMBOLS = ("km", "cm", "mm", "µm", "nm", "kg", "mg", "µg", "ml", "mL", "cl", "cL", "dl", "dL", "km/h", "m/s",
                "m²", "m³", "km²", "cm²", "cm³", "mm²", "kWh", "Wh", "kW", "MW", "GW", "mAh", "Hz", "kHz", "MHz",
                "GHz", "kJ", "kPa", "hPa", "°C", "°")
"""Unit symbols that every language writes the same way. A one-letter symbol is a word in some language, as `s`
and `v` are in Slovene, so none is here."""


@lru_cache(maxsize=1)
def written_shapes() -> FrozenMap:
    """The tables of the shape recognizers for a language with no file: every currency symbol of the Unicode
    Basic Multilingual Plane, the percent and per mille signs, and the unit symbols."""
    currencies = tuple(char for char in map(chr, range(0x10000)) if unicodedata.category(char) == "Sc")
    percent = ("%", "٪", "‰")
    return FrozenMap({
        "currencies": FrozenMap({"Sc": FrozenMap({"symbols": currencies})}),
        "percent": FrozenMap({"signs": percent, "position": "either"}),
        "units": FrozenMap((unit, FrozenMap()) for unit in UNIT_SYMBOLS),
        "symbols": FrozenMap({**{c: "money" for c in currencies}, **{s: "percent" for s in percent}, "°": "measure"}),
    })


_OPERAND_SIGNS = "-−+"
"""The signs that an operand of an expression may carry."""


@lru_cache(maxsize=8)
def _expression_patterns(operators: str) -> tuple[re.Pattern, re.Pattern, re.Pattern]:
    """The patterns of an open operator, of the first operand and of an operator with its operand."""
    operators = re.escape(operators)
    return (re.compile(f" ?[{operators}]"), re.compile(f"[{_OPERAND_SIGNS}]?[0-9]+"),
            re.compile(f"([{operators}])([{_OPERAND_SIGNS}]*[0-9]+)"))


@dataclass(frozen=True)
class Expression:
    """`5+3`, `2 × 2 = 4`, `-2+3=1`: operators between integers, with no letter on either side. Each integer may
    carry one sign, `-`, `−` or `+`, right before its digits. `−` and `+` are both signs and operators: `−3−3` is
    "minus three minus three", and `3 − −3` is "three minus minus three".

    An operator right after the last integer stays with the expression, so `1+1 × 10%` keeps `1+1 ×` as
    written: the percentage claims `10`, and a second pass finds `1+1 × ten` with the same open operator.

    Two signs before one integer, as in `--3+3` and `3+--3`, keep the expression as written. So does a symbol of
    the `symbols` table next to the expression, as in `$−3+3`, because no form reads a number next to one."""
    name: str = "expression"
    form: Form = Form.EXPRESSION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        open_operator, first_operand, pair = _expression_patterns("".join(request.data["operators"]))
        symbols = request.data["symbols"]
        for written, start, end in grouped_matches(request.data["patterns"]["expression"], text, request):
            if (not (is_bounded(text, start, end) and one_digit_set(text[start:end]))
                    or open_operator.match(text, end)):
                continue
            written = written.replace(" ", "")
            first = first_operand.match(written).group()
            pairs = pair.findall(written[len(first):])
            if not pairs:
                continue
            signs, others = zip(*pairs)
            unclear = (any(len(operand) - len(operand.lstrip(_OPERAND_SIGNS)) > 1 for operand in others)
                       or (start > 0 and (text[start - 1] in symbols
                                          or (text[start - 1] in _OPERAND_SIGNS and not first[0].isdigit())))
                       or (end < len(text) and text[end] in symbols))
            yield Span(start, end, Form.EXPRESSION, FrozenMap({"operands": (first, *others), "operators": signs}),
                       recognizer=self.name, keep=unclear)


@dataclass(frozen=True)
class Abbreviation:
    """A title before a capitalised name, a number abbreviation before a number, and the abbreviations of the
    table, as in `Dr. Smith`, `No. 5` and `etc.` A key of `sentence_final` that ends the sentence, before a capital
    letter or at the end of the text, keeps its full stop as the trail of the span. A title before a capital
    letter comes before a name, so it keeps no full stop. A key that ends in a full stop stays as written before a
    second full stop and a label of `electronic_tlds`, as in `etc..com`, because "et cetera.com" reads as an address
    on a second pass.

    A language file that reads other tables replaces `tables`, and one that refuses a key in some places replaces
    `refuses`."""
    name: str = "abbreviation"
    form: Form = Form.ABBREVIATION

    def tables(self, data) -> tuple[tuple[str, Iterable[str], Callable[[str], bool]], ...]:
        """Each table: its name, its keys, and the test that the character after a key passes. A key with no
        reading, as in a variety that removes a key of the language, is no key."""
        def keys(table) -> list[str]:
            return [key for key, value in table.items() if value is not None]

        return (("titles", keys(data["titles"]), str.isupper),
                ("number_abbreviations", keys(data["number_abbreviations"]), str.isdigit),
                ("abbreviations", keys(data["abbreviations"]), lambda _: True))

    def refuses(self, text: str, position: int, table: str, data) -> bool:
        """Whether the key of `table` at `position` stays as written."""
        return False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        final = frozenset(data["sentence_final"])
        tlds = data.get("electronic_tlds", ())
        schemes = data.get("electronic_schemes", FrozenMap())
        for table, keys, follows in self.tables(data):
            for key in sorted(keys, key=len, reverse=True):
                position = text.find(key)
                while position != -1:
                    end = position + len(key)
                    after = len(text) - len(text[end:].lstrip())
                    following = next_visible(text, past_dropped_scheme(text, after, schemes))
                    if is_bounded(text, position, end) and follows(following) \
                            and not self.refuses(text, position, table, data) \
                            and not (text.startswith("..", end - 1) and tld_after(text, end, len(text), tlds)):
                        sentence_end = table != "titles" and key in final \
                            and (following == "" or following.isupper())
                        yield Span(position, end, Form.ABBREVIATION, FrozenMap({"key": key}),
                                   trail="." if sentence_end else "", recognizer=self.name)
                    position = text.find(key, end)


@dataclass(frozen=True)
class SpaceGroups:
    """`36 524`, `30 000`: digits in groups of three with a space between them. The span stays as written in every
    language that lists this recognizer, whatever its group mark, so that no other recognizer reads each group as
    a number of its own. A language that reads space groups through its `number_marks` gives a narrower `pattern`:
    the runs that stay ambiguous there."""
    name: str = "space_groups"
    form: Form = Form.CARDINAL
    pattern: re.Pattern = SPACE_GROUPS

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in self.pattern.finditer(fold_digits(text)):
            start, end = match.span()
            script = digit_script(text[start:end])
            if script is None or (start and is_word_char(text[start - 1])) or not _cluster_edge(text, start, end):
                continue
            digits = _NON_DIGITS.sub("", match.group())
            yield Span(start, end, Form.CARDINAL,
                       FrozenMap({"digits": digits, "sign": "", "lead": "",
                                  "script": script}), recognizer=self.name, keep=True)


@dataclass(frozen=True)
class Year:
    """A year from 1000 to 2099 (section 4.2): after a year word, as in `In 1984`; two years that a range mark
    joins, the lower one first, as in `1939-1945`, or a year and a higher two-digit end after a year word, as in
    `during 1939-45`; and a number that a link joins to a year, as in `In 1066 and 1215`. A comma alone links
    only inside a list that a link word ends, as in `In 1066, 1215 and 1415`.

    A count read as a year is wrong, so the follower of a linked list decides for all its years, and a range is
    one link of a list. A lowercase word that is not in `function_words` blocks them, as in `in 1234 steps`, and
    so do a symbol of the unit table in any case, another unit symbol in its own case, an operator and a dimension
    mark, as in `in 2048 MB`, `in 2020 mA` and `in 1920 × 1080`. The symbols that match in any case are
    `unit_symbols`, or the keys of `units` when a file has no `unit_symbols`. An acronym that only matches a unit
    symbol in another case, such as `EV` or `MA`, is a capitalised name, so `In 2023 EV sales rose.` keeps its year."""
    name: str = "year"
    form: Form = Form.YEAR

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._years(text, tokens, request), text, request)

    def _years(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        year_words = frozenset(data["year_words"])
        function_words = frozenset(data["function_words"])
        marks = frozenset(data["range_marks"])
        units = unit_table(request)
        listed = frozenset(symbol.lower() for symbol in data["unit_symbols" if "unit_symbols" in data else "units"])
        signs = frozenset(data["operators"]) | frozenset(data["dimension_marks"]) | {"*", "/"}
        word_link = re.compile(",? (?:" + "|".join(map(re.escape, data["year_links"])) + ") ")
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        numbers = [n for n in numbers_in(text, request) if not n.sign and n.fraction is None
                   and n.end - n.start in (2, 4) and is_bounded(text, n.start, n.end)]

        def year(number: Number) -> bool:
            return number.end - number.start == 4 and 1000 <= int(number.integer) <= 2099

        def after_year_word(number: Number) -> bool:
            before = clause_window(text, words, number.start, number.end, -1, limit=1, breaks=breaks)
            return bool(before) and before[0].lower() in year_words

        def free(end: int) -> bool:
            start = end
            while start < len(text) and text[start].isspace():
                start += 1
            if start in (end, len(text)):
                return True
            stop = start
            while stop < len(text) and not text[stop].isspace():
                stop += 1
            follower = text[start:stop].rstrip(".,;:!?)")
            if (text[start] in signs and not text[start].isalpha()) or follower in units or follower.lower() in listed:
                return False
            stop = start
            while stop < len(text) and text[stop].isalpha():
                stop += 1
            word = text[start:stop]
            return not word.islower() or word in function_words

        claimed = {}
        partners = {}
        for first, second in zip(numbers, numbers[1:]):
            if not (year(first) and text[first.end:second.start] in marks):
                continue
            if year(second) and int(first.integer) < int(second.integer):
                claimed |= {first: first.integer, second: second.integer}
                partners |= {first: second, second: first}
            elif (second.end - second.start == 2 and int(first.integer) % 100 < int(second.integer)
                  and after_year_word(first)):
                claimed |= {first: first.integer, second: first.integer[:2] + second.integer}
                partners |= {first: second, second: first}
        chains: list[list[Number]] = []
        for number in numbers:
            if not (year(number) or number in claimed):
                continue
            gap = text[chains[-1][-1].end:number.start] if chains else ""
            if chains and (gap == ", " or word_link.fullmatch(gap) or partners.get(number) is chains[-1][-1]):
                chains[-1].append(number)
            elif number in claimed or after_year_word(number):
                chains.append([number])
        for chain in chains:
            while len(chain) > 1 and text[chain[-2].end:chain[-1].start] == ", ":
                chain.pop()
            if free(chain[-1].end):
                claimed |= {number: number.integer for number in chain if number not in claimed}
            else:
                for number in chain:
                    claimed.pop(number, None)
        for number, digits in claimed.items():
            yield Span(number.start, number.end, Form.YEAR, FrozenMap({"digits": digits}),
                       recognizer=self.name)


@dataclass(frozen=True)
class SeriesRoman:
    """A Roman numeral I, V or X runs, up to 39, that numbers a century or a sovereign: after a noun of
    `roman_nouns_after`, before a noun of `roman_nouns_before`, or after a masculine name of `roman_names`, one space
    apart. A numeral that a word of `list_links` or a comma joins to a numeral after such a noun belongs to the same
    noun, except a lone numeral of `roman_article_numerals`, which is as often an article: `classi I, II e III`. A noun of the
    list may end in a full stop, as an abbreviation does. Any other numeral stays as written.
    The numeral reads as an ordinal up to `roman_ordinal_limit` and as a cardinal above it, in the feminine after a
    noun of `roman_feminine_nouns` (the role "ordinal feminine"). A lone numeral that a full stop and a capital letter
    follow is the initial of a name, and a lone numeral of `roman_article_numerals` before a word is an article, so each stays."""
    name: str = "roman"
    form: Form = Form.ROMAN

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        after, before = frozenset(data["roman_nouns_after"]), frozenset(data["roman_nouns_before"])
        names, feminine = frozenset(data["roman_names"]), frozenset(data["roman_feminine_nouns"])
        articles = frozenset(data["roman_article_numerals"])
        links = "|".join(map(re.escape, data["list_links"]))
        joint = re.compile(rf" (?:{links}) |, ")
        member_noun, member_end = None, -1
        for run in re.finditer("[IVX]+", text):
            start, end = run.span()
            value = roman.value(run.group())
            if value is None or value > 39 or not is_bounded(text, start, end):
                continue
            word = re.search(r"(\w+\.?) $", text[:start])
            following = re.match(r" (\w+)", text[end:])
            initial = re.match(r"\. [A-Z]", text[end:])
            noun = word.group(1).lower() if word and word.group(1).lower() in after else None
            if noun is None and member_noun and run.group() not in articles and joint.fullmatch(text[member_end:start]):
                noun = member_noun
            article = run.group() in articles and re.match(rf" (?!(?:{links}) [IVX])\w", text[end:])
            if noun and len(run.group()) == 1 and (initial or article):
                continue
            if noun or (word and word.group(1) in names and not initial) \
                    or (following and following.group(1).lower() in before):
                member_noun, member_end = noun, end
                role = "cardinal" if value > data["roman_ordinal_limit"] \
                    else "ordinal feminine" if noun in feminine else "ordinal"
                yield Span(start, end, Form.ROMAN, FrozenMap({"value": value, "role": role}),
                           recognizer=self.name)


def speak_roman(span: Span, context: SpanContext) -> str:
    """The ordinal of the value, masculine unless the numeral follows a feminine noun, or the cardinal."""
    request, fields = context.request, span.fields
    digits = str(fields["value"])
    if fields["role"].startswith("ordinal"):
        gender = GrammaticalGender.FEMININE if fields["role"].endswith("feminine") else GrammaticalGender.MASCULINE
        return request.language.spellers[Form.ORDINAL].ordinal(digits, Features(gender=gender), request)
    return request.language.spellers[Form.CARDINAL].cardinal(digits, Features(), request)


LEXICON = Lexicon()
CARDINAL = Cardinal()
RBNF_CARDINAL = RbnfCardinal()
RBNF_DECIMAL = RbnfDecimal()
SHARED = {r.name: r for r in (LEXICON, CARDINAL, Decimal(), Fraction(), Idiom(), Range(), DateNumeric(), TimeClock(),
                              PercentRange(), Percent(), MoneyRange(), Money(), KeptMoney(), Measure(), WordMeasure(), UnitFirstMeasure(), Telephone(), Expression(), Abbreviation(),
                              SpaceGroups(), SeriesRoman(), Year(), COLOR, ELECTRONIC, LETTERS, SYMBOL, EMOJI)}
"""The shared recognizers by name."""
