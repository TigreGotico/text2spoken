"""Galician: gl-ES.

The sources are the Normas ortográficas e morfolóxicas do idioma galego of the Real Academia Galega and the Instituto
da Lingua Galega (NOMIG, 23rd edition, 2012), the Dicionario da Real Academia Galega (DRAG), the article "Unha
cuestión ortográfica. As abreviaturas, os símbolos e as siglas" by Carlos Díaz Abraira in Cadernos de Lingua, the
journal of the RAG, and CLDR 49.

Cardinals, ordinals, decimals and fractions come from numtag. Its Galician words follow NOMIG section 16.1: "e"
joins only a ten and a unit, "vinte e un", "trinta e un, trinta e unha", and no "e" follows cento, another hundred or
"mil": NOMIG writes "cento un, cento unha etc.", DRAG "cento" writes "Na parroquia somos cento dezasete veciños", NOMIG
section 16.4 writes "(7/345) sete trescentos corenta e cincoavos", DRAG "grao" writes "douscentos doce", and the guide
"A calidade da redacción administrativa" of the Escola Galega de Administración Pública (EGAP), section 3, writes the
year "dous mil dez".

Of the words of a number, only un, dous and the hundreds from 200 take the feminine: NOMIG section 16.1 writes
"un/unha", "dous/dúas", "vinte e un / vinte e unha", "vinte e dous / vinte e dúas", "cento un, cento unha",
"douscentos / duascentas", "trescentos / trescentas" and "cincocentos / cincocentas, quiñentos/ -as". "Cento,
millón, billón, trillón, aínda que expresan número, funcionan como substantivos" (section 16.1), and DRAG "millón"
is a "substantivo masculino", so a number before a scale noun stays masculine: "dous millóns". A feminine number
reads only when the words of numtag follow this rule. A number with a feminine form before mil stays as written,
because no source of the file gives that form. A number with no word that changes reads in the masculine words in
both genders: NOMIG lists one form of "cero" and of each other word.

A number before a noun agrees with the noun. The gender of the noun comes from the `noun_gender` table, then from
the endings of `gender_suffixes`. NOMIG section 12: "O feminino dos substantivos e adxectivos fórmase comunmente coa
terminación -a [...] ou substitúe a vogal final da forma do masculino se remata en vogal átona (sobriño / sobriña)",
so a noun in -a or -as is feminine and a noun in -o or -os is masculine: `1 casa` reads "unha casa" and
`200 pereiras` reads "duascentas pereiras". The `noun_gender` table holds the nouns that the endings do not give, each
from its DRAG entry: "día", "mapa", "problema", "sistema", "tema", "programa", "idioma", "clima", "planeta",
"dilema", "esquema", "poema", "drama", "teorema", "telegrama", "panorama", "enigma", "aroma", "prisma", "cometa"
and "diagrama", "substantivo masculino", "poeta (feminino: poetisa)", and "man", "substantivo feminino";
and the nouns in -se of NOMIG section 9.5: "son todas do xénero feminino: análise, [...] crise, [...] fase,
[...] frase, [...] tese". A word of `function_words` is no noun. A number before a word with no gender reads
in the masculine, or in the feminine when the caller gives `default_gender` feminine. A number with the group mark
before a lowercase word with no gender stays as written (`KeptGrouped`) when its words change in the feminine.

The decimal mark is the comma: DRAG "coma", "Signo ortográfico (,) [...] que separa os números decimais nunha cifra.
[...] Dous coma cinco puntos (2,5)". The group mark is the full stop: NOMIG section 16.4 writes "1/1.000.000", and
Cadernos de Lingua writes "1.000 km" and "2.212 t". CLDR 49 `gl` gives the no-break space as the group mark, so a
space, a no-break space and a narrow no-break space are group marks too: `1 000 000 de euros` reads "un millón de
euros", as `1.000.000 de euros` does. Some runs stay as written through `KEPT_SPACE_GROUPS`. A run of three groups of
three digits, as `981 123 456`, is also the shape of a telephone number in Spain, "9xx xxx xxx (within Spain)" in
the Wikipedia article "Telephone numbers in Spain", where 981 is the code of A Coruña and Lugo, and the file has no
telephone reading. The run stays as written also after one two-digit group or with its first group in brackets, and
digit groups after a country code, `+34` or `0034`, stay as written. A fraction in groups after the decimal comma, as
`0,264 7`, stays as written, because the file reads no group in a fraction, and so does a run such as `3.141 592 6`,
whose last group is short. Three digits before groups of two digits, as `981 12 34 56` or `400 00`, stay as written:
CLDR 49 `gl` groups the digits of a number in threes (the pattern `#,##0.###`), so the run is no one number, and its
first group read alone would give a wrong amount. A decimal with one digit after the comma reads "coma": DRAG
"coma", "Dous coma cinco puntos (2,5)". A bare decimal with two or more digits reads the Xunta way, Xunta de
Galicia, Números racionais, unidade 8, sec. 1.1: "16,725 → dezaseis unidades e setecentas vinte e cinco milésimas".
The source covers a bare number only: before a word, as a unit or a currency name, in a percentage and in an
amount of money, a decimal reads "coma". A minus sign reads "menos": DRAG "menos", "Signo matemático que indica que un elemento
se lle resta a outro. O signo menos represéntase cun trazo (-)".

A fraction is a cardinal and the name of the part, from numtag, by NOMIG section 16.4 (Partitivos): "medio, -a",
"terzo, -a", "cuarto, -a", [...] "décimo, -a", "centésimo, -a", "milésimo, -a", and from 11 to 99 "o partitivo faise
engadindo ao cardinal o sufixo -avo: (1/16) un dezaseisavo, (2/29) dous vinte e noveavos". "medio" agrees with its noun (DRAG "medio (feminino: media)",
"Xa leu media novela"), so 1/2 before a word stays as written, and so does 1/2 with another numerator. Another
fraction reads before "de" and its contractions in `of_words`, as `3/4 da poboación`, or with no word after it.
Before another word, or after a word of `date_words`, the slash may write a date of the CLDR 49 `gl` short date
pattern `dd/MM/yy`, so the fraction stays as written. A mixed number stays as written.

A percentage is the number and "por cento": DRAG "cento", "Por cento Expresión precedida dun número, que se emprega
para indicar unha porcentaxe. Rebaixáronme o cincuenta por cento do prezo". Cadernos de Lingua names the sign "%
(tanto por cento)".

Units come from CLDR 49 (`cldr-units-full`, the `long` patterns of `gl`). CLDR gives no `gl` unit a gender, so
`unit_genders` gives the gender of each symbol of `unit_symbols`, each from its DRAG entry: "quilogramo substantivo
masculino [...] O seu símbolo é kg", "gramo [...] g", "quilómetro [...] km", "metro [...] m", "centímetro [...] cm",
"milímetro [...] mm", "litro [...] l", "mililitro [...] ml", "minuto [...] min", all masculine, and "hora substantivo
feminino [...] O seu símbolo é h". So `2 h` reads "dúas horas". Another unit, as the degree, reads only an amount
whose words are the same in both genders. A measure with a dimension mark, as `3 × 4 cm`, stays as written, because
no source of the file gives the word for the mark. A number and a unit symbol that CLDR 49 `gl` does not hold and
that every language writes the same way, as `5000 mAh` or `5 mL`, stays as written (`KeptMeasure`).

Currency names come from CLDR 49 (`cldr-numbers-full`, `currencies.json` of `gl`): `15 €` reads "quince euros".
CLDR gives a currency no gender, so `currency_genders` gives the gender of the euro (DRAG "euro substantivo
masculino") and of the dollar (DRAG "dólar substantivo masculino"). Another currency, such as the pound, reads only an
amount whose words are the same in both genders. `$` reads "dólar": Cadernos de Lingua names it "$ (dólar
americano)", and DRAG "dólar" writes the plural "pagalas en dólares". An amount with decimals stays as written,
because no source of the file gives the reading of the cents. A scale word after the amount takes "de" before the
currency name: DRAG "millón", "Tocoulle un millón de euros". A unit name takes "de" after a scale noun in the same
way.

A character that no other form claims reads by its CLDR 49 annotation name of `gl`. `symbol_names` replaces the CLDR
name "sección" of `§` with the name that DRAG "parágrafo" gives: "Signo ortográfico (§) que se utiliza para marcar os
parágrafos", and that Cadernos de Lingua gives: "§ (parágrafo)".

The titles and abbreviations come from DRAG and Cadernos de Lingua. DRAG "señor": "a súa abreviatura é Sr. ou Sra.";
DRAG "don": "A abreviatura desta palabra é D. para o masculino e D.ª para o feminino"; DRAG "etcétera":
"Xeralmente escríbese coa abreviatura etc."; Cadernos de Lingua: "doutor = Dr.", "doutora = Dra.", "por exemplo = p.
ex.", and, before a number, "número = núm.", "páxina = p., páx.", "artigo = art.", "capítulo = cap." and "volume =
vol.". A title reads in lowercase, as DRAG writes it: "O señor Xosé anda sempre a fumar". `D.` stays as written,
because it is also the initial of a name. Cadernos de Lingua gives "aproximado, aproximadamente = aprox.", two words
for one abbreviation, so `aprox.` stays as written.

An ordinal in figures, as `1.º`, `2.ª` or `11ª`, reads the ordinal of numtag in the gender of its mark: `º` is
masculine and `ª` feminine. A bare `º` is also the degree sign, so it stays as written. A number
with group marks stays as written. Sources for the written form: Xunta SXPL manual p. 44 "1ª planta"; NOMIG p. 4 "23ª
edición". A say-as `ordinal` reads the same ordinal of numtag, whose words are those of NOMIG section 16.2:
"primeiro", "segundo", [...] "sétimo", [...] "décimo", "undécimo / décimo primeiro", [...] "vixésimo", "vixésimo
primeiro", [...] "sesaxésimo", [...] "centésimo", "milésimo", "millonésimo". "Todas estas formas admiten morfemas de
xénero e número, que nas formas compostas só se unen ao último elemento (décimo primeira)". A numeric date stays as written, and so
does a clock time: ovos-date-parser has no Galician `spoken_*` reading. A say-as `date` reads the CLDR 49 `gl` long
date pattern `d 'de' MMMM 'de' y`, as on a tag with no file (design section 17.5).
"""
from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache

