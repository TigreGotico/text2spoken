"""Catalan: ca-ES, the default variety, ca-AD and ca-ES-valencia.

The sources are the Ortografia catalana of the Institut d'Estudis Catalans (OIEC, 2017), the Diccionari normatiu
valencià of the Acadèmia Valenciana de la Llengua (DNV), the guide "Abreviacions" of the Generalitat de Catalunya
(Criteris lingüístics 28, third edition, 2021), which the Optimot service publishes, and CLDR 49.

Cardinals come from numtag (design.md#design-5-4). It writes the masculine and the feminine words. The masculine words
follow the rule of OIEC section 4.3.2.2a: a hyphen joins "entre desena i unitat, i entre unitat i els mots cents,
centes", as in "vint-i-dos, quaranta-tres, noranta-u, dues-centes, tres-cents, nou-cents setanta-set". Of the words of
a number, only un, dos and the hundreds take the feminine: DNV "un -a", DNV "dos (o dos dues)", and OIEC "dues-centes"
and DNV "dos-cents dos-centes (o dos-cents dues-centes)". numtag writes "una" and "dues", also at the end of a
compound, as "vint-i-una", and "-centes" for a hundred, with "dues" for dos. It also writes the feminine before "mil",
as "dues mil", but no source of the file gives that form, so a feminine number before "mil" stays as written.
`feminine` takes the masculine words that numtag writes and gives the words that change in the feminine; the file uses
it only to find out whether a number changes in the feminine and whether the number stands before "mil". A number
before a scale noun takes no other rule: DNV "milió", "m. Mil milers, 1.000.000. Un milió de persones". A number with
no un, dos or -cents word reads as numtag writes it, as "vint" for 20.

A number alone reads in the masculine, or in the feminine when the caller gives `default_gender` feminine. A number
before a noun agrees with the noun: GIEC section 17.2.1.1, quadre 17.1, "1 un una", "2 dos dues", "200 dos-cents
dues-centes". `noun_gender` gives the gender of a noun and its plural, from DIEC2 of the IEC: "casa f.", "problema m.".
Another singular noun in -a is feminine (`gender_suffixes`): GIEC section 7.2.1.2 names "una classe majoritària, amb
la marca flexiva ‑a" of the feminine, and section 7.2.1.1 a minor class of the masculine "amb la marca ‑a
(esdevinguda ‑e‑ en el plural)", which the table lists. A noun of `common_gender_nouns` is "m. i f." in DIEC2, as "poeta" and the nouns in -ista "artista", "periodista", "dentista", "turista",
"taxista", "ciclista", "pianista" and "especialista", so it gives no gender
and the number reads as with no noun. A plural in -es is also the plural of a masculine noun with
"la vocal de suport ‑e" (section 7.2.1.1), so only the table gives the gender of a plural. A word of `function_words`
is no noun. A number with the group mark before a noun of unknown gender, as `2.000 llibres`, stays as written
(`KeptGrouped`) when its words change in the feminine.

A decimal reads the whole part through the cardinal speller, then "coma", then each digit of the decimal part, by the
CLDR RBNF `ca` rule `x.x: ←← coma →→` of `spellout-numbering`, so the zero of `2,50` stays. The digit 1 reads "u", the
`1: u` rule of the same rule set and the name of the number in DNV "dos", "U més u, 2". The decimal mark is the comma
(DNV "coma": "Signe gràfic (,) que s'usa per a separar la part decimal de la part entera en una fracció decimal"), and
the group mark is the full stop (DNV "milió": "1.000.000"; CLDR 49 number symbols of `ca`). A number with spaces
between its groups of three digits, as `1 000 000`, stays as written (the core `space_groups`). A minus sign reads
"menys": DNV "menys", "Signe de la subtracció i dels nombres negatius (-)".

An ordinal is written as the number and "l'última lletra del mot desplegat" ("Abreviacions", 8, Numerals ordinals):
"1r 1a 2n 2a 3r 3a 4t 4a 5è 5a", "primer primera segon segona tercer tercera quart quarta cinquè cinquena". CLDR RBNF
`ca` writes the same marks in `digits-ordinal-masculine`. So a number and a letter of `ordinal_marks` reads as an
ordinal when the letter is the last letter of the ordinal word, and `a` gives the feminine. The words come from
the numtag writer. They follow OIEC section 4.3.2.2a, "vint-i-dosè, quaranta-tresè, noranta-unè", and section
3.1.2.1a, "els numerals ordinals (cinquè, sisè, setè, vuitè, novè, dissetè)". A plural ordinal, as
`1rs` and `5ns` ("Quan els ordinals van en plural"), stays as written: the file reads no plural ordinal.

A fraction is a cardinal and the name of the part, from the numtag writer. GIEC section 17.2.2: "La forma de la
majoria dels quantificadors fraccionaris coincideix amb la dels numerals ordinals", "Amb tot, tenen formes particulars
els numerals fraccionaris mig, meitat i terç", so 4/5 reads "quatre cinquens", and section 17.2.5: "En general, són
preferibles els ordinals en ‑er/‑er(a) i en ‑è/‑en(a) a les formes simples corresponents", so not "quints". "mig" agrees with its noun (DNV "mig mitja": "Mitja hora"), so
1/2 before a word stays as written, and so does 1/2 with another numerator. Another fraction reads before "de" and
its forms of `of_words`, as `3/4 de la població`, or with no word after it. Before another word, or after a word of
`date_words`, the slash may write a date of the CLDR 49 `ca` short date pattern `d/M/yy`, as in `el 3/4`, so the
fraction stays as written. A mixed number stays as written.

A percentage is the number and "per cent": DNV "cent", "per cent loc. adv. Per cada cent, una quantitat establida. El
quaranta per cent de la població activa". "Abreviacions" writes the sign after a space, "del 25 %".

Units come from CLDR 49 (`cldr-units-full`, the `long` patterns of the variety), with the gender of the unit:
"Abreviacions", Símbols, reads "15 m2" as "quinze metres quadrats", "1 cm" as "un centímetre" and "95 m" as
"noranta-cinc metres". CLDR gives `duration-hour` the feminine, so `2 h` reads "dues hores". A unit with no CLDR
gender, such as `mass-ton`, reads only an amount whose words are the same in both genders. `unit_symbols` names the
symbols made only of letters that read as units. A measure with a dimension mark and no spaces, as `3x4 m`, stays as
written. CLDR 49 `ca` gives `m` no unit, because the symbol is both the month and the metre, and it names the millimetre
"mil·límetres" and the millilitre "mil·lilitres", which the core does not read. So `m`, `mm` and `ml` are not in
`unit_symbols`. `KeptMeasure` keeps a number before `mm` and `ml` as written, as `35 mm`: the number alone would read
in the masculine before a unit that may be feminine. No shared unit shape holds `m`, so a number before it reads as a
cardinal and the symbol stays: `Fa 3 m.` reads "Fa tres m.", and `Té 3 × 4 m.` reads "Té tres × quatre m.".

Currency names come from CLDR 49 (`cldr-numbers-full`, `currencies.json` of the variety): `15 €` reads "quinze
euros". CLDR gives a currency no gender, so `currency_genders` gives the gender of the euro (DNV "euro", "m. [...]
[símbol € ]") and of the dollar (DNV "dòlar", "m."). Another currency, such as the pound, reads only an amount whose
words are the same in both genders. `$` reads "dòlar": DNV "dòlar", "Unitat monetària dels Estats Units, del Canadà,
d'Austràlia i d'altres països". Two decimals of the euro read as cèntims after "amb", GIEC section 17.2.1.2:
"trenta-set euros amb cinc cèntims (37,05 €)"; below one euro only the cèntims read, "cinquanta-cinc cèntims (0,55 €
= 55 ȼ)". Other decimals stay as written. A scale word after the amount, or the scale noun of a number in digits, takes "de" before the
currency name: "Abreviacions" reads "costa 20 MEUR (o M€)" as "costa 20 milions d'euros". The preposition takes the
form d' before a vowel, "precedida o no de h", but not before i or u "amb valor semivocàlic" (OIEC sections 4.1.1 and
4.1.2d). A unit name takes "de" after a scale noun in the same way, and so does any other noun (`ScaleNoun`).

A character that no other form claims reads by its CLDR 49 annotation name of the variety. `symbol_names` replaces
the CLDR name "secció" of `§` with the name that "Abreviacions" gives in its section on symbols: "§ & paràgraf i",
"vegeu el § 4.1". The doubled sign `§§` reads "paràgrafs", the plural. The OIEC writes it before more than one
section number, in section 2.1.3.1: "nyora, senyal, lluny (§§ 2.5.1 i 2.8.1)". "Abreviacions", 4, Plural, reads a
doubled abbreviation as the plural of its word, and asks writers not to double it: "Cal evitar les reduplicacions",
"23 pàg. * 23 pp. 23 pàgines". A symbol takes no plural ending, but its word does: "Els símbols no admeten morfema
de plural, encara que allò que abreugen o representen (paraules, sintagmes, valors) sigui un plural", "145 cm cent
quaranta-cinc centímetres" ("Abreviacions", Símbols). The noun is masculine (DNV "paràgraf", "m."), and its plural
takes -s, OIEC section 2.6.3.1: "S’escriu s en les terminacions de plural (arbres, diners, alegres, sàvies)".

The titles and abbreviations come from the list of "Abreviacions": "doctor Dr.", "doctora Dra.", "senyor Sr.",
"senyora Sra.", "mossèn Mn.", "etcètera etc.", "per exemple p. e., p. ex., v. gr.", "aproximadament aprox.", and,
before a number, "número n., núm.", "pàgina p., pàg.", "article art.", "capítol cap." and "volum vol.". A title reads
in lowercase, as DNV "senyor" writes it: "La senyora Fuster els rebrà de seguida". "prof." abbreviates "professor/a",
so it stays as written: the file does not know the gender.

A clock time with `:` or `.` reads after "les" in the quarter system of the IEC, "Les notacions horàries", which
counts a quarter toward the next hour: "són les vuit i cinc" (20.05), "són dos quarts de nou" (20.30), "un quart de
sis del matí" (5.15). A numeric date stays as written: chronologia has no Catalan `spoken_*` reading. A
say-as `date` reads the CLDR 49 `ca` long date pattern `d MMMM 'del' y`, as on a tag with no file
(design.md#design-17-5).

A day or a year of a date is a cardinal that shows order, so it takes u and not un, and never the feminine: CPNL,
"6. Els numerals" (https://www.cpnl.cat/gramatica/24/6-els-numerals), "Quan fem servir els cardinals per indicar l’ordre, no
prenen mai la forma femenina i diem u i no un", "Comencen l’u de juny", "Va arribar el dia vint-i-u". Its table names
31 "trenta-u". IEC, Manual d'estil, chapter XII, section 2.2.1.3: "quan emprem aquest numeral amb valor ordinal pren
també aquesta forma", u; section 4.2.1 a) lists "Els dies i els anys en les datacions" as order numbers. No source
writes such a year in words, so "dos mil u" is the rule applied. AVL, Gramàtica normativa valenciana, gives the same
form: "El numeral funciona com un ordinal (v. § 18.4.2.d): la pàgina u, els capítols u i el dos, l’u de gener".

The DNV gives the Valencian forms first and the forms of the OIEC as variants: "cinqué -ena (o cinquè)", "vuit",
"adj. i m. i f. Huit", and "disset", "adj. i m. Dèsset". numtag writes the Valencian forms for ca-ES-valencia ("huit",
"dèsset", "cinqué") and the forms of the OIEC for the other varieties ("vuit", "disset", "cinquè").
"""
from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache

