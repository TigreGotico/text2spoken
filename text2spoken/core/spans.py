"""Spans, features, the field schemas, and the classify and render loops
(design.md#design-4-4, #design-5-1, #design-5-5)."""
from __future__ import annotations

import heapq
import logging
import re
import unicodedata
import warnings
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import KW_ONLY, dataclass, replace
from typing import TYPE_CHECKING, Literal, Protocol

from text2spoken.core.emoji import emoji_view, sequences_in
from text2spoken.core.numbers import (GROUP_SPACES, SPACE_GROUPS, THIN_SPACES, WHOLE_GROUPS, group_view,
                                      number_marks)
from text2spoken.core.tokens import (EMOJI_MARKS, Token, context_word, fold_digits, is_mark, is_punctuation,
                                     is_word_char, next_visible)
from text2spoken.errors import (ArgumentTypeError, DeclinedReading, HintWarning, Text2SpokenError,
                                UnsupportedParameterError, require_type, unread_form)
from text2spoken.params import Animacy, FrozenMap, Form, GrammaticalGender

if TYPE_CHECKING:
    from text2spoken.core.language import LanguageSpec, Request

LOG = logging.getLogger("text2spoken")

FIELDS: Mapping[Form, frozenset[str]] = {
    Form.LEXICON: frozenset({"spoken"}),
    Form.CARDINAL: frozenset({"digits", "sign", "lead", "prefix", "suffix", "script"}),
    Form.ORDINAL: frozenset({"digits", "marker", "prefix", "suffix", "script"}),
    Form.DECIMAL: frozenset({"integer", "fraction", "sign", "prefix", "suffix", "script"}),
    Form.FRACTION: frozenset({"whole", "numerator", "denominator", "sign", "prefix", "suffix"}),
    Form.RANGE: frozenset({"low", "high", "prefix", "suffix"}),
    Form.EXPRESSION: frozenset({"operands", "operators"}),
    Form.DATE: frozenset({"year", "month", "day", "written_order", "month_written", "era", "prefix", "suffix"}),
    Form.TIME: frozenset({"hour", "minute", "second", "period", "prefix", "suffix"}),
    Form.YEAR: frozenset({"digits", "suffix"}),
    Form.MONEY: frozenset({"amount", "currency", "written_symbol", "scale", "prefix", "suffix"}),
    Form.MEASURE: frozenset({"amount", "relation", "unit", "prefix", "suffix"}),
    Form.PERCENT: frozenset({"amount", "sign_position", "prefix", "suffix"}),
    Form.TELEPHONE: frozenset({"country_code", "groups", "prefix", "suffix"}),
    Form.IDENTIFIER: frozenset({"head", "digits"}),
    Form.LETTERS: frozenset({"letters", "reading", "clause"}),
    Form.ABBREVIATION: frozenset({"key"}),
    Form.IDIOM: frozenset({"key", "prefix", "suffix"}),
    Form.ROMAN: frozenset({"value", "role", "suffix"}),
    Form.COLOR: frozenset({"rgb", "alpha", "hex"}),
    Form.ELECTRONIC: frozenset({"kind", "scheme", "address"}),
    Form.SYMBOL: frozenset({"symbol"}),
    Form.EMOJI: frozenset({"sequence", "name"}),
}
"""The fields of each form (section 4.4). A span has exactly these."""

_DEFAULTS = {form: tuple((name, value) for name, value in (("prefix", ""), ("suffix", ""), ("written_order", "DMY"))
                         if name in names) for form, names in FIELDS.items()}
"""The fields that a recognizer may leave out, with their values: no text before or after the number, and the
day first in a date."""
_SIZES = {form: len(FIELDS[form]) for form, defaults in _DEFAULTS.items() if defaults}
"""The field count of each form that has a default: a span with fewer fields left one out."""


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    form: Form
    fields: FrozenMap
    _: KW_ONLY
    lead: str = ""
    trail: str = ""
    recognizer: str = ""
    keep: bool = False
    """A span that keeps its text as written: it claims its characters, so that no other span reads them."""

    def __post_init__(self):
        if len(self.fields) < _SIZES.get(self.form, 0):
            missing = [(name, value) for name, value in _DEFAULTS[self.form] if name not in self.fields]
            object.__setattr__(self, "fields", FrozenMap([*self.fields.items(), *missing]))


@dataclass(frozen=True)
class UnreadRun:
    """A run of the text that `render` leaves as written, with its offsets in the text of the analysis."""
    start: int
    end: int
    text: str


@dataclass(frozen=True, kw_only=True)
class Features:
    gender: GrammaticalGender | None = None
    animacy: Animacy | None = None
    noun_class: str | None = None
    number: Literal["singular", "plural", "dual"] | None = None
    case: str | None = None
    numeral_system: str | None = None
    definite: bool | None = None


@dataclass(frozen=True, kw_only=True)
class Analysis:
    text: str
    blocks: tuple[tuple[int, int], ...]
    """The protected blocks as (start, end) offsets, sorted, with no overlap. `render` relies on this order, so an
    Analysis built by hand keeps it."""
    tokens: tuple[Token, ...]
    spans: tuple[Span, ...]
    request: Request