from text2spoken.core.currencies import currency_name, currency_table
from text2spoken.core.language import LanguageSpec, Request, Variety, plural_category, resolve
from text2spoken.core.numbers import written_amount
from text2spoken.core.recognizers import (SHARED, Money, SpaceGroups, numbers_in, signed as core_signed,
                                          speak_abbreviation, speak_cardinal as core_speak_cardinal, speak_cldr_date,
                                          speak_decimal as core_speak_decimal, speak_lexicon,
                                          speak_percent as core_speak_percent, written_shapes)
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core.spellers import DIGIT_BOUND, NumtagSpeller, bounded_integer
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.tokens import Token, digit_script, fold_digits
from text2spoken.core.units import unit_reading
from text2spoken.errors import DeclinedReading
from text2spoken.params import OPTIONS, FrozenMap, Form, GrammaticalGender, NormalizationParams, freeze

M, F = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE

DATA = freeze({
    "number_marks": {"Latn": [{"decimal": ",", "group": ". \u00a0\u202f"}]},
    "sign_words": {"-": "menos"},
    "digit_words": ["cero", "un", "dous", "tres", "catro", "cinco", "seis", "sete", "oito", "nove"],
    "leads": {},
    "ordinal_marks": {".º": "masculine", ".ª": "feminine", "º": "masculine", "ª": "feminine"},  # longest first
    "of_words": ["de", "do", "da", "dos", "das"],
    "date_words": ["o", "do", "ao", "no", "polo", "día"],
    "percent": {"signs": ["%"], "position": "after", "word": "por cento"},
    "currency_symbols": ["EUR", "USD"],
    "currencies": {"EUR": {"minor": {"one": "céntimo", "other": "céntimos"}},
                   "USD": {"symbols": ["$"], "one": "dólar", "other": "dólares"}},
    "currency_genders": {"EUR": "masculine", "USD": "masculine"},
    "scales": {"millón": "millón", "millóns": "millóns"},
    "unit_symbols": ["kg", "g", "km", "m", "cm", "mm", "l", "ml", "h", "min"],
    "unit_genders": {"kg": "masculine", "g": "masculine", "km": "masculine", "m": "masculine", "cm": "masculine",
                     "mm": "masculine", "l": "masculine", "ml": "masculine", "h": "feminine", "min": "masculine"},
    "dimension_marks": ["x", "×"],
    "titles": {"Sr.": "señor", "Sra.": "señora", "Dr.": "doutor", "Dra.": "doutora", "D.ª": "dona"},
    "abbreviations": {"etc.": "etcétera", "p. ex.": "por exemplo"},
    "sentence_final": ["etc."],
    "number_abbreviations": {"núm.": "número", "páx.": "páxina", "art.": "artigo", "cap.": "capítulo",
                             "vol.": "volume"},
    "symbols": {"%": "percent", "€": "money", "$": "money", "£": "money", "¥": "money", "°": "measure",
                "×": "measure"},
    "symbol_names": {"§": "parágrafo"},
    "operators": {},
    "noun_gender": {"día": "masculine", "días": "masculine", "mapa": "masculine", "mapas": "masculine",
                    "problema": "masculine", "problemas": "masculine", "sistema": "masculine", "sistemas": "masculine",
                    "tema": "masculine", "temas": "masculine", "programa": "masculine", "programas": "masculine",
                    "idioma": "masculine", "idiomas": "masculine", "clima": "masculine", "climas": "masculine",
                    "poeta": "masculine", "poetas": "masculine", "planeta": "masculine", "planetas": "masculine",
                    "dilema": "masculine", "dilemas": "masculine", "esquema": "masculine", "esquemas": "masculine",
                    "poema": "masculine", "poemas": "masculine", "drama": "masculine", "dramas": "masculine",
                    "teorema": "masculine", "teoremas": "masculine", "telegrama": "masculine",
                    "telegramas": "masculine", "panorama": "masculine", "panoramas": "masculine",
                    "enigma": "masculine", "enigmas": "masculine", "aroma": "masculine", "aromas": "masculine",
                    "prisma": "masculine", "prismas": "masculine", "cometa": "masculine", "cometas": "masculine",
                    "diagrama": "masculine", "diagramas": "masculine",
                    "man": "feminine", "mans": "feminine", "análise": "feminine", "análises": "feminine",
                    "crise": "feminine", "crises": "feminine", "fase": "feminine", "fases": "feminine",
                    "frase": "feminine", "frases": "feminine", "tese": "feminine", "teses": "feminine"},
    "gender_suffixes": [["a", "feminine"], ["as", "feminine"], ["o", "masculine"], ["os", "masculine"]],
    "function_words": ["a", "as", "o", "os", "da", "das", "do", "dos", "na", "nas", "no", "nos", "á", "ás", "ó", "ós",
                       "coa", "coas", "co", "cos", "pola", "polas", "polo", "polos", "para", "contra", "ata", "como",
                       "cando", "pero", "ou", "nin", "unha", "outra", "outras", "outro", "outros", "cada", "isto",
                       "iso", "aquilo", "ese", "esa", "este", "esta", "aquela", "aquel"],
})