from text2spoken.core.currencies import currency_name, currency_table
from text2spoken.core.language import LanguageSpec, Request, Variety, plural_category
from text2spoken.core.numbers import Number, written_amount
from text2spoken.core.recognizers import (SHARED, Money, OrdinalMark, OrdinalStop, numbers_in, check_sign, signed,
                                          speak_abbreviation, speak_cardinal as core_speak_cardinal, speak_cldr_date,
                                          speak_decimal as core_speak_decimal, speak_lexicon,
                                          speak_percent as core_speak_percent, written_shapes)
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core.spellers import NumtagSpeller, bounded_integer, scale_words, spell_digits
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.times import twelve_hour
from text2spoken.core.tokens import Token, digit_script, fold_digits, is_word_char
from text2spoken.core.units import unit_reading
from text2spoken.errors import DeclinedReading
from text2spoken.params import OPTIONS, FrozenMap, Form, GrammaticalGender, freeze

M, F = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE

DATA = freeze({
    "number_marks": {"Latn": [{"decimal": ",", "group": "."}]},
    "sign_words": {"-": "menys"},
    "digit_words": ["zero", "u", "dos", "tres", "quatre", "cinc", "sis", "set", "vuit", "nou"],
    "decimal_word": "coma",
    "leads": {},
    "ordinal_marks": {"r": "masculine", "n": "masculine", "t": "masculine", "è": "masculine", "a": "feminine"},
    "of_words": ["de", "del", "dels"],
    "date_words": ["el", "l'", "l’", "del", "al", "pel", "dia"],
    "percent": {"signs": ["%"], "position": "after", "word": "per cent"},
    "clock_marks": [{"mark": ":", "seconds": False, "needs": "evidence"},
                    {"mark": ".", "seconds": False, "needs": "evidence"}],
    "time_words": ["les"],
    "time_vetoes": ["km", "m", "cm", "kg", "g", "l", "min", "€", "$", "£", "%", "metres", "metre", "quilòmetres",
                    "euros", "euro", "dòlars", "cèntims", "per"],
    "minute_phrases": {"15": "un quart", "30": "dos quarts", "45": "tres quarts"},
    "currency_symbols": ["EUR", "USD"],
    "currencies": {"USD": {"symbols": ["$"], "one": "dòlar", "other": "dòlars"},
                   "EUR": {"minor": {"one": "cèntim", "other": "cèntims"}}},
    "currency_genders": {"EUR": "masculine", "USD": "masculine"},
    "scales": {"milió": "milió", "milions": "milions", "miliard": "miliard", "miliards": "miliards"},
    "unit_symbols": ["kg", "g", "km", "cm", "l", "h", "min"],
    "dimension_marks": ["x", "×"],
    "titles": {"Sr.": "senyor", "Sra.": "senyora", "Dr.": "doctor", "Dra.": "doctora", "Mn.": "mossèn"},
    "abbreviations": {"etc.": "etcètera", "p. ex.": "per exemple", "aprox.": "aproximadament", "§§": "paràgrafs"},
    "sentence_final": ["etc."],
    "number_abbreviations": {"núm.": "número", "pàg.": "pàgina", "art.": "article", "cap.": "capítol",
                             "vol.": "volum"},
    "symbols": {"%": "percent", "€": "money", "$": "money", "£": "money", "¥": "money", "°": "measure",
                "×": "measure"},
    "symbol_names": {"§": "paràgraf"},
    "operators": {},
    "function_words": ["a", "de", "en", "amb", "per", "sense", "sobre", "sota", "contra", "cap", "fins", "entre",
                       "després", "abans", "es", "ens", "us",
                       "i", "o", "ni", "que", "però", "la", "les", "el", "els", "una", "unes", "uns", "ja", "ara",
                       "encara", "fora", "gairebé", "cada", "més", "menys", "molt", "massa", "prou", "sí", "no",
                       "és", "són", "era", "eren", "fou", "foren", "serà", "seran", "ha", "han", "hi"],
    "noun_gender": {"problema": "masculine", "problemes": "masculine", "tema": "masculine", "temes": "masculine",
                    "programa": "masculine", "programes": "masculine", "dia": "masculine", "dies": "masculine",
                    "mapa": "masculine", "mapes": "masculine", "idioma": "masculine", "idiomes": "masculine",
                    "clima": "masculine", "climes": "masculine", "sistema": "masculine", "sistemes": "masculine",
                    "planeta": "masculine", "planetes": "masculine", "poema": "masculine", "poemes": "masculine",
                    "esquema": "masculine", "esquemes": "masculine", "dilema": "masculine", "dilemes": "masculine",
                    "drama": "masculine", "drames": "masculine", "diagrama": "masculine",
                    "diagrames": "masculine", "telegrama": "masculine", "telegrames": "masculine",
                    "pijama": "masculine", "pijames": "masculine", "pa": "masculine", "pans": "masculine",
                    "cinema": "masculine", "cinemes": "masculine", "fantasma": "masculine",
                    "fantasmes": "masculine", "enigma": "masculine", "enigmes": "masculine",
                    "panorama": "masculine", "panorames": "masculine", "carisma": "masculine",
                    "carismes": "masculine", "trauma": "masculine", "traumes": "masculine",
                    "cases": "feminine", "persones": "feminine", "pàgines": "feminine", "setmanes": "feminine",
                    "vegades": "feminine", "dones": "feminine", "coses": "feminine", "cartes": "feminine",
                    "paraules": "feminine", "taules": "feminine", "llengües": "feminine", "pessetes": "feminine",
                    "escoles": "feminine", "hores": "feminine", "mà": "feminine", "mans": "feminine",
                    "nit": "feminine", "nits": "feminine", "classe": "feminine", "classes": "feminine",
                    "llei": "feminine", "lleis": "feminine", "flor": "feminine", "flors": "feminine",
                    "imatge": "feminine", "imatges": "feminine", "font": "feminine", "fonts": "feminine",
                    "mare": "feminine", "mares": "feminine", "ciutat": "feminine", "ciutats": "feminine",
                    "cadires": "feminine", "cosines": "feminine", "noies": "feminine", "nenes": "feminine",
                    "ampolles": "feminine", "peces": "feminine", "unitat": "feminine", "unitats": "feminine",
                    "portes": "feminine", "finestres": "feminine", "habitació": "feminine",
                    "habitacions": "feminine", "idees": "feminine", "preguntes": "feminine",
                    "respostes": "feminine", "caixes": "feminine", "entrades": "feminine", "places": "feminine",
                    "cançó": "feminine", "cançons": "feminine", "lliures": "feminine", "tones": "feminine",
                    "hectàrees": "feminine"},
    "gender_suffixes": {"a": "feminine"},
    "common_gender_nouns": ["poeta", "poetes", "profeta", "profetes", "pirata", "pirates", "artista", "artistes",
                            "periodista", "periodistes", "dentista", "dentistes", "turista", "turistes",
                            "taxista", "taxistes", "ciclista", "ciclistes", "pianista", "pianistes",
                            "especialista", "especialistes"],
})

