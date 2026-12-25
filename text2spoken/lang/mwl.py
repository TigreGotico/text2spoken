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
                    "delor": "masculine", "delores": "masculine", "die": "masculine", "dies": "masculine",
                    **dict.fromkeys(["calor", "calores", "fresca", "frescas", "risa", "risas",
                                     "questume", "questumes", "pantasma", "pantasmas"], "feminine"),
                    **dict.fromkeys(["alcatre", "alcatres", "febre", "febres", "naciente", "nacientes",
                                     "quemido", "quemidos", "stante", "stantes"], "masculine")},
})
"""`noun_gender` lists the only nouns with a source. Ferreira, Gramática mirandesa (s.d.), "Sustantibo (2)"
(sendim.net/gramatica/nomes), lists the nouns whose gender is the opposite of Portuguese: «son femeninos: la calor;
la fresca; la risa; la questume; la pantasma» and «son masculinos: l alcatre; l delor; l febre; l naciente; l quemido;
l stante». The plurals follow "Sustantibo (1)": a vowel adds -s, -r adds -es (calor, calores). `fin` and `sangre` take
both genders («la fin / l fin; la sangre / l sangre»), so they are not listed. Every other noun takes the masculine.
Ferreira gives the gender of a noun by its ending only «an regra», with exceptions, so the file does not apply
endings and that default is unsourced."""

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


ARTICLES = frozenset({"l", "la", "ls", "las"})


def speak_time(span: Span, context: SpanContext) -> str:
    """`H:MM` as the hour (feminine), `i`, and the minutes: `nuobe i binte`, `seis i meia`.

    Ferreira, Gramática mirandesa (s.d.), the article: «Para andicar la hora usa-se siempre l artigo … Que horas
    son? Son las dues menos un quarto.» and «Eiceçones: nun s’usa l artigo culas spressones meidie i meia nuite».
    So `las H:45` reads `H+1 menos un quarto` for H+1 from 2 to 12. `meidie` and `meia nuite` take no article
    and no `horas` or `h` after them: there the hour 12 reads `doze`, and 12:00, 0:00 and the quarter to the hour
    stay as written. A time reads after a time word of the data, or a time word follows it; `a` marks only the
    hours 12 and 0. The quarter past the hour (`:15`) and other minute values read as the hour, `i` and the
    minutes, following the pattern of «meidie i binte». The hour 24 and every 0:MM with MM above 0 stay as written."""
    hour, minute = span.fields["hour"], span.fields["minute"]
    before = [w.lower() for w in context.before[-1:]]
    word = before[0] if before else ""
    feminine = Features(gender=F)
    hours_after = bool(context.after) and context.after[0].lower() in ("horas", "h")
    named = word not in ARTICLES and not hours_after
    if minute == 45 and word == "las" and 1 <= hour <= 11 and not hours_after:
        return f"{SPELLER.cardinal(str(hour + 1), feminine, context.request)} menos un quarto"
    if hour == 0 and minute == 0 and named:
        return "meia nuite"
    if hour == 0 or minute == 45 or (word == "a" and hour != 12):
        raise DeclinedReading(f"no source reads {hour}:{minute:02} after {word!r} in Mirandese")
    if hour == 12 and minute == 0:
        if not named:
            raise DeclinedReading("meidie takes no article and no «horas»")
        return "meidie"
    words = "meidie" if hour == 12 and named else SPELLER.cardinal(str(hour), feminine, context.request)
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
