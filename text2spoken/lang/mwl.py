"""Mirandese: mwl-PT. The page docs/languages/mwl.md gives the rules and the sources."""
from __future__ import annotations

from text2spoken.core.language import LanguageSpec, Variety
from text2spoken.core.recognizers import (CARDINAL, LEXICON, SHARED, KeptCardinal, OrdinalStop, signed,
                                          speak_cardinal as core_speak_cardinal, speak_lexicon, written_shapes)
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core.spellers import NumtagSpeller
from text2spoken.params import OPTIONS, Form, GrammaticalGender, freeze

F, M = GrammaticalGender.FEMININE, GrammaticalGender.MASCULINE

DATA = freeze({
    **written_shapes(),
    "number_marks": {},
    "sign_words": {"-": "menos"},
    "leads": {},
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


LANGUAGE = LanguageSpec(
    code="mwl",
    cldr_aliases=("pt_PT",),
    varieties=(Variety("mwl-PT"),),
    data=DATA,
    recognizers=(LEXICON, *map(KeptCardinal, (SHARED["money"], SHARED["percent"], SHARED["measure"],
                                              SHARED["date_numeric"], SHARED["fraction"],
                                              OrdinalStop(bare_stop=True))),
                 CARDINAL),
    verbalizers={Form.LEXICON: speak_lexicon, Form.CARDINAL: speak_cardinal},
    spellers={Form.CARDINAL: SPELLER},
    writers=("numtag",),
    genders=frozenset({M, F}),
    default_gender=M,
    context_words=True,
    options={"default_gender": frozenset({"masculine", "feminine"})},
    not_applicable=frozenset(OPTIONS) - {"default_gender"},
)
