"""Danish: da-DK.

Cardinals and decimals come from numtag. sproget.dk (Dansk Sprognævn and DSL), "Et eller flere ord", section
"Talord", gives the spacing: "Talord under 100 skrives i ét ord: halvtreds femogfirs", and "Talord over 100 skrives
i to eller flere ord: to hundred(e) fire tusind(e) (og) tre hundred(e) (og) treoghalvfems". sproget.dk, "Den 101.
dalmatiner", names "de to valgfrie bogstavskrevne former hundrede og hundred" of 100.

sproget.dk, "Den 101. dalmatiner", gives the two forms of 1: "én/ét". A number with no word after it ends in "en",
the form of counting: da.wikipedia, "Betydende cifre": "1.001 (et tusinde og en)", "10,11 (ti komma en en)". A
number that ends in 1 takes the gender of the noun after it. A native Danish speaker (andlo, text2spoken issue 709):
"the form should follow the noun: "en bil", "hundrede og en bil", but "et hus", "tusind og et hus". With no noun after
it, "en" is the default." The noun list `data/wiktionary/da_noun_genders.json`, which `scripts/extract_noun_genders.py
da` makes from the categories "Danish common-gender nouns" and "Danish neuter nouns" of the English Wiktionary (CC BY-SA
4.0), gives the neuter nouns: 1 before such a noun reads "et", through `noun_one`. Before every other word, 1 reads "en": a word that is
no noun takes the default, and the list holds about three common-gender nouns for each neuter noun.

A decimal reads its decimals digit by digit after "komma", with the zeros at the end. da.wikipedia, "Betydende
cifre": "10,11 (ti komma en en)", "100,0 (Et hundrede komma nul)". The decimal mark is the comma and the group mark
is the full stop, as in "1.234 (et tusinde to hundrede og fire og tredive)" of that article.

`digit_words` holds the words of 0 to 9. The sources above give "nul", "en", "to", "tre", "fire", "fem" and
"syv"; "seks", "otte" and "ni" are the words of numtag. The sign word of the minus sign is "minus".

A clock time with `.` or `:` between the hour and the minutes reads after "klokken" or "klokken er" (`time_leads`),
on the 12-hour face. The same course book, page 63: "Det er tirsdag morgen. Klokken er 7.30."
Styrelsen for International Rekruttering og Integration, "Lær dansk" (course book for course participants), section
"Tid", page 55: "klokken fem (17.00)", "klokken halv to (13.30)", "klokken halv otte (7.30)". Studieskolen,
"Hvad er klokken?": "Kvart over 12.", "Den er næsten kvart i 10". `clock_readings` holds these four readings by the
minute, with `{0}` for the hour and `{1}` for the next hour. Any other minute, an hour 1 of the face, whose word
("en" or "et") no source gives, and a time with seconds stay as written. A word of `time_vetoes` after the time, as
in `klokken 8.30 kr.`, makes it no time.

A year after "i" reads in hundreds, as the class `Year` says. An ordinal before a lowercase word that is no
month name reads as an ordinal, as the class `Ordinal` says. Money, percentages, measures, numeric dates, fractions
and other ordinals stay as written, as for a language with no file
(design section 6.1). A say-as ordinal and a say-as date read as in a language with no file: the ordinal through the
RBNF `da` rule set `spellout-ordinal-common`, with the corrections of `data/rbnf_corrections.json`, and the date by
the CLDR `long` pattern.
"""
from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import cache
from importlib.resources import files
import json

from text2spoken.errors import DeclinedReading
from text2spoken.core.language import LanguageSpec, Request, Variety
from text2spoken.core.recognizers import (CARDINAL, LEXICON, SHARED, OrdinalStop, Written, numbers_in,
                                          speak_cardinal, speak_cldr_date, speak_decimal, speak_lexicon,
                                          speak_ordinal, written_shapes)
from text2spoken.core.spans import FIELDS, Features, Span, SpanContext
from text2spoken.core.spellers import NumtagSpeller, RbnfSpeller
from text2spoken.core.times import day_hour, twelve_hour
from text2spoken.core.tokens import Token, is_bounded
from text2spoken.params import OPTIONS, FrozenMap, Form, freeze