VARIETIES = (Variety("gl-ES"),)

FEMININE_ENDS = {"un": "unha", "dous": "dúas"}
"""The words of a number that take the feminine, also at the end of a compound: NOMIG 16.1 "un/unha", "dous/dúas",
"vinte e un / vinte e unha"."""

class GalicianSpeller:
    """numtag cardinals, ordinals, decimals and fractions. A feminine cardinal reads only when its words follow NOMIG
    section 16.1 (module docstring)."""

    def __init__(self):
        self.numtag = NumtagSpeller({M: "masculine", F: "feminine"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        words = self.numtag.cardinal(digits, Features(), request)
        if features.gender != F:
            return words
        expected = feminine(words)
        if expected is None:
            raise DeclinedReading(f"no source gives the feminine of {words!r}")
        if expected == words:
            return words
        written = self.numtag.cardinal(digits, Features(gender=F), request)
        if written != expected:
            raise DeclinedReading(f"numtag writes the feminine {written!r}, not {expected!r}")
        return written

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return self.numtag.ordinal(digits, Features(gender=features.gender or M), request)

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        return self.numtag.decimal(integer, fraction, Features(), request)

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        if bounded_integer(denominator) == 2 and bounded_integer(numerator) != 1:
            raise DeclinedReading("no source gives the plural of medio")
        return self.numtag.fraction(numerator, denominator, Features(), request)


SPELLER = GalicianSpeller()


def feminine(masculine: str) -> str | None:
    """The feminine of the words of a cardinal: un and dous become unha and dúas, also at the end of a compound, and
    a hundred in -centos becomes -centas, with duas for dous. None when such a word stands before "mil", for which the
    file has no source. A word before a scale noun stays masculine, because it counts the noun: "dous millóns"."""
    words = masculine.split()
    out = []
    for index, word in enumerate(words):
        if word in FEMININE_ENDS:
            changed = FEMININE_ENDS[word]
        elif word.endswith("centos"):
            head = word.removesuffix("centos")
            changed = ("duas" if head == "dous" else head) + "centas"
        elif word == "quiñentos":
            changed = "quiñentas"
        else:
            changed = word
        following = words[index + 1] if index + 1 < len(words) else ""
        if changed != word and following in scale_words():
            changed = word
        elif changed != word and following == "mil":
            return None
        out.append(changed)
    return " ".join(out)


def gendered(words: str) -> bool:
    """Whether the words of a cardinal change in the feminine, or have no feminine that the file gives."""
    return feminine(words) != words


@lru_cache(maxsize=1)
def scale_words() -> frozenset[str]:
    """The scale nouns that numtag writes after a number: "millón", "millóns". The list stops where numtag writes no
    scale noun."""
    request = resolve("gl-ES", NormalizationParams())
    words = set()
    for power in range(6, DIGIT_BOUND, 3):
        try:
            readings = [SPELLER.cardinal(str(lead * 10 ** power), Features(), request).split() for lead in (1, 2)]
        except DeclinedReading:
            break
        if all(len(reading) == 2 for reading in readings):
            words.update(reading[1] for reading in readings)
        elif any(reading[-1] not in words for reading in readings):
            break
    return frozenset(words)


def counted(digits: str, gender: str | None, request: Request) -> str:
    """A whole number before a noun of the given gender. With no gender, the number reads only when its words are the
    same in both genders."""
    if gender == F.value:
        return SPELLER.cardinal(digits, Features(gender=F), request)
    words = SPELLER.cardinal(digits, Features(), request)
    if gender != M.value and gendered(words):
        raise DeclinedReading(f"no gender for the noun after {words!r}")
    return words


def before_noun(words: str, noun: str) -> str:
    """The number words and the noun, with de after a scale noun: "tres millóns de quilómetros"."""
    return f"{words} de {noun}" if words.split()[-1] in scale_words() else f"{words} {noun}"


def gender_of(word: str, request: Request) -> GrammaticalGender | None:
    """The gender of a noun: the `noun_gender` table for the word in lower case, then the endings of
    `gender_suffixes`. None for a word of `function_words` and for a word that no ending names."""
    data, lower = request.data, word.lower()
    if lower in data["function_words"]:
        return None
    if lower in data["noun_gender"]:
        return GrammaticalGender(data["noun_gender"][lower])
    for suffix, gender in data["gender_suffixes"]:
        if lower.endswith(suffix):
            return GrammaticalGender(gender)
    return None


def counted_gender(context: SpanContext) -> GrammaticalGender | None:
    """The gender of a number: the hint, then the gender of the noun right after it, then `default_gender`."""
    if context.hint is not None and context.hint.gender is not None:
        return context.hint.gender
    found = gender_of(context.after[0], context.request) if context.after else None
    return found or context.request.params.default_gender.get(LANGUAGE.code)


def check_sign(sign: str, request: Request) -> None:
    """A sign with no word in `sign_words`, as `+`, keeps the form as written: no source of the file gives the word."""
    if sign and sign not in request.data["sign_words"]:
        raise DeclinedReading(f"no word for the sign {sign!r}")


def signed(words: str, sign: str, request: Request) -> str:
    """The words of a number after the word of its sign."""
    check_sign(sign, request)
    return core_signed(words, sign, request)


def speak_decimal(span: Span, context: SpanContext) -> str:
    """A bare decimal of two or more digits reads the Xunta way. One digit, or a word after the number, reads "coma"."""
    fields, request = span.fields, context.request
    check_sign(fields["sign"], request)
    if len(fields["fraction"]) < 2 or (context.after and context.after[0][:1].isalpha()):
        return core_speak_decimal(span, context)
    words = SPELLER.numtag.decimal_in_parts(fields["integer"], fields["fraction"], Features(), request)
    return signed(words, fields["sign"], request)


def speak_percent(span: Span, context: SpanContext) -> str:
    check_sign(span.fields["amount"]["sign"], context.request)
    return core_speak_percent(span, context)


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A cardinal in the gender of `counted_gender`, through the core verbalizer for the masculine."""
    fields, request = span.fields, context.request
    gender = counted_gender(context)
    digits = fields["digits"]
    if gender != F or fields["lead"] or (len(digits) > 1 and digits[0] == "0"):
        return core_speak_cardinal(span, context)
    return signed(SPELLER.cardinal(digits, Features(gender=F), request), fields["sign"], request)


def speak_fraction(span: Span, context: SpanContext) -> str:
    """A fraction with no word after it, or before a word of `of_words`. 1/2 reads only with no word after it. After
    a word of `date_words` the slash may write a date, and before another word the noun may need another form, so the
    fraction stays as written. A mixed number stays as written."""
    fields, request = span.fields, context.request
    if fields["whole"]:
        raise DeclinedReading("no source gives the reading of a mixed number")
    if context.before and context.before[-1].lower() in request.data["date_words"]:
        raise DeclinedReading(f"a fraction after {context.before[-1]!r} may be a date")
    after = context.after[0] if context.after else ""
    if after[:1].isalpha():
        if bounded_integer(fields["denominator"]) == 2 or after not in request.data["of_words"]:
            raise DeclinedReading(f"a fraction before {after!r}")
    words = SPELLER.fraction(fields["numerator"], fields["denominator"], Features(), request)
    return signed(words, fields["sign"], request)


def speak_measure(span: Span, context: SpanContext) -> str:
    """The amount and the CLDR unit name, the amount in the gender of `unit_genders`."""
    request = context.request
    if span.fields["relation"]:
        raise DeclinedReading("no source gives the Galician word for a dimension mark")
    amount, unit = span.fields["amount"], span.fields["unit"]
    pattern, gender = unit_reading(request, unit, plural_category(request, written_amount(amount)))
    gender = gender or request.data["unit_genders"].get(unit.split("/")[0])
    if amount["fraction"]:
        words = SPELLER.decimal(amount["integer"], amount["fraction"], Features(), request)
        if gender != M.value and gendered(SPELLER.cardinal(amount["integer"] or "0", Features(), request)):
            raise DeclinedReading(f"no feminine decimal {words!r}")
    else:
        words = counted(amount["integer"] or "0", gender, request)
    words = signed(words, amount["sign"], request)
    if pattern.startswith("{0} "):
        return before_noun(words, pattern[4:])
    return pattern.replace("{0}", words)


def speak_money(span: Span, context: SpanContext) -> str:
    """The amount and the currency name in the plural category of the amount: "quince euros", "un euro". A scale
    word comes between them, with de: "dous millóns de euros". Two non-zero decimals after a whole part of one or
    more are the minor unit, after `con`, when the currency names one: "trescentos dezaseis euros con setenta e
    dous céntimos" (Xunta SXPL note 42 attests «e» and «con»; in CORGA, amounts in number words have «con» in 4 sources and «e» in 1; with digits, 5 and 2). Any other decimals stay as written."""
    request, fields = context.request, span.fields
    amount = fields["amount"]
    currency = currency_table(request)[fields["currency"]]
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if fraction:
        if len(fraction) != 2 or fraction == "00" or fields["scale"] or int(integer) == 0 or "minor" not in currency:
            raise DeclinedReading("no source gives the reading of these decimals")
        gender = request.data["currency_genders"].get(fields["currency"])
        major = before_noun(counted(integer, gender, request),
                            currency_name(currency, plural_category(request, integer)))
        cents = str(int(fraction))
        minor = before_noun(counted(cents, M.value, request),
                            currency_name(currency["minor"], plural_category(request, cents)))
        return signed(f"{major} con {minor}", amount["sign"], request)
    if fields["scale"]:
        scale = request.data["scales"][fields["scale"]]
        words = f"{SPELLER.cardinal(integer, Features(), request)} {scale} de {currency_name(currency, 'other')}"
    else:
        gender = request.data["currency_genders"].get(fields["currency"])
        name = currency_name(currency, plural_category(request, integer))
        words = before_noun(counted(integer, gender, request), name)
    return signed(words, amount["sign"], request)


KEPT_MEASURE_DATA = FrozenMap({**{key: DATA[key] for key in ("number_marks", "dimension_marks", "symbols")},
                               "units": written_shapes()["units"]})
"""The tables of `KeptMeasure`: the number marks of the file and the unit symbols of a tag with no file."""


@dataclass(frozen=True)
class KeptMeasure:
    """A number and a unit symbol that every language writes the same way, which CLDR 49 `gl` does not hold, as
    `5000 mAh`, stays as written, as on a tag with no file (design section 6.1)."""
    name: str = "kept_measure"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        kept = Request(request.tag, Variety(request.variety.tag), replace(request.language, data=KEPT_MEASURE_DATA),
                       request.params)
        for span in SHARED["measure"].find(text, tokens, kept):
            yield replace(span, keep=True)


_GAP = "[ \u00a0\u202f]"
KEPT_SPACE_GROUPS = SpaceGroups(pattern=re.compile(
    f"(?<![0-9]{_GAP})(?<![0-9+])"
    f"(?:(?:\\+|00)[0-9]{{1,3}}(?:{_GAP}[0-9]{{2,3}})+(?![0-9])"
    f"|(?:[0-9]{{2}}{_GAP})?(?:[0-9]{{3}}|\\([0-9]{{3}}\\))(?:{_GAP}[0-9]{{3}}){{2}}(?!{_GAP}?[0-9]|,[0-9])"
    f"|(?:[0-9]{{1,3}}(?:{_GAP}[0-9]{{3}})+|[0-9]+),[0-9]{{3}}(?:{_GAP}[0-9]{{3}})*{_GAP}[0-9]{{1,3}}(?![0-9])"
    f"|[0-9]+\\.[0-9]{{3}}(?:{_GAP}[0-9]{{3}})*{_GAP}[0-9]{{1,2}}(?![0-9])"
    f"|[0-9]{{3}}(?:{_GAP}[0-9]{{2}})+(?![0-9]))"))
"""The space-grouped runs that stay as written: digit groups after a country code, three groups of three digits, the
shape of a telephone number in Spain, with a two-digit group or brackets before it, a fraction in groups after the
decimal comma, a run with a full stop whose last group is short, and three digits before groups of two digits
(module docstring)."""


@dataclass(frozen=True)
class KeptGrouped:
    """A whole number with a group mark before a lowercase word with no gender (`gender_of`) stays as written when its
    words change in the feminine. A number with no group mark reads as on a tag with no file."""
    name: str = "kept_grouped"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        groups = request.data["number_marks"]["Latn"][0]["group"]
        for number in numbers_in(text, request):
            if number.fraction is not None or not any(mark in text[number.start:number.end] for mark in groups) \
                    or not (text.startswith(" ", number.end) and text[number.end + 1:number.end + 2].islower()):
                continue
            noun = re.match("[^ ,.;:!?]*", text[number.end + 1:]).group()
            if gender_of(noun, request) is not None:
                continue
            try:
                words = SPELLER.cardinal(number.integer, Features(), request)
            except DeclinedReading:
                continue
            if gendered(words):
                yield Span(number.start, number.end, Form.CARDINAL,
                           FrozenMap({"digits": number.integer, "sign": number.sign, "lead": "", "prefix": "",
                                      "suffix": "", "script": number.script}), recognizer=self.name, keep=True)


def ordinal_marks(text: str, request: Request) -> Iterator[tuple[object, str, bool]]:
    """Each whole number with an ordinal mark of `ordinal_marks`, its mark, and whether it reads. A bare `º` is
    also the degree sign and never reads; a number with group marks takes no ordinal."""
    marks = request.data["ordinal_marks"]
    for number in numbers_in(text, request):
        mark = next((mark for mark in marks if text.startswith(mark, number.end)), None)
        if mark is None or number.fraction is not None:
            continue
        reads = mark != "º" and not number.sign and text[number.start:number.end].isdigit()
        yield number, mark, reads


@dataclass(frozen=True)
class Ordinal:
    """An ordinal in figures that reads, as `1.º` or `11ª`. The mark gives the gender."""
    name: str = "ordinal"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number, mark, reads in ordinal_marks(text, request):
            if reads:
                yield Span(number.start, number.end + len(mark), Form.ORDINAL,
                           FrozenMap({"digits": number.integer, "marker": mark, "prefix": "", "suffix": "",
                                      "script": number.script}), recognizer=self.name)


@dataclass(frozen=True)
class KeptOrdinal:
    """A number and an ordinal mark that does not read, as `30º.` or `2.000º`, stays as written."""
    name: str = "kept_ordinal"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number, mark, reads in ordinal_marks(text, request):
            if not reads:
                yield Span(number.start, number.end + len(mark), Form.CARDINAL,
                           FrozenMap({"digits": number.integer, "sign": number.sign, "lead": "", "prefix": "",
                                      "suffix": "", "script": number.script}), recognizer=self.name, keep=True)


def speak_ordinal(span: Span, context: SpanContext) -> str:
    gender = GrammaticalGender(context.request.data["ordinal_marks"][span.fields["marker"]])
    return SPELLER.ordinal(span.fields["digits"], Features(gender=gender), context.request)


@dataclass(frozen=True)
class KeptDate:
    """A numeric date such as `12/03/2024`, kept as written: the file reads no date, so the span keeps its digits
    from the cardinal recognizer, as the core language does (design section 6.1)."""
    name: str = "kept_date"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in SHARED["date_numeric"].find(text, tokens, request):
            written = text[span.start:span.end]
            yield Span(span.start, span.end, Form.CARDINAL,
                       FrozenMap({"digits": re.sub("[^0-9]", "", fold_digits(written)), "sign": "", "lead": "",
                                  "prefix": "", "suffix": "", "script": digit_script(written)}),
                       recognizer=self.name, keep=True)


LANGUAGE = LanguageSpec(
    code="gl",
    serves=(),
    cldr_aliases=(),
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], KEPT_SPACE_GROUPS, KeptDate(), Ordinal(), KeptOrdinal(), Money(scale_before_symbol=True),
                 SHARED["kept_money"], SHARED["percent"], SHARED["measure"], KeptMeasure(), SHARED["fraction"],
                 SHARED["abbreviation"], SHARED["decimal"], KeptGrouped(), SHARED["cardinal"],
                 SHARED["emoji"], SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.MONEY: speak_money, Form.PERCENT: speak_percent,
        Form.MEASURE: speak_measure, Form.FRACTION: speak_fraction, Form.ABBREVIATION: speak_abbreviation,
        Form.DECIMAL: speak_decimal, Form.CARDINAL: speak_cardinal, Form.ORDINAL: speak_ordinal, Form.DATE: speak_cldr_date,
        Form.SYMBOL: speak_symbol, Form.EMOJI: speak_emoji,
    },
    writers=("numtag",),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER},
    genders=frozenset({M, F}),
    default_gender=M,
    animacies=frozenset(),
    noun_classes=frozenset(),
    numeral_systems=frozenset(),
    context_words=True,
    options={"default_gender": frozenset({"masculine", "feminine"})},
    not_applicable=frozenset(OPTIONS) - {"default_gender"},
)