@dataclass(frozen=True)
class SpanContext:
    request: Request
    before: tuple[str, ...]
    after: tuple[str, ...]
    hint: Features | None


class Recognizer(Protocol):
    name: str
    form: Form

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterable[Span]: ...


Verbalizer = Callable[[Span, SpanContext], str]


def check_features(features: Features, language: LanguageSpec, lang: str) -> None:
    """Raise UnsupportedParameterError for a value that the language does not define.

    A dimension that the language does not have at all, such as gender in English, has no effect.
    """
    for value, defined in ((features.gender, language.genders), (features.animacy, language.animacies),
                           (features.noun_class, language.noun_classes),
                           (features.numeral_system, language.numeral_systems)):
        if value is not None and defined and value not in defined:
            raise UnsupportedParameterError(
                f"{lang!r} does not define {str(value)!r}; it defines {sorted(str(v) for v in defined)}")


def _inside(span: Span, blocks: Sequence[tuple[int, int]]) -> bool:
    """Whether the span overlaps a block. The blocks are in text order and do not overlap, so only the first block
    that ends after the span start can overlap it."""
    index = bisect_right(blocks, span.start, key=lambda block: block[1])
    return index < len(blocks) and blocks[index][0] < span.end


def _boundary_allowed(text: str, position: int) -> bool:
    """A digit next to a non-digit, or a punctuation character on either side, such as the apostrophe of
    `l'ACME` or the dash of `9am-5pm`."""
    before, after = text[position - 1], text[position]
    return before.isdecimal() != after.isdecimal() or is_punctuation(before) or is_punctuation(after)


def splits_token(span: Span, tokens: Sequence[Token], text: str) -> bool:
    """Whether a span edge falls inside a token at a point the rule of section 2.1 refuses."""
    for edge in (span.start, span.end):
        index = bisect_right(tokens, edge, key=lambda token: token.start) - 1
        if index < 0:
            continue
        token = tokens[index]
        lead_start = edge == span.start and bool(span.fields.get("lead"))
        if token.start < edge < token.end and not (lead_start or _boundary_allowed(text, edge)):
            return True
    return False


def _joiner(char: str) -> bool:
    return not (char.isspace() or char.isdecimal())


def _sides(span: Span, before: Mapping[int, int], after: Mapping[int, int]) -> tuple[tuple[int, int], ...]:
    """The joiner and the character beyond it, on the left and on the right of the span. `before` maps the end of each
    emoji sequence to its start, and `after` maps its start to its end. The sequence is one joiner, as one `SYMBOL`
    character is, so the character beyond it is outside the sequence."""
    left = before.get(span.start, span.start - 1)
    return (left, left - 1), (span.end, after.get(span.end, span.end + 1))


_DIGITS = re.compile("[0-9]+")
_MARKED_GROUPS = ("(?:[^0-9\t-\r\x1c-\x20\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000][0-9]+"
                  f"(?:[{GROUP_SPACES}][0-9]{{3}})*)*")
_GROUP_RUNS = re.compile(f"(?:{SPACE_GROUPS.pattern}){_MARKED_GROUPS}")
_WHOLE_GROUP_RUNS = re.compile(f"(?:{WHOLE_GROUPS.pattern}){_MARKED_GROUPS}")
"""A run of `SPACE_GROUPS`, or of `WHOLE_GROUPS` where the decimal mark is no comma, with each mark and digit group
after it: the fraction of `1 250.5`, the high end of the ranges `081-95` and `1 000 000-2 000 000`, or the rest of
a number such as `34 481.312`. A mark is one character that is no digit and no space (`str.isspace`)."""


def _group_spaces(text: str, decimal_comma: bool) -> bytearray:
    """The spaces between the groups of a number written in groups of three digits, as in `12 000` and, where the
    decimal mark is the comma, `0,264 7`. A run of `_GROUP_RUNS` with a digit next to it, or one character away, is
    no such number. After the run, the digit continues it, as in `123 456 78` and `+34 481.312 50`, so a second pass
    reads the run with the digit. Before the run, the first group belongs to the number before, as in
    `0800 123 456`, `HTTP/1.1 404` and `470-2 487`, or to the word that holds it, as `351` in `5@+351 000.7`: a digit
    anywhere in the characters before the run up to a space refuses it too. Nor is a run after any character other
    than a space, a currency sign or an opening bracket, as the letter of the code `K1 500` and the `@` of
    `x@12 000 000`, which hold the first group: an address reads it, and a second pass would read the other groups.

    A run that starts inside a digit run has a digit next to it, so only the start of each digit run is tried, past
    the end of the last run. Each run holds a space, so the scan back to a space stops at or after the last space of
    the run before. The scan then takes linear time, also for `[0-9]+,` before a long digit run."""
    folded = fold_digits(text)
    marked = bytearray(len(text))
    runs = _GROUP_RUNS if decimal_comma else _WHOLE_GROUP_RUNS
    end = 0
    for digits in _DIGITS.finditer(folded):
        if digits.start() < end or (match := runs.match(folded, digits.start())) is None:
            continue
        start, end = match.span()
        word = start
        while word and not folded[word - 1].isspace():
            word -= 1
        near = folded[min(word, max(start - 2, 0)):start] + folded[end:end + 2]
        glued = start and not (folded[start - 1].isspace() or unicodedata.category(folded[start - 1]) in ("Sc", "Ps"))
        if glued or any("0" <= char <= "9" for char in near):
            continue
        for position in range(start, end):
            if folded[position] in GROUP_SPACES:
                marked[position] = 1
    return marked