VARIETIES = (
    Variety("ca-ES"),
    Variety("ca-AD"),
    Variety("ca-ES-valencia", freeze({"ordinal_marks": {"r": "masculine", "n": "masculine", "t": "masculine",
                                                         "è": "masculine", "é": "masculine", "a": "feminine"}})),
)


FEMININE_ENDS = {"un": "una", "dos": "dues"}
"""The words of a number that take the feminine, also at the end of a compound: DNV "un -a", "dos (o dos dues)"."""

OPEN_E = {"è": "é"}
"""The central mark of an ordinal in -è also marks the Valencian -é: AVL, Diccionari normatiu valencià, «cinqué»:
"cinqué -ena (o cinquè)", so `5è` reads "cinqué" in ca-ES-valencia."""

ELIDING = "aeiouàèéíòóú"
SEMIVOWELS = "iu"


class CatalanSpeller:
    """numtag cardinals, ordinals and fractions. Decimals read the digits of the decimal part one by one."""

    def __init__(self):
        self.numtag = NumtagSpeller({M: "masculine", F: "feminine"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self.numtag.cardinal(digits, features, request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return self.numtag.ordinal(digits, Features(gender=features.gender or M), request)

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        whole = self.cardinal(integer or "0", features, request)
        return f"{whole} {request.data['decimal_word']} {spell_digits(fraction, request)}"

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        if bounded_integer(denominator) == 2 and bounded_integer(numerator) != 1:
            raise DeclinedReading("no source gives the plural of mig")
        return self.numtag.fraction(numerator, denominator, Features(), request)


SPELLER = CatalanSpeller()


def feminine(masculine: str) -> str | None:
    """The feminine of the words of a cardinal: un and dos become una and dues, also at the end of a compound, and a
    word in -cents becomes -centes, with dues for dos. None when such a word stands before "mil", for which the file
    has no source. A word before a scale noun stays masculine, because it counts the noun: "dos milions"."""
    words = masculine.split()
    out = []
    for index, word in enumerate(words):
        head, mark, last = word.rpartition("-")
        if last in FEMININE_ENDS:
            changed = head + mark + FEMININE_ENDS[last]
        elif last == "cents" and mark:
            changed = FEMININE_ENDS.get(head, head) + "-centes"
        else:
            changed = word
        following = words[index + 1] if index + 1 < len(words) else ""
        if changed != word and following in scale_words(SPELLER, "ca-ES"):
            changed = word
        elif changed != word and following == "mil":
            return None
        out.append(changed)
    return " ".join(out)


def gendered(words: str) -> bool:
    """Whether the words of a cardinal change in the feminine, or have no feminine that the file gives."""
    return feminine(words) != words


def of(noun: str) -> str:
    """The preposition de and the noun: d' before a vowel, also after h, but not before i or u and a vowel."""
    letters = noun[1:] if noun[:1] == "h" else noun
    semivowel = letters[:1] in SEMIVOWELS and letters[1:2] in ELIDING
    return f"d'{noun}" if letters[:1] in ELIDING and not semivowel else f"de {noun}"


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
    """The number words and the noun, with de after a scale noun: "tres milions de quilòmetres"."""
    return f"{words} {of(noun)}" if words.split()[-1] in scale_words(SPELLER, "ca-ES") else f"{words} {noun}"


def speak_decimal(span: Span, context: SpanContext) -> str:
    check_sign(span.fields["sign"], context.request)
    return core_speak_decimal(span, context)


def speak_percent(span: Span, context: SpanContext) -> str:
    check_sign(span.fields["amount"]["sign"], context.request)
    return core_speak_percent(span, context)


def noun_gender(word: str, data: FrozenMap) -> GrammaticalGender | None:
    """The gender of a noun from the `noun_gender` table, else from the endings of `gender_suffixes`."""
    lower = word.lower()
    if lower in data["common_gender_nouns"]:
        return None
    if lower in data["noun_gender"]:
        return GrammaticalGender(data["noun_gender"][lower])
    for suffix in sorted(data["gender_suffixes"], key=len, reverse=True):
        if lower.endswith(suffix):
            return GrammaticalGender(data["gender_suffixes"][suffix])
    return None


def counted_gender(digits: str, after: str, data: FrozenMap) -> GrammaticalGender | None:
    """The gender of the noun that a number counts: a lowercase word that is no word of `function_words`, and for a
    number other than 1 a plural in -s."""
    if not (after[:1].islower() and after.isalpha()) or after in data["function_words"]:
        return None
    if bounded_integer(digits) != 1 and not after.endswith("s"):
        return None
    return noun_gender(after, data)


def order_words(words: str) -> str:
    """The words of a cardinal that shows order, as a day or a year: "u", "vint-i-u", "dos mil u"."""
    return words[:-1] if words.endswith("un") else words


def speak_date(span: Span, context: SpanContext) -> str:
    """The CLDR long date, which starts with the day and ends with the year, each with `order_words`."""
    day = SPELLER.cardinal(str(span.fields["day"]), Features(), context.request)
    return order_words(day) + order_words(speak_cldr_date(span, context).removeprefix(day))


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A number of `DateNumber` by `order_words`. Another cardinal in the gender of the noun after it, else of
    `default_gender`, through the core verbalizer for the masculine. A feminine number before "mil" stays as
    written."""
    fields, request = span.fields, context.request
    digits = fields["digits"]
    if span.recognizer == ScaleNoun.name:
        words = signed(SPELLER.cardinal(digits, Features(), request), fields["sign"], request)
        return f"{words} {of(fields['suffix'])[:-len(fields['suffix'])]}"
    if fields["lead"] or (len(digits) > 1 and digits[0] == "0"):
        return core_speak_cardinal(span, context)
    if span.recognizer == DateNumber.name:
        return order_words(SPELLER.cardinal(digits, Features(), request))
    gender = counted_gender(digits, context.after[0] if context.after else "", request.data) \
        or request.params.default_gender.get(LANGUAGE.code)
    if gender != F:
        return core_speak_cardinal(span, context)
    if feminine(SPELLER.cardinal(digits, Features(), request)) is None:
        raise DeclinedReading("no source gives the feminine before mil")
    return signed(SPELLER.cardinal(digits, Features(gender=F), request), fields["sign"], request)


def speak_ordinal(span: Span, context: SpanContext) -> str:
    """An ordinal of `Ordinal`. A number with a full stop and a letter, as `2.a`, comes from `OrdinalStop` and stays
    as written: in plain text the letter is not raised, as "Abreviacions" writes it."""
    marks = context.request.data["ordinal_marks"]
    if span.fields["marker"] not in marks:
        raise DeclinedReading(f"{span.fields['marker']!r} is no ordinal mark of the file")
    gender = GrammaticalGender(marks[span.fields["marker"]])
    return SPELLER.ordinal(span.fields["digits"], Features(gender=gender), context.request)


def speak_fraction(span: Span, context: SpanContext) -> str:
    """A fraction with no word after it, or before a word of `of_words` or "d'". 1/2 reads only with no word after
    it. After a word of `date_words` the slash may write a date, and before another word the noun may need another
    form, so the fraction stays as written. A mixed number stays as written."""
    fields, request = span.fields, context.request
    if fields["whole"]:
        raise DeclinedReading("no source gives the reading of a mixed number")
    if context.before and context.before[-1].lower() in request.data["date_words"]:
        raise DeclinedReading(f"a fraction after {context.before[-1]!r} may be a date")
    after = context.after[0] if context.after else ""
    if after[:1].isalpha():
        half = bounded_integer(fields["denominator"]) == 2
        if half or not (after in request.data["of_words"] or after.startswith(("d'", "d’"))):
            raise DeclinedReading(f"a fraction before {after!r}")
    words = SPELLER.fraction(fields["numerator"], fields["denominator"], Features(), request)
    return signed(words, fields["sign"], request)


def speak_measure(span: Span, context: SpanContext) -> str:
    """The amount and the CLDR unit name, the amount in the gender of the unit."""
    request = context.request
    if span.fields["relation"]:
        raise DeclinedReading("no source gives the Catalan word for a dimension mark")
    amount = span.fields["amount"]
    pattern, gender = unit_reading(request, span.fields["unit"], plural_category(request, written_amount(amount)))
    if amount["fraction"]:
        words = SPELLER.decimal(amount["integer"], amount["fraction"], Features(), request)
        if gender != M.value and gendered(words.split(f" {request.data['decimal_word']} ")[0]):
            raise DeclinedReading(f"no feminine decimal {words!r}")
    else:
        words = counted(amount["integer"] or "0", gender, request)
    words = signed(words, amount["sign"], request)
    if pattern.startswith("{0} "):
        return before_noun(words, pattern[4:])
    return pattern.replace("{0}", words)


def speak_money(span: Span, context: SpanContext) -> str:
    """The amount and the currency name in the plural category of the amount: "quinze euros", "un euro". A scale
    word comes between them, with de: "dos milions d'euros". Two decimals read as the minor unit after amb, and
    an amount below one reads the minor unit only (GIEC section 17.2.1.2): "trenta-set euros amb cinc cèntims"
    (37,05 €), "cinquanta-cinc cèntims" (0,55 €). Other decimals stay as written."""
    request, fields = context.request, span.fields
    amount = fields["amount"]
    currency = currency_table(request)[fields["currency"]]
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if fraction and (fields["scale"] or len(fraction) != 2 or "minor" not in currency):
        raise DeclinedReading("no source gives the reading of these decimals")
    if fields["scale"]:
        scale = request.data["scales"][fields["scale"]]
        words = f"{SPELLER.cardinal(integer, Features(), request)} {scale} {of(currency_name(currency, 'other'))}"
        return signed(words, amount["sign"], request)
    gender = request.data["currency_genders"].get(fields["currency"])
    words = before_noun(counted(integer, gender, request), currency_name(currency, plural_category(request, integer)))
    if fraction and int(fraction):
        cents = str(int(fraction))
        minor = f"{counted(cents, M.value, request)} {currency['minor'][plural_category(request, cents)]}"
        words = minor if bounded_integer(integer) == 0 else f"{words} amb {minor}"
    return signed(words, amount["sign"], request)


@dataclass(frozen=True)
class Clock:
    """The shared clock recognizer after "les". A quarter of the hour takes a lowercase "les" into its span, because
    the quarter names the next hour with no article: "a les 5.15" reads "a un quart de sis". After "Les" the
    quarter reads as minutes, so that the sentence keeps its capital. One quarter is singular, so "són" before it
    reads "és": IEC, Taula 2, "és un quart de nou del vespre". The symbol h right after the time does not read:
    "les 5.15 h són un quart de sis del matí". A unit or a currency after the number is no time (`time_vetoes`)."""
    name: str = "time_clock"
    form: Form = Form.TIME

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        phrases = request.data["minute_phrases"]
        vetoes = request.data["time_vetoes"]
        for span in SHARED["time_clock"].find(text, tokens, request):
            start, end, prefix = span.start, span.end, ""
            after = text[end:].split(maxsplit=1)
            if after and after[0].rstrip(".,;:") in vetoes:
                continue
            if text.startswith(" h", end) and not (end + 2 < len(text) and is_word_char(text[end + 2])):
                end += 2
            minute = str(span.fields["minute"])
            if minute in phrases and text.endswith("les ", 0, start):
                start -= 4
                verb = text[start - 4:start]
                if minute == "15" and verb in ("són ", "Són ") and (start == 4 or not is_word_char(text[start - 5])):
                    start, prefix = start - 4, "És " if verb[0] == "S" else "és "
            yield replace(span, start=start, end=end, fields=FrozenMap({**span.fields, "prefix": prefix}))


def speak_time(span: Span, context: SpanContext) -> str:
    """The quarter system of the IEC, "Les notacions horàries", section 4: a quarter counts toward the next hour,
    "són dos quarts de nou" (20.30), "un quart de sis del matí" (5.15). Other minutes read after the hour of the
    12-hour clock, "són les vuit i cinc" (20.05). The hour is feminine, as "les dues"; "la una" takes another
    article, so one o'clock with other minutes stays as written."""
    request, fields = context.request, span.fields
    hour, minute = fields["hour"], fields["minute"]
    if str(minute) in request.data["minute_phrases"] and not (context.before and context.before[-1] == "Les"):
        phrase = request.data["minute_phrases"][str(minute)]
        return f"{phrase} {of(counted(str(twelve_hour(hour + 1)), F.value, request))}"
    face = twelve_hour(hour)
    if face == 1:
        raise DeclinedReading("one o'clock takes the article la, not les")
    words = counted(str(face), F.value, request)
    return f"{words} i {SPELLER.cardinal(str(minute), Features(), request)}" if minute else words


def ordinal_claim(text: str, number: Number, mark: str, request: Request) -> tuple[int, bool]:
    """`1r`, `2n`, `4t`, `5è`, `2a`: the letter is the last letter of the ordinal word of the number, in the gender of
    the letter, and a number that the word does not end with it stays as written. A full stop after the letter is
    part of the ordinal when a lowercase word follows it: "Abreviacions", 8, "És optatiu posar punt després de la
    lletra", "1r. 1a.". At the end of a sentence one full stop ends both (section 3.2, "només s'escriu un punt"), so
    it stays."""
    try:
        word = SPELLER.ordinal(number.integer, Features(gender=GrammaticalGender(request.data["ordinal_marks"][mark])),
                               request)
    except DeclinedReading:
        word = ""
    end = number.end + 1
    if re.match(r"\.\s+[^\W\d_]", text[end:]) and text[end:].split(maxsplit=1)[1][0].islower():
        end += 1
    return end, not word.endswith(OPEN_E.get(mark, mark)) and not word.endswith(mark)


@lru_cache(maxsize=16)
def _kept_measure_language(language: LanguageSpec, data: FrozenMap) -> LanguageSpec:
    """The language with only the marks and symbols of `data` and the units of every language. One object for each
    language and data, so that a cache keyed on the language keeps one entry for it, not one for each call."""
    table = FrozenMap({**{key: data[key] for key in ("number_marks", "dimension_marks", "symbols")},
                       "units": written_shapes()["units"]})
    return replace(language, data=table)


@dataclass(frozen=True)
class KeptMeasure:
    """A number and a unit symbol that every language writes the same way, which the CLDR units of the variety do not
    read, as `35 mm`, stays as written, as on a tag with no file (design.md#design-6-1). CLDR 49 `ca` names the
    millimetre "mil·límetre", and the core reads no unit name with the middle dot."""
    name: str = "kept_measure"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        language = _kept_measure_language(request.language, request.data)
        kept = Request(request.tag, Variety(request.variety.tag), language, request.params)
        for span in SHARED["measure"].find(text, tokens, kept):
            yield replace(span, keep=True)


@dataclass(frozen=True)
class ScaleNoun:
    """A whole number whose words end in a scale noun, and the noun that it counts, as `2.000.000 cases`: GIEC
    section 17.2.1.2d puts de between the scale noun and the counted noun, "nou milions d'habitants, catorze trilions
    d'euros". The noun is a lowercase word that is no word of `function_words` or `of_words`. The forms
    of the verbs ésser and haver (DIEC2 "ésser", "haver") in `function_words` are no nouns, so `2.000.000 són
    molts` takes no de. The span holds the
    noun as its suffix, which the core joins to the spoken words, so that de takes the form d' before it."""
    name: str = "scale_noun"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for number in numbers_in(text, request):
            if number.fraction is not None or not text.startswith(" ", number.end):
                continue
            start = number.end + 1
            end = start
            while end < len(text) and text[end].isalpha():
                end += 1
            noun = text[start:end]
            if not noun[:1].islower() or noun in data["function_words"] or noun in data["of_words"] \
                    or text[end:end + 1] in ("'", "’", "-"):
                continue
            try:
                words = SPELLER.cardinal(number.integer, Features(), request)
            except DeclinedReading:
                continue
            if words.split()[-1] in scale_words(SPELLER, "ca-ES"):
                yield Span(number.start, end, Form.CARDINAL,
                           FrozenMap({"digits": number.integer, "sign": number.sign, "lead": "",
                                      "suffix": noun, "script": number.script}), recognizer=self.name)


MONTH = "(?:gener|febrer|març|abril|maig|juny|juliol|agost|setembre|octubre|novembre|desembre)"
DAY = "(?:el |l['’])?(?:3[01]|[12][0-9]|[1-9])"
BEFORE_DAY = re.compile("(?:el|del) dia $")
BEFORE_YEAR = re.compile(f"(?:l['’]any|{MONTH}(?: del?)?) $")
AFTER_DAY = re.compile(f"(?:(?:, {DAY})*,? (?:i|o|al?|fins al?) {DAY})? (?:de |d['’]){MONTH}")
"""The rest of a date after its day, with a list or a range of days: " de juny", " al 21 de juny", " i 21 de maig"."""
CLAUSE_ENDS = ".,;:!?()»”\"…–—"


def ends_with(pattern: re.Pattern, before: str) -> bool:
    """Whether the text ends with the pattern, at the start of a word."""
    found = pattern.search(before)
    return found is not None and (found.start() == 0 or not is_word_char(before[found.start() - 1]))


def names_month(after: str) -> bool:
    """Whether the text after a day goes on with `AFTER_DAY`, to the end of the name of the month."""
    found = AFTER_DAY.match(after)
    return found is not None and not is_word_char(after[found.end():found.end() + 1] or " ")


def counts(digits: str, after: str, data: FrozenMap) -> bool:
    """Whether the text after a number may name what it counts: "mil" or a plural in -s, and after 1 any word. A
    capitalized word and a word of `function_words` or `of_words` are no noun."""
    end = 1
    while after.startswith(" ") and end < len(after) and after[end].isalpha():
        end += 1
    word = after[1:end]
    if not word:
        rest = after.lstrip()
        return bool(rest) and (rest[0] not in CLAUSE_ENDS or rest[1:2].isdecimal())
    noun = word.lower()
    if word.istitle() or noun == "d" or noun in data["function_words"] or noun in data["of_words"]:
        return False
    return digits == "1" or noun == "mil" or noun.endswith("s")


@dataclass(frozen=True)
class DateNumber:
    """The cardinals that are the day or the year of a date in words. A day is 1 to 31 before de and a month, as
    `21 de juny`, also in a list or a range of days (`AFTER_DAY`), or after "el dia" or "del dia". A year is 1000 to
    2999 after "l'any", or after a month with or without de or del, as `juliol del 1991`. After "el dia", "l'any" or
    a month, a number that may count the next word (`counts`) is no date number."""
    name: str = "date_number"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in SHARED["cardinal"].find(text, tokens, request):
            digits = span.fields["digits"]
            if span.fields["sign"] or digits[0] == "0":
                continue
            value, after = bounded_integer(digits), text[span.end - len(span.fields["suffix"]):]
            start = span.start + len(span.fields["prefix"])
            before = text[max(0, start - 16):start].lower()
            if 1 <= value <= 31:
                found = names_month(after.lower()) or (ends_with(BEFORE_DAY, before)
                                                        and not counts(digits, after, request.data))
            else:
                found = (1000 <= value <= 2999 and ends_with(BEFORE_YEAR, before)
                         and not counts(digits, after, request.data))
            if found:
                yield replace(span, recognizer=self.name)


@dataclass(frozen=True)
class KeptGrouped:
    """A whole number with a group mark before a lowercase word, as in `2.000 pessetes`, stays as written when its
    words change in the feminine: the file does not know the gender of the word. A number with no group mark reads
    as on a tag with no file."""
    name: str = "kept_grouped"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        group = request.data["number_marks"]["Latn"][0]["group"]
        for number in numbers_in(text, request):
            if number.fraction is not None or group not in text[number.start:number.end] \
                    or not (text.startswith(" ", number.end) and text[number.end + 1:number.end + 2].islower()):
                continue
            after = text[number.end + 1:].split(maxsplit=1)[0].rstrip(".,;:!?")
            if counted_gender(number.integer, after, request.data) is None \
                    and gendered(SPELLER.cardinal(number.integer, Features(), request)):
                yield Span(number.start, number.end, Form.CARDINAL,
                           FrozenMap({"digits": number.integer, "sign": number.sign, "lead": "",
                                      "script": number.script}), recognizer=self.name, keep=True)


@dataclass(frozen=True)
class KeptDate:
    """A numeric date such as `12/03/2024`, kept as written: the file reads no date, so the span keeps its digits
    from the cardinal recognizer, as the core language does (design.md#design-6-1)."""
    name: str = "kept_date"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in SHARED["date_numeric"].find(text, tokens, request):
            written = text[span.start:span.end]
            yield Span(span.start, span.end, Form.CARDINAL,
                       FrozenMap({"digits": re.sub("[^0-9]", "", fold_digits(written)), "sign": "", "lead": "",
                                  "script": digit_script(written)}),
                       recognizer=self.name, keep=True)


LANGUAGE = LanguageSpec(
    code="ca",
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], KeptDate(), Money(scale_before_symbol=True), SHARED["kept_money"],
                 SHARED["percent"], Clock(), SHARED["measure"], KeptMeasure(), SHARED["fraction"],
                 OrdinalMark(claim=ordinal_claim), OrdinalStop(), SHARED["abbreviation"], SHARED["space_groups"],
                 SHARED["decimal"],
                 DateNumber(), ScaleNoun(), KeptGrouped(), SHARED["cardinal"], SHARED["emoji"], SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.MONEY: speak_money, Form.PERCENT: speak_percent,
        Form.MEASURE: speak_measure, Form.FRACTION: speak_fraction, Form.ORDINAL: speak_ordinal,
        Form.ABBREVIATION: speak_abbreviation, Form.DECIMAL: speak_decimal, Form.CARDINAL: speak_cardinal,
        Form.DATE: speak_date, Form.TIME: speak_time, Form.SYMBOL: speak_symbol, Form.EMOJI: speak_emoji,
    },
    writers=("numtag",),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER},
    genders=frozenset({M, F}),
    default_gender=M,
    context_words=True,
    options={"default_gender": frozenset({"masculine", "feminine"})},
    not_applicable=frozenset(OPTIONS) - {"default_gender"},
)