DATA = freeze({
    **written_shapes(),
    "number_marks": {"Latn": [{"decimal": ",", "group": "."}]},
    "sign_words": {"-": "minus"},
    "digit_words": ["nul", "en", "to", "tre", "fire", "fem", "seks", "syv", "otte", "ni"],
    "leads": {},
    "noun_one": {"en": "et"},
    "clock_marks": [{"mark": ".", "seconds": False, "needs": "evidence"},
                    {"mark": ":", "seconds": False, "needs": "evidence"}],
    "time_words": ["klokken"],
    "time_leads": ["klokken er"],
    "time_vetoes": ["kr", "kroner", "øre", "euro", "procent", "kg", "g", "km", "m", "cm", "mm", "l"],
    "clock_readings": {"0": "{0}", "15": "kvart over {0}", "30": "halv {1}", "45": "kvart i {1}"},
    "year_prepositions": ["i"],
})

KEPT_FIELDS = freeze(dict.fromkeys(FIELDS[Form.CARDINAL], ""))


class Kept(Written):
    """`Written` with cardinal spans: the language file contract (design section 5.2) asks that each span has the
    form of its recognizer."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in self.shape.find(text, tokens, request):
            yield replace(span, form=Form.CARDINAL, fields=KEPT_FIELDS, recognizer=self.name, keep=True)


class DaSpeller(NumtagSpeller):
    """numtag, with the decimals digit by digit and the years in hundreds."""

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """numtag drops the zeros at the end of the decimals, which "Betydende cifre" says."""
        digits = " ".join(self.cardinal(digit, Features(), request) for digit in fraction)
        return f"{self.cardinal(integer or '0', features, request)} komma {digits}"

    def year(self, digits: str, features: Features, request: Request) -> str:
        """A year from 1100 to 1999 in hundreds, and the rest after "og", the long form of Nyt fra Sprognævnet
        1999/1: "Den lange udtale er den traditionelle, og det er den der kan bruges ved alle årstal"."""
        hundreds, rest = divmod(int(digits), 100)
        if not 11 <= hundreds <= 19:
            return self.cardinal(digits, features, request)
        words = f"{self.cardinal(str(hundreds), features, request)} hundrede"
        return f"{words} og {self.cardinal(str(rest), features, request)}" if rest else words


SPELLER = DaSpeller({})


@cache
def neuter_nouns() -> frozenset[str]:
    """The nouns of one gender, neuter, of `data/wiktionary/da_noun_genders.json`."""
    path = files("text2spoken") / "data" / "wiktionary" / "da_noun_genders.json"
    return frozenset(json.loads(path.read_text(encoding="utf-8"))["neuter"])


def speak_da_cardinal(span: Span, context: SpanContext) -> str:
    """A cardinal whose last word changes by `noun_one` before a neuter noun."""
    words = speak_cardinal(span, context)
    if context.after and context.after[0].lower() in neuter_nouns():
        *head, last = words.split(" ")
        words = " ".join([*head, context.request.data["noun_one"].get(last, last)])
    return words

@cache
def month_names() -> frozenset[str]:
    """The twelve CLDR month names of `data/cldr/da.dates.json`."""
    path = files("text2spoken") / "data" / "cldr" / "da.dates.json"
    return frozenset(json.loads(path.read_text(encoding="utf-8"))["months"])


@dataclass(frozen=True)
class Ordinal:
    """Digits, a full stop, one space and a lowercase word that is no month name, as in `den 21. gang`: Danish
    writes an ordinal as the number and a full stop (Retskrivningsordbogen, «enogtyvende», talord). A month name
    after the stop shows a date, as in `21. maj`, and a capital or the end of the text can show the end of a
    sentence, so these stay with the other recognizers."""
    name: str = "ordinal"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        months = month_names()
        for number in numbers_in(text, request):
            stop = number.end
            if number.fraction is not None or text[stop:stop + 2] != ". ":
                continue
            end = stop + 2
            while end < len(text) and text[end].isalpha():
                end += 1
            word = text[stop + 2:end]
            if word and word.islower() and word not in months:
                yield Span(number.start, stop + 1, Form.ORDINAL,
                           FrozenMap({"digits": number.integer, "marker": ".", "prefix": "", "suffix": "",
                                      "script": number.script}), recognizer=self.name)


def speak_time(span: Span, context: SpanContext) -> str:
    """The reading of `clock_readings` for the minute, with the hour and the next hour on the 12-hour face:
    `13.30` reads "halv to"."""
    fields = span.fields
    request = context.request
    pattern = request.data["clock_readings"].get(str(fields["minute"]))
    if pattern is None or fields["second"] is not None:
        raise DeclinedReading(f"no Danish source gives the reading of the minute {fields['minute']}")
    hour = day_hour(fields["hour"], fields["period"])
    for step in (0, 1):
        if f"{{{step}}}" in pattern:
            face = twelve_hour(hour + step)
            if face == 1:
                raise DeclinedReading("no Danish source gives the word of the hour 1")
            pattern = pattern.replace(f"{{{step}}}", SPELLER.cardinal(str(face), Features(), request))
    return pattern


@dataclass(frozen=True)
class Year:
    """A number from 1100 to 1999 right after a word of `year_prepositions`, as in `Det skete i 1972.`, with no
    lowercase word after it and no group mark. Dansk Sprognævn, Nyt fra Sprognævnet 1999/1: "Et årstal som 1972
    kan enten udtales nitten hundrede (og) tooghalvfjerds eller nitten tooghalvfjerds. Den lange udtale er den
    traditionelle". A lowercase word after the number shows a count, as in `i 1972 kommuner`, and a group mark
    shows a count, as in `i 1.972`, so the number stays a cardinal."""
    name: str = "year"
    form: Form = Form.YEAR

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in numbers_in(text, request):
            if number.fraction is not None or not text[number.start:number.end].isdecimal() \
                    or not 1100 <= int(number.integer) <= 1999 \
                    or text[number.start - 1:number.start] != " ":
                continue
            if not any(text[max(0, number.start - len(word) - 1):number.start - 1].lower() == word
                       and is_bounded(text, number.start - len(word) - 1, number.start - 1)
                       for word in request.data["year_prepositions"]):
                continue
            after = text[number.end:number.end + 2]
            if after[:1].isalnum() or after[:1] in ".," and after[1:2].isdecimal() \
                    or after[:1] == " " and after[1:2].islower():
                continue
            yield Span(number.start, number.end, Form.YEAR, FrozenMap({"digits": number.integer, "suffix": ""}),
                       recognizer=self.name)


def speak_year(span: Span, context: SpanContext) -> str:
    return context.request.language.spellers[Form.YEAR].year(span.fields["digits"], Features(), context.request)


class DaOrdinalSpeller(RbnfSpeller):
    """CLDR gives the cardinal "tusinde" as the ordinal of 1000, so a span with that reading declines."""

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        words = super().ordinal(digits, features, request)
        if words == self.cardinal(digits, features, request):
            raise DeclinedReading(f"the CLDR da ordinal of {digits} is its cardinal")
        return words


ORDINAL = DaOrdinalSpeller(cardinal={Features(): "spellout-cardinal-common"},
                           ordinal={Features(): "spellout-ordinal-common"})

LANGUAGE = LanguageSpec(
    code="da",
    serves=(),
    cldr_aliases=(),
    varieties=(Variety("da-DK"),),
    data=DATA,
    recognizers=(LEXICON, SHARED["time_clock"], Year(), Ordinal(), *map(Kept, (SHARED["money"], SHARED["percent"], SHARED["measure"], SHARED["date_numeric"],
                                       SHARED["fraction"], OrdinalStop(bare_stop=True))),
                 SHARED["decimal"], CARDINAL),
    verbalizers={Form.LEXICON: speak_lexicon, Form.CARDINAL: speak_da_cardinal, Form.DECIMAL: speak_decimal,
                 Form.DATE: speak_cldr_date, Form.YEAR: speak_year, Form.ORDINAL: speak_ordinal, Form.TIME: speak_time},
    spellers={Form.CARDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.ORDINAL: ORDINAL, Form.YEAR: SPELLER},
    writers=("numtag", "unicode-rbnf"),
    genders=frozenset(),
    default_gender=None,
    animacies=frozenset(),
    noun_classes=frozenset(),
    numeral_systems=frozenset(),
    context_words=True,
    options={},
    not_applicable=frozenset(OPTIONS),
)