def _joined(text: str, span: Span, read: bytearray, holder: list[Span | None],
            sides: Sequence[tuple[int, int]], grouped: bytearray) -> bool:
    """Whether one character that is not a digit or a space, or a space between two groups of digits, joins the
    span, on either side, to a digit that no span reads, or to a character of a waiting span of another form. A
    joiner that a waiting span of the same form holds is no joiner: the two spans are one range, as in `$5-$10`."""
    def side(joiner: int, beyond: int) -> bool:
        if not (0 <= beyond < len(text) and (_joiner(text[joiner]) or grouped[joiner])
                and not read[joiner] and not read[beyond]):
            return False
        partner = holder[joiner]
        if partner is not None and partner.form is span.form:
            return False
        waiting = holder[beyond]
        return text[beyond].isdecimal() or (waiting is not None and waiting.form is not span.form)
    return any(side(joiner, beyond) for joiner, beyond in sides)


def _in_clause(span: Span, other: bytearray) -> bool:
    """Whether every other part of the clause of a `LETTERS` span stays as written in capitals: it is a run of the
    kind `stays`, and no span of another form reads it."""
    return all(kind == "stays" and not any(other[start:end])
               for start, end, kind in span.fields["clause"] if (start, end) != (span.start, span.end))


SAY_AS_SPANS = "say_as_spans"
"""The `Request.memo` key of the offsets of the spans that the recognizers of the say-as claim."""
SAY_AS_VALUE = "say_as_value"
"""The `Request.memo` key of the value of the say-as, in the request that reads the rest of the text."""


def classify(text: str, tokens: Sequence[Token], blocks: Sequence[tuple[int, int]], request: Request) -> tuple[Span, ...]:
    """The spans that the recognizers claim, in claim order (`_claim`)."""
    return _claim(text, tokens, blocks, request)[0]


