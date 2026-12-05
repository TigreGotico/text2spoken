"""Say-as `address`: the abbreviations of a street address.

The USPS and AFNOR tables that the language files hold name each abbreviation and its reading. The position in the
street part decides whether a written form reads: in English the type of street ends the street name, and in French
it comes right after the house number.
"""
from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from text2spoken.core.language import Request
from text2spoken.core.spans import Span, SpanContext
from text2spoken.core.tokens import Token
from text2spoken.params import FrozenMap, Form

_SEGMENT = re.compile("[^,\n]+")
_WORD = re.compile("[^ \t]+")
_ZIP = re.compile("[0-9]+(?:-[0-9]+)?")


@dataclass(frozen=True)
class _Word:
    start: int
    end: int
    written: str

    @property
    def key(self) -> str:
        return self.written.rstrip(".").lower()

    @property
    def opens_number(self) -> bool:
        return self.written[0].isdigit()


def _reading(word: _Word, reading: str, name: str) -> Span:
    fields = FrozenMap({"key": word.written, "reading": reading})
    return Span(word.start, word.end, Form.ABBREVIATION, fields, recognizer=name)


@dataclass(frozen=True)
class StreetAbbreviation:
    """The abbreviations of an address that the language file reads in their position.

    With `address_position` `last`, as in English, a street part is the text up to the first comma or line break,
    and each later part that opens with a house number. Its last word, before a secondary unit, a `#` or a number,
    is the type of street, or the word before a direction that ends the part, as in `Park Ave S`. A word that is
    not a number comes before it, so `12 St` stays. A direction also opens the street part or follows the house
    number, with two more words after it. A saint name opens a name. A secondary unit takes a number or `#`. A state code in capitals stays as
    written after a comma or before a ZIP code.

    With `first`, as in French, the type of street in a street part is its first word, or the word after the house
    number, and a name follows it."""
    name: str = "say_as_address"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        opening = True
        for segment in _SEGMENT.finditer(text):
            words = [_Word(segment.start() + word.start(), segment.start() + word.end(), word.group())
                     for word in _WORD.finditer(segment.group())]
            if not words:
                continue
            street = opening or words[0].opens_number
            if data["address_position"] == "first":
                if street:
                    yield from self._before_name(words, data)
            else:
                yield from self._after_name(words, opening, street, data)
            opening = False

    def _before_name(self, words: list[_Word], data) -> Iterator[Span]:
        index = 1 if words[0].opens_number else 0
        if index + 1 < len(words) and words[index].key in data["address_suffixes"]:
            reading = data["address_suffixes"][words[index].key]
            if index == 0 and words[0].written[0].isupper():
                reading = reading[0].upper() + reading[1:]
            yield _reading(words[index], reading, self.name)

    def _after_name(self, words: list[_Word], opening: bool, street: bool, data) -> Iterator[Span]:
        suffixes, directions, saints = data["address_suffixes"], data["address_directions"], data["address_saints"]
        units, states = data["address_units"], data["address_states"]

        def state(i: int) -> bool:
            written = words[i].written
            return written.isupper() and written in states and (
                (i == 0 and not opening) or (i + 1 < len(words) and _ZIP.fullmatch(words[i + 1].written) is not None))

        def unit(i: int) -> bool:
            return (words[i].key in units and i + 1 < len(words) and words[i + 1].written[0] in "#0123456789"
                    and not state(i))

        stop = next((i for i in range(1, len(words)) if unit(i) or words[i].written[0] == "#"
                     or _ZIP.fullmatch(words[i].written)), len(words))
        last = stop - 1

        def named(i: int) -> bool:
            return any(_ZIP.fullmatch(before.written) is None for before in words[:i])

        after = street and last >= 2 and words[last].key in directions and named(last - 1) and not state(last)
        if after:
            yield _reading(words[last], directions[words[last].key], self.name)
            last -= 1
        direction_at = 1 if words[0].opens_number else 0
        for i, word in enumerate(words[:last + 1]):
            key = word.key
            if unit(i):
                yield _reading(word, units[key], self.name)
            elif key in directions and street and i == direction_at and last - i >= 2:
                yield _reading(word, directions[key], self.name)
            elif key in saints and i < last and words[i + 1].written[0].isupper():
                yield _reading(word, saints[key], self.name)
            elif key in suffixes and street and i == last and not state(i) and named(i):
                yield _reading(word, suffixes[key], self.name)
        for i in range(last + 2 if after else last + 1, len(words)):
            if unit(i):
                yield _reading(words[i], units[words[i].key], self.name)


def speak_address(span: Span, context: SpanContext) -> str:
    return span.fields["reading"]
