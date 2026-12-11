"""Mirandese: mwl-PT. The page docs/languages/mwl.md gives the rules and the sources."""
from __future__ import annotations

from text2spoken.core.language import LanguageSpec, Variety
from text2spoken.core.recognizers import (CARDINAL, LEXICON, SHARED, KeptCardinal, OrdinalStop, TimeClock, signed,
                                          speak_cardinal as core_speak_cardinal, speak_lexicon, written_shapes)
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core.spellers import NumtagSpeller
from text2spoken.errors import DeclinedReading
from text2spoken.params import OPTIONS, Form, GrammaticalGender, freeze

F, M = GrammaticalGender.FEMININE, GrammaticalGender.MASCULINE

DATA = freeze({
    **written_shapes(),
    "number_marks": {},
    "sign_words": {"-": "menos"},
    "leads": {},
    "clock_marks": [{"mark": ":", "seconds": False, "needs": "evidence"}],
    "time_words": ["las", "a", "dende", "até"],
    "time_leads": ["antes de", "apuis de"],
    "time_after_words": ["horas", "h"],
    "noun_gender": {"hora": "feminine", "horas": "feminine", "beç": "feminine", "beçs": "feminine",
                    "delor": "masculine", "delores": "masculine", "die": "masculine", "dies": "masculine"},
})
"""`noun_gender` lists the only nouns with a source. Every other noun takes the masculine: no source gives a rule for
the gender of a Mirandese noun, so that default is unsourced."""

SPELLER = NumtagSpeller({M: "masculine", F: "feminine"})


def counted_gender(context: SpanContext) -> GrammaticalGender:
    """The gender of a number: the hint, then the listed noun right after it, then `default_gender`."""
    if context.hint is not None and context.hint.gender is not None:
        return context.hint.gender
    noun = context.request.data["noun_gender"].get(context.after[0].lower()) if context.after else None
    return GrammaticalGender(noun) if noun else context.request.params.default_gender.get("mwl", M)


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A cardinal in the feminine words of numtag before a feminine noun, else the core reading."""
    fields, digits = span.fields, span.fields["digits"]
    if counted_gender(context) != F or fields["lead"] or (len(digits) > 1 and digits[0] == "0"):
        return core_speak_cardinal(span, context)
    return signed(SPELLER.cardinal(digits, Features(gender=F), context.request), fields["sign"], context.request)


def speak_time(span: Span, context: SpanContext) -> str:
    """`H:MM` as the hour (feminine), `i`, and the minutes: `nuobe i binte`, `seis i meia`. 12:00 is `meidie`.
    A time reads after a time word of the data, or a time word follows it; `a` marks only the hour 12. The hours 0 and 24 and the quarters stay as written."""
    hour, minute = span.fields["hour"], span.fields["minute"]
    word = context.before[-1].lower() if context.before else ""
    if hour == 0 or minute in (15, 45) or (word == "a" and hour != 12):
        raise DeclinedReading(f"no source reads {hour}:{minute:02} after {word!r} in Mirandese")
    words = "meidie" if hour == 12 else SPELLER.cardinal(str(hour), Features(gender=F), context.request)
    if minute == 0:
        return words
    rest = "meia" if minute == 30 else SPELLER.cardinal(str(minute), Features(gender=M), context.request)
    return f"{words} i {rest}"


LANGUAGE = LanguageSpec(
    code="mwl",
    cldr_aliases=("pt_PT",),
    varieties=(Variety("mwl-PT"),),
    data=DATA,
    recognizers=(LEXICON, TimeClock(), *map(KeptCardinal, (SHARED["money"], SHARED["percent"], SHARED["measure"],
                                              SHARED["date_numeric"], SHARED["fraction"],
                                              OrdinalStop(bare_stop=True))),
                 CARDINAL),
    verbalizers={Form.LEXICON: speak_lexicon, Form.TIME: speak_time, Form.CARDINAL: speak_cardinal},
    spellers={Form.CARDINAL: SPELLER},
    writers=("numtag",),
    genders=frozenset({M, F}),
    default_gender=M,
    context_words=True,
    options={"default_gender": frozenset({"masculine", "feminine"})},
    not_applicable=frozenset(OPTIONS) - {"default_gender"},
)