def _claim(text: str, tokens: Sequence[Token], blocks: Sequence[tuple[int, int]], request: Request,
           groups: bool = True) -> tuple[tuple[Span, ...], tuple[Span, ...], tuple[Span, ...]]:
    """The claimed spans, every span that holds characters (claimed, kept as written, or waiting), and the spans
    that hold characters as written, by the rules of sections 2.1 and 4.2. With `groups` false, no space joins
    groups of digits: say-as `telephone`, `digits` and `characters` ask for every digit (design.md#design-17-4 step 3).

    A span that one character joins to a digit run waits while no span reads that run, and no other span claims a
    character of a waiting span. A claimed span wakes the waiting spans next to it, which are checked again in claim
    order, as on a second pass over the output. A `keep` span claims its characters and stays out of the result.
    An `ELECTRONIC` span claims a token whole (section 4.5), so it does not wait on a joined digit. A `LEXICON` span
    claims before every recognizer (section 4.2). A `LEXICON` or `LETTERS` span does not wait on a side where
    it ends in a letter, or in a letter and its combining marks: with a key `cats`, `2,cats` reads "two,kats",
    `COVID-19` reads its number, and with a key `GPT-4`, `GPT-4/5` stays as written. A waiting `SYMBOL` or `EMOJI`
    span holds no character, so no span waits on it. A number abbreviation before its number, as `n.º` in `5-n.º 5`,
    does not wait: it is a key only before a digit.

    A space between groups of three digits joins them as a mark does, because the groups are one number (BIPM, SI
    Brochure, 9th edition, section 5.4.4: the digits "may be divided into groups of three by a space"). A
    span that reads one group of `12 000` waits, as `€ 12` does in `€ 12 000`, and the
    run stays as written unless a span reads it whole.

    A word of a clause in capitals (`LETTERS`, section 4.6) stays as written while every other part of the clause
    stays as written in capitals. When another form claims a part, a part holds digits, or a part reads letter by
    letter, as `ROMAN` claims `VI` in `CAPÍTULO VI DE`, the word reads in lower case, so a second pass keeps it a
    word.

    With a say-as (section 17), the recognizers of the language for the forms of the say-as claim first, then the
    recognizer that takes the markup as evidence, then every recognizer of `params.forms` with the params of the
    call with no say-as. A say-as span is no candidate when its format refuses it (`ResolvedSayAs.fits`), when it
    cuts a span of the plain analysis (a URL, an e-mail address or a phone number reads whole), or when it covers
    the word next to a span that the plain reading keeps as written, because that word is the evidence that keeps
    it. With `telephone`, a say-as span that holds the kept span whole reads it, as `(212) 555-0199`, where the
    plain reading keeps `555-0199`. A say-as span that waits holds its characters only against the other say-as
    spans, so with `digits`, `Flight 12 at 10:30` still reads the time.

    An emoji sequence is one character to every other form, with `EMOJI` on or off, so a text reads as it reads with
    `😀` in place of the sequence (design.md#design-4-7). The recognizers read the view of `emoji_view`, in which the
    digit of `1️⃣` is no digit. `EMOJI` and `ELECTRONIC` read the name of a sequence from the text as written
    (`written_text`). A sequence joins as one character when it holds U+FE0E, U+FE0F or U+20E3, and with `EMOJI` on,
    any sequence does.
    """
    text = group_view(text)
    emoji = Form.EMOJI in request.params.forms
    sequences = [(start, end) for start, end in sequences_in(text, request.memo)
                 if emoji or any(char in EMOJI_MARKS for char in text[start:end])]
    view = emoji_view(text, request.memo)
    request.memo[("written", view)] = text
    say_as = request.say_as
    recognizers = [recognizer for recognizer in request.language.recognizers if recognizer.form in request.params.forms]

    def found(group: Sequence[Recognizer], asked: Request) -> list[Span]:
        return [span for recognizer in group for span in recognizer.find(view, tokens, asked)
                if not (_inside(span, blocks)
                        or (span.form is not Form.ELECTRONIC and splits_token(span, tokens, text)))]

    groups = groups and not (say_as is not None and say_as.value in ("telephone", "digits", "characters"))
    grouped = _group_spaces(view, any(decimal[:1] == "," for _, decimal, _ in
                                      number_marks(request.data, request.params.decimal_mark))) \
        if groups else bytearray(len(view))
    first, others = [], request
    if say_as is not None:
        others = replace(request, params=say_as.plain, say_as=None,
                         memo={("written", view): text, SAY_AS_VALUE: say_as.value})
        first = [span for span in found(say_as.recognizers(request.language), request) if say_as.fits(span)]
    before = {end: start for start, end in sequences}
    after = dict(sequences)
    if first:
        _, units, held = _claim(text, tokens, blocks, others, groups)
        unit_at: list[Span | None] = [None] * len(text)
        for unit in units:
            unit_at[unit.start:unit.end] = [unit] * (unit.end - unit.start)
        function_words = frozenset(word.lower() for word in request.data.get("function_words", ()))
        evidence = _evidence_words(text, tokens, held, function_words)
        telephone = say_as.value == "telephone"
        if telephone:
            # A run that the plain analysis keeps as a telephone number is a candidate too, as a second pass sees it
            # once the number in brackets before it reads: `152 397` in `(1) 152 397`. Only a run whose groups hold
            # every digit of the span and no `+` reads: a kept span can hold more text than its groups, as the `+44`
            # of `Dial+44 164` or the `,30 118` of `130 509,30 118`, and its reading would drop that text. A run that
            # a letter or a digit touches is kept for the word it is glued to, not for want of evidence, so the
            # markup does not read it (design.md#design-17-4 step 4), as `76 50` in `76 50h 087`.
            extents = {(span.start, span.end) for span in first}
            for kept_span in held:
                run = fold_digits(text[kept_span.start:kept_span.end])
                touching = text[kept_span.start - 1:kept_span.start] + text[kept_span.end:kept_span.end + 1]
                if (kept_span.keep and kept_span.form is Form.TELEPHONE
                        and (kept_span.start, kept_span.end) not in extents and "+" not in run
                        and not any(is_word_char(char) for char in touching)
                        and fold_digits("".join(kept_span.fields["groups"])) == "".join(filter(str.isdigit, run))):
                    span = replace(kept_span, keep=False)
                    if say_as.fits(span):
                        first.append(span)
        first = [span for span in first if not _cuts(span, unit_at)]
        # The spans kept as written whose evidence word each span holds. A telephone number holds its own groups, and
        # it relies on the other kept spans: it reads only if a say-as span reads each of them (see `_supported`).
        keeps = [{id(written): written for spans in evidence[span.start:span.end] for written in spans
                  if not (telephone and span.start <= written.start and written.end <= span.end)}.values()
                 for span in first]
        # A span that a mark joins to a digit reads only with that digit, so it supports no other span.
        alone = [not any(0 <= joiner < len(view) and 0 <= beyond < len(view) and _joiner(view[joiner])
                         and view[beyond].isdecimal() for joiner, beyond in _sides(span, before, after))
                 for span in first]
        first = _supported(first, keeps, held, alone) if telephone else [span for span, kept_spans in zip(first, keeps)
                                                                          if not kept_spans]
    say_as_count = len(first)
    candidates = [*first, *found(recognizers, others)]
    read = bytearray(len(text))
    other = bytearray(len(text))
    holder: list[Span | None] = [None] * len(text)
    neighbours: dict[int, list[int]] = {}
    claimed: list[Span] = []
    kept: list[Span] = []
    said: set[tuple[int, int]] = set()
    queue = list(range(len(candidates)))
    released = False
    while queue:
        index = heapq.heappop(queue)
        if index >= say_as_count and not released:
            holder = [None] * len(text)
            released = True
        span = candidates[index]
        if any(read[span.start:span.end]) \
                or any(holder[p] not in (None, span) for p in range(span.start, span.end)):
            continue
        sides = _sides(span, before, after)
        if span.form in (Form.LEXICON, Form.LETTERS):
            last = span.end - 1
            while last > span.start and is_mark(view[last]):
                last -= 1
            sides = tuple(side for side, edge in zip(sides, (span.start, last)) if not view[edge].isalpha())
        elif span.form is Form.ABBREVIATION and next_visible(view, span.end).isdigit() \
                and request.data.get("number_abbreviations", {}).get(span.fields["key"]) is not None:
            sides = ()
        if span.form is not Form.ELECTRONIC and _joined(view, span, read, holder, sides, grouped):
            if span.form not in (Form.SYMBOL, Form.EMOJI) and not (released and index < say_as_count):
                holder[span.start:span.end] = [span] * (span.end - span.start)
            for position in (position for side in sides for position in side):
                neighbours.setdefault(position, []).append(index)
            continue
        if span.form is Form.LETTERS and span.fields["clause"] and not _in_clause(span, other):
            span = replace(span, fields=FrozenMap({**span.fields, "reading": "lower"}), keep=False)
        read[span.start:span.end] = b"\x01" * (span.end - span.start)
        if span.keep:
            kept.append(span)
        else:
            claimed.append(span)
            if index < say_as_count:
                said.add((span.start, span.end))
            if span.form is not Form.LETTERS:
                other[span.start:span.end] = b"\x01" * (span.end - span.start)
        for position in range(span.start, span.end):
            for waiting in neighbours.pop(position, ()):
                heapq.heappush(queue, waiting)
    if say_as is not None:
        request.memo[SAY_AS_SPANS] = frozenset(said)
    waiting = {id(span): span for span in holder if span is not None and not any(read[span.start:span.end])}
    held = (*kept, *waiting.values())
    return tuple(sorted(claimed, key=lambda s: s.start)), (*claimed, *held), held


def _supported(spans: Sequence[Span], keeps: Sequence[Iterable[Span]], held: Sequence[Span],
               alone: Sequence[bool]) -> list[Span]:
    """The telephone spans of the say-as that fit: a span fits when, for each kept span whose evidence word it holds,
    the plain analysis keeps that span as a telephone number and a fitting span holds it, so that it reads too, as
    `12 000` reads in `12 000 (1) 437 593`. Another kept span, as `7` in `(09)7 000`, keeps its evidence word: a
    second pass finds the same kept span with no telephone number to read it. A fitting span holds nothing at first,
    so two spans that each hold the evidence word of a kept span of the other do not fit, as `(503 104) 8 000 000
    second.` reads on a second pass the way `(503 104) 8 000 000 2nd.` reads on the first. A span that is not `alone`,
    because a mark joins it to a digit, holds no kept span for another span: in `154.98/(00) 201 193` the run
    `(00) 201 193` reads only when `154.98` reads. Each span and each kept span is taken once."""
    by_start = sorted(held, key=lambda kept_span: kept_span.start)
    starts = [kept_span.start for kept_span in by_start]
    waits = [len(kept_spans) for kept_spans in map(list, keeps)]
    keeps_of: dict[int, list[int]] = {}
    for index, kept_spans in enumerate(keeps):
        for kept_span in kept_spans:
            keeps_of.setdefault(id(kept_span), []).append(index)
    ready = [index for index, count in enumerate(waits) if not count]
    read: set[int] = set()
    fitting = set(ready)
    while ready:
        index = ready.pop()
        span = spans[index]
        if not alone[index]:
            continue
        for kept_span in by_start[bisect_left(starts, span.start):bisect_left(starts, span.end)]:
            if kept_span.form is Form.TELEPHONE and kept_span.end <= span.end and id(kept_span) not in read:
                read.add(id(kept_span))
                for waiting in keeps_of.get(id(kept_span), ()):
                    waits[waiting] -= 1
                    if not waits[waiting]:
                        fitting.add(waiting)
                        ready.append(waiting)
    return [span for index, span in enumerate(spans) if index in fitting]


def _evidence_words(text: str, tokens: Sequence[Token], held: Sequence[Span],
                    function_words: frozenset[str]) -> list[tuple[Span, ...]]:
    """For each character, the spans that stay as written next to the word that holds it: a recognizer reads that
    word as the evidence that keeps the span as written, as `Call` keeps `112` in `Call 112+1.` and `kg` keeps `3/4`
    in `3/4 kg`. A phone word names a run past function words, so a `TELEPHONE` span holds the function words before
    it and the word before them, as `le` and `Appelez` in `Appelez le 35 910 08416252798 2nd`. A word in square
    brackets counts as a function word, as `1` in `Tel. [1] +49 074-63`."""
    marked: list[tuple[Span, ...]] = [()] * len(text)
    words = [token for token in tokens if context_word(token.text) is not None]
    starts = [token.start for token in words]
    for span in held:
        before, after = bisect_left(starts, span.start) - 1, bisect_left(starts, span.end)
        while span.form is Form.TELEPHONE and before > 0 \
                and (context_word(words[before].text).lower() in function_words
                     or text[words[before].start - 1:words[before].start] == "["
                     and text[words[before].end:words[before].end + 1] == "]"):
            for position in range(words[before].start, words[before].end):
                marked[position] += (span,)
            before -= 1
        for word in (words[before] if before >= 0 else None, words[after] if after < len(words) else None):
            if word is not None and (word.end <= span.start or word.start >= span.end) \
                    and (span.form is not Form.TELEPHONE or not context_word(word.text).isdecimal()):
                for position in range(word.start, word.end):
                    marked[position] += (span,)
    return marked


def _cuts(span: Span, unit_at: Sequence[Span | None]) -> bool:
    """Whether the span cuts a span of the plain analysis, which holds its characters as one unit. The units do not
    overlap, so a unit that the span cuts holds the first or the last character of the span."""
    first, last = unit_at[span.start], unit_at[span.end - 1]
    return (first is not None and first.start < span.start) or (last is not None and last.end > span.end)


@dataclass(frozen=True)
class Word:
    """A context word: its offsets in the text, its text, and whether a clause ends after its token."""
    start: int
    end: int
    text: str
    clause_end: bool


def context_words(tokens: Sequence[Token], memo: dict, schemes: Mapping[str, str] = FrozenMap()) -> tuple[Word, ...]:
    """The words of the tokens. A scheme of `schemes` that the language drops, with its `://`, gives no word, as it
    gives no word in the reading. `memo` keeps the words for the call, by the identity of `tokens` and `schemes`."""
    key = ("context_words", id(tokens), id(schemes))
    if key not in memo:
        # The entry holds `tokens` and `schemes`, so their ids stay unique while the entry lives.
        memo[key] = (tokens, schemes, _context_words(tokens, schemes))
    return memo[key][2]


def _context_words(tokens: Sequence[Token], schemes: Mapping[str, str]) -> tuple[Word, ...]:
    found = []
    for index, token in enumerate(tokens):
        if schemes.get(token.text.lower()) == "drop" and "".join(t.text for t in tokens[index + 1:index + 4]) == "://" \
                and tokens[index + 1].start == token.start + len(token.text):
            continue
        word = context_word(token.text)
        if word is not None:
            offset = token.start + token.text.index(word)
            found.append(Word(offset, offset + len(word), word, token.clause_end))
    return tuple(found)


def clause_breaks(text: str) -> tuple[int, ...]:
    """The positions in text that end a clause: `;`, `!` or `?`, or `.` before a capital letter."""
    breaks: list[int] = []
    visible = ""
    for index in range(len(text) - 1, -1, -1):
        char = text[index]
        if char in ";!?" or (char == "." and visible.isupper()):
            breaks.append(index)
        if not char.isspace():
            visible = char
    return tuple(reversed(breaks))


def _clause_break(breaks: Sequence[int], start: int, end: int) -> bool:
    """Whether a clause ends in text[start:end]."""
    index = bisect_left(breaks, start)
    return index < len(breaks) and breaks[index] < end


def clause_window(text: str, words: Sequence[Word], start: int, end: int, direction: int,
                  limit: int = 3, breaks: Sequence[int] | None = None) -> tuple[str, ...]:
    """Up to `limit` context words before (direction -1) or after (+1) text[start:end], within its clause.

    The words are in text order. A word that holds the end of text[start:end] and ends its clause stops the
    window after it. `breaks` are the clause_breaks of text, for a caller that looks up many windows.
    """
    if breaks is None:
        breaks = clause_breaks(text)
    if direction < 0:
        index = bisect_right(words, start, key=lambda word: word.end)
        edge, candidates = start, (words[i] for i in range(index - 1, -1, -1))
    else:
        index = bisect_left(words, end, key=lambda word: word.start)
        if index and words[index - 1].start < end <= words[index - 1].end and words[index - 1].clause_end:
            return ()
        edge, candidates = end, (words[i] for i in range(index, len(words)))
    found: list[str] = []
    for word in candidates:
        if len(found) == limit:
            break
        if direction < 0:
            if word.clause_end or _clause_break(breaks, word.end, edge):
                break
            edge = word.start
        else:
            if _clause_break(breaks, edge, word.start):
                break
            edge = word.end
        found.append(word.text)
        if direction > 0 and word.clause_end:
            break
    return tuple(reversed(found)) if direction < 0 else tuple(found)


class Clauses:
    """The clauses of the context words, for a caller that reads the whole clause around many spans. `around`
    gives the words of `clause_window` with no limit, after one pass over the words.

    Two neighbouring words are in one clause when the first does not end its clause and no clause ends between
    them. The windows before and after a span step over the words by this same rule."""

    def __init__(self, words: Sequence[Word], breaks: Sequence[int]):
        self.words, self.breaks = words, breaks
        joined = [not a.clause_end and not _clause_break(breaks, a.end, b.start) for a, b in zip(words, words[1:])]
        self.first = list(range(len(words)))
        for index, join in enumerate(joined, 1):
            if join:
                self.first[index] = self.first[index - 1]
        self.stop = list(range(1, len(words) + 1))
        for index in range(len(joined) - 1, -1, -1):
            if joined[index]:
                self.stop[index] = self.stop[index + 1]

    def around(self, start: int, end: int) -> tuple[range, range]:
        """The indexes of the words that `clause_window` with no limit gives before and after text[start:end]."""
        words, breaks = self.words, self.breaks
        before = bisect_right(words, start, key=lambda word: word.end)
        after = bisect_left(words, end, key=lambda word: word.start)
        back = ahead = range(0)
        if before and not words[before - 1].clause_end and not _clause_break(breaks, words[before - 1].end, start):
            back = range(self.first[before - 1], before)
        holder = words[after - 1] if after else None
        if (after < len(words) and not _clause_break(breaks, end, words[after].start)
                and not (holder and holder.start < end <= holder.end and holder.clause_end)):
            ahead = range(after, self.stop[after])
        return back, ahead


def check_hints(hints: Mapping[int, Features], analysis: Analysis) -> dict[int, Features]:
    request = analysis.request
    starts = {span.start for span in analysis.spans}
    checked = {}
    for key, features in hints.items():
        if not isinstance(key, int):
            raise ArgumentTypeError(f"a hint key must be an int offset, not {type(key).__name__}")
        if not isinstance(features, Features):
            raise ArgumentTypeError(f"a hint must be Features, not {type(features).__name__}")
        check_features(features, request.language, request.tag)
        if key not in starts:
            message = f"no span starts at offset {key!r}"
            if request.params.strict:
                raise UnsupportedParameterError(message)
            warnings.warn(message, HintWarning, stacklevel=3)
            continue
        checked[key] = features
    return checked


def _unread_runs(text: str, seen: str, symbols: frozenset[str], read_digits: bool, offset: int,
                 stop: int) -> list[tuple[int, int]]:
    """The offsets of the runs of text[offset:stop] that hold a digit or a form symbol, as the view `seen` of the
    text shows them, so the digit of `1️⃣` is no digit."""
    runs = []
    start = None
    for index in range(offset, stop + 1):
        if index < stop and not text[index].isspace():
            if start is None:
                start = index
        elif start is not None:
            if any((read_digits and c.isdecimal()) or c in symbols for c in seen[start:index]):
                runs.append((start, index))
            start = None
    return runs


DECLINED = (DeclinedReading, NotImplementedError)
"""The errors with which a speller declines a span (design.md#design-5-4, #design-10): it cannot read the number, or it
does not offer the method of the form. Any other error of a verbalizer is a defect, and it raises."""


def _ends_in_digits(written: str, spoken: str, request: Request) -> bool:
    """Whether the reading ends in the decimal fraction of the written text, read digit by digit. A number that
    follows such a reading after a space would join its digits."""
    from text2spoken.core.spellers import spell_digits

    head = written.rstrip("0123456789")
    return head != written and head.endswith((",", ".")) and spoken.endswith(spell_digits(written[len(head):], request))


def _number_first(written: str) -> bool:
    """Whether the reading of the written text starts with a number: nothing stands before its first numeric
    character but a decimal mark, or a currency sign with the letters of its code, as in `US$5` and `$.5`."""
    for index, char in enumerate(written):
        if char.isnumeric():
            head = written[:index].rstrip(".," + GROUP_SPACES)
            return not head or (unicodedata.category(head[-1]) == "Sc" and (len(head) == 1 or head[:-1].isalpha()))
    return False


def render(analysis: Analysis, hints: Mapping[int, Features] | None = None) -> str:
    """The spoken text of an analysis. With `LETTERS` on, a run of capitals in the reading of another form reads
    as the `LETTERS` form reads it, so a second pass leaves the reading unchanged (design.md#design-11). When the
    verbalizer declines a say-as span, the text reads as if no say-as were given, with one log warning, or
    `UnsupportedParameterError` in strict mode (design.md#design-17-4)."""
    require_type(analysis, "analysis", Analysis)
    return _render(analysis, hints, None)


def find_unread(analysis: Analysis) -> tuple[UnreadRun, ...]:
    """The runs that `render` leaves as written, in text order: the spans that the verbalizer declines, and the runs
    between spans that hold a digit or a form symbol. It neither raises nor logs for them."""
    require_type(analysis, "analysis", Analysis)
    runs: list[tuple[int, int]] = []
    _render(analysis, None, runs)
    return tuple(UnreadRun(start, end, analysis.text[start:end]) for start, end in sorted(runs))


def _render(analysis: Analysis, hints: Mapping[int, Features] | None, unread_runs: list[tuple[int, int]] | None) -> str:
    """`render`. With a list in `unread_runs`, the offsets of the unread runs go into it, and no error or warning
    reports them."""
    from text2spoken.core.letters import respell
    from text2spoken.core.punctuation import SPACES, punctuation_regions, spoken_gap, sentence_trail
    from text2spoken.core.say_as import READINGS

    if hints is not None:
        require_type(hints, "hints", Mapping)
    request = analysis.request
    language = request.language
    letters = Form.LETTERS in request.params.forms and Form.LETTERS in language.verbalizers
    hints = check_hints(hints or {}, analysis)
    schemes = request.data.get("electronic_schemes", FrozenMap())
    words = context_words(analysis.tokens, request.memo, schemes) if language.context_words else ()
    breaks = clause_breaks(analysis.text)
    marks = punctuation_regions(analysis.text, analysis.spans, analysis.blocks, request)
    say_as = request.say_as
    plain = request if say_as is None else replace(request, params=say_as.plain, say_as=None)
    out: list[str] = []
    passthrough: list[tuple[int, int]] = []
    position = 0
    digits_end = None
    for span in analysis.spans:
        previous, digits_end = digits_end, None
        out.append(spoken_gap(analysis.text, position, span.start, marks))
        passthrough.append((position, span.start))
        said = say_as is not None and say_as.claims(span, request)
        context = SpanContext(request if said else plain,
                              clause_window(analysis.text, words, span.start, span.end, -1, breaks=breaks),
                              clause_window(analysis.text, words, span.start, span.end, 1, breaks=breaks),
                              hints.get(span.start))
        written = analysis.text[span.start:span.end]
        try:
            speak = READINGS.get(span.recognizer) or language.verbalizers[span.form]
            spoken = speak(span, context)
            if letters and span.form not in (Form.LETTERS, Form.LEXICON):
                spoken = respell(spoken, request)
            spoken = language.attach(spoken, span.fields.get("prefix", ""), span.fields.get("suffix", ""))
            trail = sentence_trail(analysis.text, span, request)
            out.append(span.lead + spoken + trail)
            mark = request.data.get("decimal_break")
            if mark:
                gap = analysis.text[position:span.start]
                if previous is not None and gap and not gap.strip(SPACES + GROUP_SPACES + THIN_SPACES) \
                        and spoken != written and _number_first(written):
                    out[previous] += mark
                if not trail and _ends_in_digits(written, spoken, request):
                    digits_end = len(out) - 1
        except DECLINED as error:
            if said and span.recognizer != "say_as_ordinal":
                reason = f"the say-as {say_as.value!r} does not read {written!r} for {request.tag}: {error}"
                if request.params.strict:
                    raise unread_form((written,), reason) from error
                LOG.warning("%s; the text reads as if no say-as were given", reason)
                unsaid = _without_say_as(analysis)
                starts = {other.start for other in unsaid.spans}
                return render(unsaid, {start: hint for start, hint in hints.items() if start in starts})
            if unread_runs is not None:
                unread_runs.append((span.start, span.end))
            elif request.params.strict:
                raise unread_form((written,), f"{span.form}: {error}") from error
            else:
                LOG.warning("unread %s span %r at %d: %s", span.form, written, span.start, error)
            out.append(written)
        except Text2SpokenError:
            raise
        except Exception as error:
            error.add_note(f"text2spoken: the {language.code} verbalizer of {span.form} fails on {written[:80]!r} "
                           f"({len(written)} characters) at {span.start}")
            raise
        position = span.end
    out.append(spoken_gap(analysis.text, position, len(analysis.text), marks))
    passthrough.append((position, len(analysis.text)))
    _check_unread(analysis, passthrough, unread_runs)
    return "".join(out)


def _without_say_as(analysis: Analysis) -> Analysis:
    """The analysis of the same text with no say-as (design.md#design-17-4)."""
    request = replace(analysis.request, params=analysis.request.say_as.plain, memo={}, say_as=None)
    return replace(analysis, spans=classify(analysis.text, analysis.tokens, analysis.blocks, request), request=request)


def _check_unread(analysis: Analysis, passthrough: list[tuple[int, int]],
                  collected: list[tuple[int, int]] | None) -> None:
    request = analysis.request
    symbols = frozenset(symbol for symbol, form in request.data.get("symbols", {}).items()
                        if Form(form) in request.params.forms)
    read_digits = Form.CARDINAL in request.params.forms
    found: list[tuple[int, int]] = []
    view = emoji_view(analysis.text, request.memo)
    blocks = analysis.blocks
    for start, end in passthrough:
        cursor = start
        index = bisect_right(blocks, start, key=lambda block: block[1])
        while index < len(blocks) and blocks[index][0] < end:
            block_start, block_end = blocks[index]
            found += _unread_runs(analysis.text, view, symbols, read_digits, cursor, block_start)
            cursor = block_end
            index += 1
        if cursor < end:
            found += _unread_runs(analysis.text, view, symbols, read_digits, cursor, end)
    if collected is not None:
        collected += found
        return
    texts = [analysis.text[start:end] for start, end in found]
    if not texts:
        return
    if request.params.strict:
        raise unread_form(tuple(texts))
    for run in texts:
        LOG.warning("unread written form %r for %s", run, request.tag)
