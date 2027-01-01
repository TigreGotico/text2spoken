"""Italian: it-IT, the default variety, it-CH and it-SM.

The module reads cardinals, ordinals, decimals, fractions, percentages, expressions, Roman numerals, dates,
clock times, telephone numbers, money, units, titles, abbreviations and symbols. Number words come from numtag
and dates from chronologia; unit and currency names come from CLDR 49. Decimals use the comma in it-IT and
it-SM, and the point in it-CH.

The gender of a number comes from the noun that it counts (the noun list of the English Wiktionary and the
CLDR gender of a unit), else from `default_gender`. 1 takes the form of the indefinite article before a noun.

The rules and their sources are in docs/languages/it.md.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib.resources import files
from itertools import takewhile

from text2spoken.core import parsers
from text2spoken.core.currencies import currency_name, currency_table
from text2spoken.core.dates import is_valid
from text2spoken.core.language import LanguageSpec, Request, Variety, drop_affixes, plural_category, resolve
from text2spoken.core.numbers import Number, written_amount
from text2spoken.core.recognizers import (PHONE_PLANS, SHARED, OrdinalMark, Telephone, TimeClock, UnitFirstMeasure,
                                          number_gaps, numbers_in,
                                          signed, speak_decimal, speak_expression, speak_roman, speak_telephone,
                                          unit_after_number)
from text2spoken.core.recognizers import Abbreviation as CoreAbbreviation
from text2spoken.core.recognizers import DateNumeric as CoreDateNumeric
from text2spoken.core.recognizers import speak_cardinal as core_speak_cardinal
from text2spoken.core.recognizers import speak_fraction as core_speak_fraction
from text2spoken.core.recognizers import speak_lexicon, speak_mixed_half, speak_percent
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core.spellers import DIGIT_BOUND, NumtagSpeller, bounded_integer, spell_digits
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.times import day_hour
from text2spoken.core.tokens import Token, fold_digits, is_bounded, is_word_char
from text2spoken.core.units import cldr_data, unit_reading
from text2spoken.errors import DeclinedReading
from text2spoken.params import OPTIONS, READING_OPTIONS, FrozenMap, Form, GrammaticalGender, NormalizationParams, freeze

M, F = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE


def cased(rows: dict, upper: bool = True) -> dict:
    """The rows with the key of each row also written with a capital first letter, and with all capitals when `upper`."""
    return {variant: value for key, value in rows.items()
            for variant in dict.fromkeys((key, key[0].upper() + key[1:], *([key.upper()] if upper else [])))}


DATA = freeze({
    "fraction_denominators": ("1000",),
    "number_marks": {"Latn": [{"decimal": ",", "group": "."}]},
    "sign_words": {"-": "meno", "+": "più"},
    "letter_names": {
        "a": "a", "b": "bi", "c": "ci", "d": "di", "e": "e", "f": "effe", "g": "gi", "h": "acca", "i": "i",
        "j": "i lunga", "k": "cappa", "l": "elle", "m": "emme", "n": "enne", "o": "o", "p": "pi", "q": "cu", "r": "erre",
        "s": "esse", "t": "ti", "u": "u", "v": "vu", "w": "vu doppia", "x": "ics", "y": "ipsilon", "z": "zeta",
    },
    "letter_code_letters": ["l", "s", "c", "t", "d"],
    "digit_words": ["zero", "uno", "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove"],
    "decimal_word": "virgola",
    "decimal_break": ",",
    "leads": {"pag. ": "pagina"},
    "percent": {"signs": ["%"], "position": "after", "word": "per cento"},
    "currency_symbols": ["EUR", "USD", "GBP", "CHF"],
    "currencies": {"EUR": {"symbols": ["euro"], "minor": {"one": "centesimo", "other": "centesimi"}},
                   "CHF": {"minor": {"one": "centesimo", "other": "centesimi"}},
                   "USD": {"symbols": ["$"], "one": "dollaro", "other": "dollari",
                           "minor": {"one": "cent", "other": "cent"}},
                   "GBP": {"minor": {"one": "penny", "other": "pence", "gender": "masculine"}}},
    "scales": {"milione": "milione", "milioni": "milioni", "miliardo": "miliardo", "miliardi": "miliardi"},
    "unit_symbols": ["kg", "g", "mg", "km", "m", "cm", "mm", "l", "hl", "dl", "cl", "cL", "dL", "ml", "h", "min", "s"],
    "unit_aliases": {"mL": "ml", "mcg": "µg"},
    "range_words": ["giorni", "settimane", "mesi", "anni", "gradi"],
    "spaced_unit_symbols": ["s"],
    "number_word_units": ["kg", "mg", "km", "cm", "mm", "hl", "dl", "cl", "ml", "min"],
    "unit_first_symbols": ["kg", "mg", "cm", "mm", "hl", "ml"],
    "roman_nouns_after": [
        "capitolo", "capitoli", "volume", "volumi", "tomo", "tomi", "libro", "libri", "atto", "atti", "scena", "scene",
        "canto", "canti", "articolo", "articoli", "paragrafo", "paragrafi", "titolo", "titoli",
        "sezione", "sezioni", "cap.", "capp.", "vol.", "voll.", "art.", "artt."],
    "roman_article_numerals": ["I"],
    "roman_feminine_nouns": ["scena", "scene", "sezione", "sezioni"],
    "roman_nouns_before": ["secolo"],
    "roman_names": ["Alessandro", "Alfonso", "Benedetto", "Carlo", "Clemente", "Edoardo", "Emanuele", "Enrico",
                    "Federico", "Ferdinando", "Filippo", "Francesco", "Giovanni", "Giulio", "Gregorio", "Guglielmo",
                    "Innocenzo", "Leone", "Luigi", "Napoleone", "Paolo", "Pietro", "Pio", "Riccardo", "Sisto",
                    "Umberto", "Urbano"],
    "roman_ordinal_limit": 39,
    "dimension_marks": ["x", "×"],
    "dimension_word": "per",
    "operators": {"+": "più", "−": "meno", "×": "per", "=": "è uguale a"},
    "ordinal_marks": {"º": "masculine", "ª": "feminine"},
    "noun_ordinal_marks": ["°"],
    "glued_ordinal_suffixes": ["esimo", "esima", "esimi", "esime"],
    "age_suffixes": ["enne", "enni"],
    "ordinal_nouns": ["anniversario", "anno", "capitolo", "edizione", "giorno", "grado", "piano", "posto", "secolo",
                      "volume"],
    "lo_onsets": ["gli", "gn", "ps", "pn", "x", "z"],
    "half_links": ["di"],
    "mixed_word": "e",
    "mixed_half": {"other": "mezzo"},
    "label_abbreviations": ["art.", "cap.", "n.", "pag."],
    "label_nouns": ["numero", "pagina"],
    "label_determiners": ["il", "lo", "la", "l'", "i", "gli", "le", "un", "uno", "una", "un'", "del", "dello", "della",
                          "dell'", "dei", "degli", "delle", "al", "allo", "alla", "all'", "ai", "agli", "alle", "dal",
                          "dallo", "dalla", "dall'", "dai", "dagli", "dalle", "nel", "nello", "nella", "nell'", "nei",
                          "negli", "nelle", "sul", "sullo", "sulla", "sull'", "sui", "sugli", "sulle", "questo",
                          "questa", "quest'", "quel", "quello", "quella", "quell'"],
    "score_words": ["a", "su", "contro"],
    "label_counted_nouns": ["volta", "punto", "uomo", "cosa", "tipo", "mezzo"],
    "adverb_verbs": ["è", "sono", "era", "erano", "sarà", "saranno", "fa parte", "fanno parte"],
    "preposition_units": ["secondo"],
    "kept_links": ["e", "o", "oppure", "né"],
    "pair_links": ["e", "o"],
    "partitive_words": {"di": "masculine", "del": "masculine", "dello": "masculine", "dei": "masculine",
                        "degli": "masculine", "della": "feminine", "delle": "feminine", "tra": "masculine",
                        "fra": "masculine"},
    "clock_marks": [{"mark": ":", "seconds": False, "needs": "evidence"},
                    {"mark": ".", "seconds": False, "needs": "evidence"}],
    "time_words": ["alle", "dalle", "delle", "sulle", "le", "ore", "verso", "entro"],
    "time_articles": {"alle": {"0": "a", "1": "all'", "12": "a"}, "dalle": {"0": "da", "1": "dall'", "12": "da"},
                      "delle": {"0": "di", "1": "dell'", "12": "di"}, "sulle": {"1": "sull'"}, "le": {"1": "l'"},
                      "ore": {}},
    "date_words": ["il", "l'", "dal", "dall'", "al", "all'", "del", "dell'", "nel", "nell'", "sul", "sull'"],
    "kept_day_months": ["24/7"],
    "date_cues": ["il", "l'", "dal", "dall'", "al", "all'", "del", "dell'", "nel", "nell'", "sul", "sull'", "data",
                  "giorno", "entro"],
    "no_date_words": ["tel", "tel.", "telefono", "cell", "cell.", "cellulare", "fax", "pagina", "pag."],
    "version_words": ["versione", "release"],
    "date_cues_dash": ["del", "dal", "al", "dell'", "dall'", "all'", "data", "giorno"],
    "no_date_after": ["volte", "litro", "litri", "metri", "chilometri", "anni", "ore", "giorni", "euro", "persone", "%",
                      "per cento"],
    "of_words": ["di", "del", "dello", "della", "dei", "degli", "delle"],
    "titles": {"Sig.": "signor", "sig.": "signor", "Sig.ra": "signora", "sig.ra": "signora", "Sig.na": "signorina",
               "sig.na": "signorina", "Dott.": "dottor", "dott.": "dottor", "Dr.": "dottor", "dr.": "dottor",
               "Dott.ssa": "dottoressa", "dott.ssa": "dottoressa", "Prof.": "professor", "prof.": "professor",
               "Prof.ssa": "professoressa", "prof.ssa": "professoressa", "Sigg.": "signori",
               "sigg.": "signori"},
    "feminine_titles": {"Sig.": "signora", "sig.": "signora", "Dott.": "dottoressa", "dott.": "dottoressa",
                        "Dr.": "dottoressa", "dr.": "dottoressa", "Prof.": "professoressa", "prof.": "professoressa"},
    "feminine_determiners": ["la", "una", "alla", "della", "dalla", "nella", "sulla", "colla", "quella", "questa"],
    "masculine_determiners": ["il", "lo", "un", "uno", "del", "dello", "al", "allo", "dal", "dallo", "nel", "nello",
                              "sul", "sullo", "col", "quel", "quello", "questo"],
    "possessives": ["mia", "tua", "sua", "nostra", "vostra", "loro"],
    "title_adjectives": {"cara": "feminine", "caro": "masculine", "carissima": "feminine", "carissimo": "masculine",
                         "stessa": "feminine", "stesso": "masculine", "vecchia": "feminine", "vecchio": "masculine",
                         "nuova": "feminine", "nuovo": "masculine", "brava": "feminine", "bravo": "masculine",
                         "stimata": "feminine", "stimato": "masculine", "famosa": "feminine", "famoso": "masculine",
                         "nota": "feminine", "noto": "masculine", "egregia": "feminine", "egregio": "masculine",
                         "gentilissima": "feminine", "gentilissimo": "masculine", "illustrissima": "feminine",
                         "illustrissimo": "masculine", "chiarissima": "feminine", "chiarissimo": "masculine",
                         "giovane": "both", "gentile": "both", "grande": "both", "celebre": "both", "illustre": "both"},
    "abbreviations": {
        "ecc.": "eccetera",
        **cased({"vol.": "volume", "tab.": "tabella", "fig.": "figura", "cap.": "capitolo", "art.": "articolo",
                 "pag.": "pagina", "p. es.": "per esempio", "p.es.": "per esempio", "cfr.": "confronta",
                 "n.b.": "nota bene", "es.": "esempio", "ed.": "edizione"}),
        **cased({"u.s.": "ultimo scorso", "p.v.": "prossimo venturo", "c.m.": "corrente mese", "s.d.": "senza data"},
                upper=False)},
    "abbreviation_guards": {
        **cased({"vol.": ["digit", "roman"], "tab.": ["digit", "roman"], "fig.": ["digit", "roman"],
                 "cap.": ["digit", "roman"], "art.": ["digit", "roman"],
                 "es.": ["after:ad", "after:per", "after_bracket", "colon"],
                 "ed.": ["year", "after_ordinal"]}),
        **cased({"pag.": ["digit", "roman"]}), "pag.": ["roman"],
        **cased({"u.s.": ["after_digit", "after_month"], "p.v.": ["after_digit", "after_month"],
                 "c.m.": ["after_digit", "after_month"]}, upper=False)},
    "punctuation_names": {".": "punto", ",": "virgola", ";": "punto e virgola", ":": "due punti",
                          "(": "aperta parentesi", ")": "chiusa parentesi", "?": "punto interrogativo",
                          "!": "punto esclamativo", "/": "barra", "-": "trattino", "–": "trattino",
                          "—": "trattino", "\n": "a capo", "...": "puntini di sospensione",
                          "…": "puntini di sospensione"},
    "sentence_final": ["ecc.", "s.d.", "u.s.", "p.v.", "c.m.", "ed."],
    "number_abbreviations": cased({"n.": "numero", "nn.": "numeri", "voll.": "volumi", "artt.": "articoli",
                                   "tabb.": "tabelle", "pagg.": "pagine", "figg.": "figure", "capp.": "capitoli",
                                   "ca.": "circa", "par.": "paragrafo", "parr.": "paragrafi", "all.": "allegato"}),
    "symbols": {"%": "percent", "€": "money", "£": "money", "$": "money", "¥": "money", "°": "measure", "×": "measure"},
    "patterns": {"expression": "[-−+]?[0-9]+(?: ?[+−×=] ?[-−+]*[0-9]+)+"},
    "phone_words": ["telefono", "telefonino", "cellulare", "fax", "telefona", "telefonare", "chiama", "chiamare"],
    # A bare range after one of these is a code or a part of a telephone number.
    "code_words": ["tel", "tel.", "cell", "cell.", "numero", "numeri", "n.", "isbn", "cap", "codice"],
    "weekdays": ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"],
    "short_codes": ["112", "113", "114", "115", "117", "118"],
    "list_links": ["e", "o"],
    "function_words": ["il", "al"],
    "phone_shapes": ["0[1-9][0-9]{0,2}[ .-][0-9]{3,4} [0-9]{3,4}", "0[1-9][0-9]{0,2}[ .-][0-9]{6,8}",
                     "3[0-9]{2}[ .-][0-9]{3}[ .-][0-9]{4}", "3[0-9]{2}[ .-][0-9]{7}"],
    "phone_unit_shapes": ["[(]0[0-9]*[)](?: [0-9]+)+"],
    "phone_kept_shapes": [],
    "no_phone_shapes": ["(?:1[0-9]{3}|20[0-9]{2})-(?:1[0-9]{3}|20[0-9]{2})", "[1-9][0-9]{0,2}(?:[.][0-9]{3})+",
                        "(?:1[0-9]{3}|20[0-9]{2})(?: (?:1[0-9]{3}|20[0-9]{2}))+",
                        "[1-9][0-9]{2} (?:1[0-9]{3}|20[0-9]{2})", "(?:1[0-9]{3}|20[0-9]{2}) [1-9][0-9]{2}",
                        "00[0-9]* [–-] [0-9]+(?: [0-9]{3})+"],
})

PLANS = FrozenMap({**PHONE_PLANS, "IT": FrozenMap({"country_code": "39", "trunk": "", "lengths": tuple(range(6, 12))})})
"""The numbering plans of the core and that of Italy: the country calling code of ITU-T E.164, no trunk prefix, because
the `0` of a landline number belongs to the number, and the lengths of a national number."""

DEFAULTS = {"date_order": "DMY", "clock": "24h", "leading_zeros": "written", "numeric_date": "date", "letter_code": "written", "decimal_fraction": "digits",
            "punctuation": "written"}

VARIETIES = (
    Variety("it-IT", freeze({"defaults": DEFAULTS})),
    Variety("it-CH", freeze({"defaults": DEFAULTS, "number_marks": {"Latn": [{"decimal": ".", "group": "'"}]},
                             "keep_decimals": True})),
    Variety("it-SM", freeze({"defaults": DEFAULTS})),
)

LARGEST_ORDINAL = 999_999
"""The last ordinal that reads. No source gives an ordinal from a million up, as 3500000."""
VOWELS = "aeiouàèéìíòóù"
PAIR = re.compile(r"[0-9]+/[0-9]+")
WORD_BEFORE_BRACKET = re.compile(r" [^ \t\n\r\f\v()]+\)")
OPERATORS = re.escape("".join(DATA["operators"]))
PAIR_OPERAND = re.compile(rf"([0-9]+)/([0-9]+) ([{OPERATORS}] ([0-9]+))")
OPERATOR_AFTER = re.compile(rf" [{OPERATORS}]")


def pair_operands(text: str) -> Iterator[re.Match[str]]:
    """The matches of `PAIR_OPERAND` with no word, slash, mark or operator next to the pair or after the number."""
    for match in PAIR_OPERAND.finditer(text):
        start, end = match.start(), match.end()
        before, after = text[start - 1:start], text[end:end + 2]
        if (before and (is_word_char(before) or before in "/.,")
                or start >= 2 and before == " " and OPERATOR_AFTER.fullmatch(" " + text[start - 2])
                or after and (is_word_char(after[0]) or after[0] == "/") or after[:1] in ".," and after[1:2].isdigit()
                or OPERATOR_AFTER.fullmatch(after)):
            continue
        yield match



class ItalianSpeller:
    """numtag for integers, ordinals up to `LARGEST_ORDINAL` and fractions; decimals by the RBNF `x.x` rule."""

    def __init__(self):
        self.numtag = NumtagSpeller({M: "masculine", F: "feminine"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self.numtag.cardinal(digits, Features(gender=F if features.gender is F else None), request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        value = bounded_integer(digits)
        if value is None or value > LARGEST_ORDINAL:
            raise DeclinedReading(f"no ordinal above {LARGEST_ORDINAL}")
        return self.numtag.ordinal(digits, Features(gender=features.gender), request)

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """With `decimal_fraction="number"`, a fraction of 2 or 3 digits reads as a number, with each leading zero
        read as a digit word: `12,11` reads "dodici virgola undici", and `0,05` "zero virgola zero cinque"."""
        whole = self.cardinal(integer or "0", Features(), request)
        number = request.params.decimal_fraction == "number" and 2 <= len(fraction) <= 3
        words = zero_padded(fraction, request) if number else spell_digits(fraction, request)
        return f"{whole} {request.data['decimal_word']} {words}"

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        """`un mezzo`, `due terzi`, `sette millesimi`: the numerator as a cardinal and the denominator as an ordinal
        noun (Treccani, "numerali", Frazionari)."""
        return self.numtag.fraction(numerator, denominator, Features(), request)


SPELLER = ItalianSpeller()


@lru_cache(maxsize=1)
def _noun_list() -> dict:
    path = files("text2spoken") / "data" / "wiktionary" / "it_noun_genders.json"
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def noun_genders() -> dict[str, str]:
    """The gender of each noun of `data/wiktionary/it_noun_genders.json`, by its lowercase singular."""
    table = _noun_list()
    return {**dict.fromkeys(table["masculine"], M.value), **dict.fromkeys(table["feminine"], F.value)}


@lru_cache(maxsize=1)
def function_words() -> frozenset[str]:
    """The prepositions, conjunctions, adverbs, pronouns, determiners and articles of the Wiktionary categories, as
    "ieri", "circa" and "ciascuno"."""
    return frozenset(_noun_list()["function_words"])


@lru_cache(maxsize=1)
def both_gender_nouns() -> frozenset[str]:
    """The nouns of the noun list that are masculine and feminine, as "cantante" and "abitante"."""
    return frozenset(_noun_list()["both"])


@lru_cache(maxsize=1)
def scale_words() -> frozenset[str]:
    """The scale nouns that numtag writes at the end of a number: "milione", "miliardi", "bilione". A thousand of a scale,
    "duemila trilioni", adds no noun. The list stops where numtag writes a power of ten, as "uno per dieci elevato alla
    trenta"."""
    request = resolve("it-IT", NormalizationParams())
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


def ends_in_scale_word(digits: str, request: Request) -> bool:
    """Whether numtag writes `digits` with a scale noun last. A number that numtag declines has none."""
    try:
        return SPELLER.cardinal(digits, Features(), request).split()[-1] in scale_words()
    except DeclinedReading:
        return False


@lru_cache(maxsize=None)
def month_names(tag: str) -> tuple[str, ...]:
    """The month names of chronologia, January first."""
    return tuple(parsers.spoken_date(tag, month=month) for month in range(1, 13))


@lru_cache(maxsize=4)
def after_date_words(tag: str, words: tuple[str, ...], symbols: tuple[str, ...]) -> tuple[str, ...]:
    """The lower-case words after which a pair of numbers is no date: `words`, the month names, the unit `symbols` and the unit
    names of CLDR, as in `del 2-3 giugno` and `del 5-10 mg`."""
    names = {unit["names"][count].removeprefix("{0} ").split(" ")[0] for unit in cldr_data(tag)["units"].values()
             for count in ("one", "other") if unit["names"].get(count, "").startswith("{0} ")}
    return tuple({entry.lower() for entry in (*words, *month_names(tag), *symbols, *names)})


def elides(word: str) -> bool:
    """Whether una elides before the word: before a vowel, but not before the semiconsonant of i or u and a
    vowel, as in "una iena"."""
    return word[:1] in VOWELS and not (word[:1] in "iu" and word[1:2] in VOWELS)


def one_before(noun: str, gender: str | None, request: Request) -> str:
    """1 before a noun, as the indefinite article: "una" before a feminine noun, "un'" before a feminine noun that
    starts with a vowel, "uno" before a masculine noun that takes lo, and "un" before another masculine noun."""
    if gender == F.value:
        return "un'" if elides(noun) else "una"
    if gender != M.value:
        raise DeclinedReading(f"no gender for {noun!r}")
    takes_lo = noun.startswith(tuple(request.data["lo_onsets"])) or (
        noun[:1] == "s" and noun[1:2] != "" and noun[1] not in VOWELS)
    return "uno" if takes_lo else "un"


def before_noun(words: str, noun: str) -> str:
    """The number words and the noun after them: with no space after an elided "un'", and with "di" after a scale
    word, as in "un milione di euro"."""
    if words.endswith("'"):
        return words + noun
    if words.split()[-1] in scale_words():
        return f"{words} di {noun}"
    return f"{words} {noun}"


def plain_amount(amount: FrozenMap, request: Request) -> str:
    """An amount with its sign, through the decimal speller for decimals and the cardinal speller for integers."""
    if amount["fraction"]:
        words = SPELLER.decimal(amount["integer"], amount["fraction"], Features(), request)
    else:
        words = SPELLER.cardinal(amount["integer"] or "0", Features(), request)
    return signed(words, amount["sign"], request)


def amount_before(amount: FrozenMap, noun: str, gender: str | None, request: Request) -> str:
    """An amount before its noun: the article form for 1, else the plain amount."""
    if amount["fraction"] or bounded_integer(amount["integer"] or "0") != 1:
        return plain_amount(amount, request)
    return signed(one_before(noun, gender, request), amount["sign"], request)


@lru_cache(maxsize=None)
def unit_nouns(tag: str) -> dict[str, str]:
    """The gender of each one-word CLDR unit name of a variety that CLDR gives a gender: "ora", "metro"."""
    return {name: unit["gender"] for unit in cldr_data(tag)["units"].values() if unit.get("gender")
            for pattern in unit["names"].values() if pattern.startswith("{0} ") and " " not in (name := pattern[4:])}


def counted_noun(word: str, request: Request) -> str | None:
    """The gender of a word after a number that the number counts: a scale word is masculine, a noun has its gender
    in the noun list, also a noun that is a function word too, as "via", and a CLDR unit name that the list leaves out
    has its CLDR gender, as "metro". The list comes first, because CLDR gives "miglio" the gender of its plural
    "miglia". A month name, as in `1 maggio`, writes a date and gives None."""
    if word in request.data["scales"]:
        return M.value
    if word in month_names(request.variety.tag):
        return None
    return noun_genders().get(word) or unit_nouns(request.variety.tag).get(word)


def counts_after_label(word: str, rest: str, request: Request) -> bool:
    """Whether 1 after a label noun counts the word, with `rest` the text after the word: a noun of
    `label_counted_nouns`, as "volta", or a CLDR unit name, as "anno". Any other word may be a verb that is also a
    noun, as "porta" in `il binario 1 porta a Roma`. A unit name that is also a function word, as "ora" ("now") and
    "secondo" ("according to"), counts too, as in `il percorso 1 ora circa`, except where the next words show the
    function word. A verb of `adverb_verbs` after "ora" makes it the adverb, as in `il binario 1 ora è chiuso` and `la
    linea 1 ora fa parte della rete`. A word of `preposition_units` before a determiner of `label_determiners` or a
    capital is the preposition, as in `il livello 1 secondo la scala`."""
    data = request.data
    if word in data["label_counted_nouns"]:
        return True
    if word not in unit_nouns(request.variety.tag):
        return False
    if word not in function_words():
        return True
    following = re.findall(r"[^\W\d_]+['’]?", rest[1:]) if rest[:1] == " " else []
    if any(following[:len(verb.split())] == verb.split() for verb in data["adverb_verbs"]):
        return False
    return not (word in data["preposition_units"] and following
                and (following[0].lower() in data["label_determiners"] or following[0][0].isupper()))


def scale_link(word: str) -> str | None:
    """What a scale word takes before the word. A function word takes nothing, as "adesso" in `2.000.000 adesso`. A
    noun of the list of either gender or of both, or its regular plural, -i for -o, -e or -a and -e for -a
    (Vocabolario Treccani, "plurale"), takes "di", as "abitanti". A word that is a noun and a function word, as "ieri"
    and "specie", a verb, as "erano", and a noun that the list does not hold, as the loanword "follower", give None."""
    nouns = noun_genders()
    if word in function_words():
        return None if word in nouns or word in both_gender_nouns() else ""
    stems = {"i": [word[:-1] + end for end in "oea"], "e": [word[:-1] + "a"]}.get(word[-1:], [])
    if any(form in nouns or form in both_gender_nouns() for form in (word, *stems)):
        return "di"
    return None


def linked_gender(rest: str, request: Request) -> str | None:
    """The gender of 1 before a word of `kept_links`, with `rest` the text after that word. A number and a noun after
    the link give the gender of the noun, in the singular or a regular plural: `tra 1 e 2 ore` gives feminine. A
    noun that is also a function word, as "specie", is a noun. A number before another function word or no word, or no
    number, gives "", the gender of a 1 with no noun. A number before
    another word gives None, because that word may be a noun that the list does not hold."""
    found = re.match(r" (\d+)(?: ([^\W\d_]+)\b)?", rest)
    if not found or not found[2]:
        return ""
    word = found[2].lower()
    stems = {"i": [word[:-1] + end for end in "oea"], "e": [word[:-1] + "a"]}.get(word[-1:], [])
    for form in (word, *stems):
        if (gender := counted_noun(form, request)) is not None:
            return gender
    return "" if word in function_words() else None


def word_before(text: str, start: int) -> str:
    """The word that one space separates from text[start:], with the full stop of an abbreviation, or ""."""
    if not text[:start].endswith(" "):
        return ""
    begin = start - 1
    while begin and (text[begin - 1].isalpha() or text[begin - 1] == "."):
        begin -= 1
    return text[begin:start - 1]


def cue_before(text: str, start: int) -> str:
    """The word before text[start:], or an elided article that touches it, as `dall'` in `dall'8/4`."""
    if text[start - 1:start] in ("'", "’"):
        letters = "".join(takewhile(str.isalpha, reversed(text[:start - 1])))[::-1]
        begin = start - 1 - len(letters)
        return "" if begin and is_word_char(text[begin - 1]) else letters + "'"
    return word_before(text, start)


def is_label(text: str, start: int, request: Request) -> bool:
    """Whether a noun right before the number at text[start:] makes it a label: a noun of the noun list that a
    determiner of `label_determiners` comes before, as in `il binario 1` and `l'articolo 1`. A noun with no
    determiner may be a verb or a participle, as "visto" in `Ho visto 1 film`, so it makes no label. A noun of the
    list with a capital inside a sentence starts a name, as in `il mondiale di Formula 1`, and makes a label. The
    words of `label_abbreviations` and `label_nouns` make a label in every place, and `BeforeWord` reads them."""
    data = request.data
    word = word_before(text, start)
    lower = word.lower()
    if lower.endswith("."):
        return False
    begin = start - 1 - len(word)
    if word[:1].isupper() and text[:begin].endswith(" ") and is_word_char(text[begin - 2:begin - 1]):
        return lower in noun_genders()
    if text[begin - 1:begin] in ("'", "’"):
        elided = "".join(takewhile(str.isalpha, reversed(text[:begin - 1])))[::-1]
        determined = f"{elided.lower()}'" in data["label_determiners"]
    else:
        determined = word_before(text, begin).lower() in data["label_determiners"]
    return bool(word) and lower in noun_genders() and determined


def after_score(text: str, start: int, request: Request) -> bool:
    """Whether a number and a word of `score_words` come before the number at text[start:], as in `2 a 1` and
    `10 contro 1`."""
    word = word_before(text, start)
    rest = text[:start - 1 - len(word)]
    return word in request.data["score_words"] and rest.endswith(" ") and rest[-2:-1].isdigit()


def zero_padded(digits: str, request: Request) -> str:
    """The zeros that start `digits` one by one, then the rest as a cardinal: `007` reads "zero zero sette", and `26`
    reads "ventisei"."""
    rest = digits.lstrip("0")
    zeros = spell_digits(digits[:len(digits) - len(rest)], request)
    if not rest:
        return zeros
    words = SPELLER.cardinal(rest, Features(), request)
    return f"{zeros} {words}" if zeros else words


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A number of `ZeroPadded` reads its zeros one by one. A number that `BeforeWord` finds reads by the role that its recognizer name ends in, and a number of
    `PairOperand` after the word of the operator that its recognizer name ends in. 1 in other places reads by `default_gender`, and other numbers read
    through the core verbalizer."""
    fields, request = span.fields, context.request
    if span.recognizer == ZeroPadded.name:
        return zero_padded(fields["digits"], request)
    if span.recognizer.startswith(f"{PairOperand.name}:"):
        words = SPELLER.cardinal(fields["digits"], Features(), request)
        return f"{request.data['operators'][span.recognizer[-1]]} {words}"
    role = span.recognizer.removeprefix(f"{BeforeWord.name}:") if span.recognizer.startswith(BeforeWord.name) else None
    if fields["lead"] or (role is None and (bounded_integer(fields["digits"]) != 1 or len(fields["digits"]) > 1)):
        return core_speak_cardinal(span, context)
    if role is None:
        words = SPELLER.cardinal("1", Features(gender=request.params.default_gender.get(LANGUAGE.code)), request)
        return signed(words, fields["sign"], request)
    word = "".join(takewhile(str.isalpha, context.after[0])) if context.after else ""
    if role == "noun":
        words = one_before(word, counted_noun(word, request), request)
    elif role == "scale":
        return f"{SPELLER.cardinal(fields['digits'], Features(), request)} di"
    elif role == "pronoun":
        words = SPELLER.cardinal("1", Features(gender=GrammaticalGender(request.data["partitive_words"][word])),
                                 request)
    elif role == "article":
        words = one_before(word, M.value, request)
    elif role == "capital":
        words = "un"
    elif role.startswith("linked_"):
        gender = role.removeprefix("linked_")
        words = SPELLER.cardinal("1", Features(gender=GrammaticalGender(gender) if gender else
                                               request.params.default_gender.get(LANGUAGE.code)), request)
    else:
        words = SPELLER.cardinal("1", Features(), request)
    return signed(words, fields["sign"], request)


def speak_fraction(span: Span, context: SpanContext) -> str:
    """1/2 before a noun is the adjective mezzo, which agrees with the noun: "mezzo chilo di patate e mezza
    lattuga". Before "di" it is the noun "un mezzo". Before another lowercase word 1/2 stays as written. Another
    fraction is a noun, so before a word it reads only when the word is "di" or one of its forms, and not before "di"
    and a noun that is no unit, as in `6/7 di bonus`. A pair after a label, as in `numero 11/22`, a pair with the
    numerator 0 and a pair after a pair and "e" with no word after it, as `16/19.` in `10/13 e 16/19.`, stay as
    written."""
    fields, after = span.fields, context.after
    half = bounded_integer(fields["numerator"]) == 1 and bounded_integer(fields["denominator"]) == 2
    labels = {word.rstrip(".") for word in (*context.request.data["label_abbreviations"],
                                            *context.request.data["label_nouns"])}
    if context.before and context.before[-1].lower().rstrip(".") in labels:
        raise DeclinedReading(f"a fraction after the label {context.before[-1]!r} is a code")
    if fields["whole"]:
        return speak_mixed_half(span, context)
    if bounded_integer(fields["numerator"]) == 0:
        raise DeclinedReading("a pair with the numerator 0 counts no part of a whole")
    if (not (after and after[0][:1].isalpha()) and len(context.before) > 1
            and context.before[-1] in context.request.data["pair_links"] and PAIR.fullmatch(context.before[-2])):
        raise DeclinedReading(f"a pair after {context.before[-2]!r} and {context.before[-1]!r} has the same form")
    if not half and after and after[0][:1].isalpha():
        link = re.split(r"(?<=['’])", after[0])[0]
        if link not in context.request.data["of_words"] and link.rstrip("'’") not in ("d", "dell"):
            raise DeclinedReading(f"a fraction before {after[0]!r}, which is not a form of di")
        noun = after[1] if link.rstrip("'’") in ("di", "d") and len(after) > 1 else ""
        if scale_link(noun) == "di" and noun not in unit_nouns(context.request.variety.tag):
            raise DeclinedReading(f"a fraction before di and {noun!r}, a noun with no article that is no unit")
    word = after[0] if after and after[0].isalpha() and after[0].islower() else ""
    if not half or not word or word in context.request.data["half_links"] or fields["sign"]:
        return core_speak_fraction(span, context)
    gender = counted_noun(word, context.request)
    if gender is None:
        raise DeclinedReading("1/2 before a word that is not in the noun list")
    return "mezza" if gender == F.value else "mezzo"


def speak_ordinal(span: Span, context: SpanContext) -> str:
    """The marker gives the gender of the ordinal. After a mark of `noun_ordinal_marks` the ordinal agrees with the
    noun that follows: "3° piano" reads "terzo piano". A glued suffix replaces the `-esimo` of the ordinal, as in
    "trentanovesima", or follows the cardinal less its last vowel, as in "venticinquenne" (Treccani)."""
    request = context.request
    marker, word = span.fields["marker"], context.after[0] if context.after else ""
    if marker in request.data["glued_ordinal_suffixes"]:
        return SPELLER.ordinal(span.fields["digits"], Features(gender=M), request)[:-5] + marker
    if marker in request.data["age_suffixes"]:
        return SPELLER.cardinal(span.fields["digits"], Features(), request)[:-1] + marker
    gender = request.data["ordinal_marks"].get(marker) or counted_noun(word, request) or M.value
    return SPELLER.ordinal(span.fields["digits"], Features(gender=GrammaticalGender(gender)), request)


def fill(pattern: str, words: str) -> str:
    """A CLDR unit pattern with its number words, with no space after an elided "un'"."""
    return pattern.replace("{0} ", words) if words.endswith("'") else pattern.replace("{0}", words)


def speak_measure(span: Span, context: SpanContext) -> str:
    """The last amount agrees with the unit, by the noun list or else by the CLDR gender of the unit: "un chilometro",
    "un'ora", "un miglio all'ora". A scale word takes "di": "un milione di chilometri"."""
    request = context.request
    if span.fields["relation"] == "unit_first":
        name = unit_reading(request, span.fields["unit"], "other")[0].replace("{0}", "").strip()
        return f"{name} {plain_amount(span.fields['amount'], request)}"
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    if not span.fields["unit"]:
        return " ".join(plain_amount(a, request) for a in amounts)
    pattern, gender = unit_reading(request, span.fields["unit"], plural_category(request, written_amount(amounts[-1])))
    noun = pattern.replace("{0}", "").split()[0]
    gender = noun_genders().get(noun) or gender
    read = [plain_amount(a, request) for a in amounts[:-1]] + [amount_before(amounts[-1], noun, gender, request)]
    words = (" " if span.fields["relation"] == "range" else f" {request.data['dimension_word']} ").join(read)
    if pattern.startswith("{0} ") and words.split()[-1] in scale_words():
        words += " di"
    return fill(pattern, words)


def speak_money(span: Span, context: SpanContext) -> str:
    """The amount and the currency name in the plural category of the amount: "quindici euro", "un euro". 1 takes
    the gender of the first word of the name in the noun list: "una sterlina britannica". A scale word comes between
    them, with "di": "due milioni di euro". Two decimals are the minor unit, when the currency names one: "dieci
    euro e cinquanta centesimi". Other decimals read as a decimal number: "uno virgola cinque euro"."""
    request = context.request
    fields = span.fields
    currency = currency_table(request)[fields["currency"]]
    amount = FrozenMap({**fields["amount"], "sign": ""})
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if fields["scale"]:
        scale = request.data["scales"][fields["scale"]]
        words = f"{amount_before(amount, scale, M.value, request)} {scale} di {currency_name(currency, 'other')}"
    elif fraction and not (len(fraction) == 2 and "minor" in currency):
        category = plural_category(request, written_amount(amount))
        words = f"{plain_amount(amount, request)} {currency_name(currency, category)}"
    elif fraction and int(fraction):
        cents = str(int(fraction))
        minor = _counted(cents, currency["minor"][plural_category(request, cents)], request,
                         currency["minor"].get("gender"))
        words = minor if bounded_integer(integer) == 0 else f"{_currency_amount(integer, currency, request)} e {minor}"
    else:
        words = _currency_amount(integer, currency, request)
    return signed(words, fields["amount"]["sign"], request)


def _counted(digits: str, name: str, request: Request, gender: str | None = None) -> str:
    """A whole number before a noun phrase of the given gender, or else of the gender of its first word in the noun
    list."""
    amount = FrozenMap({"integer": digits, "fraction": "", "sign": ""})
    noun = name.split()[0]
    return before_noun(amount_before(amount, noun, gender or noun_genders().get(noun), request), name)


def _currency_amount(integer: str, currency: FrozenMap, request: Request) -> str:
    return _counted(integer, currency_name(currency, plural_category(request, integer)), request)


def title_gender(text: str, position: int, data: FrozenMap) -> str:
    """The gender of the noun phrase that ends at the title at text[position:]: "feminine", "masculine", "" when the
    words before the title give no gender, or "kept" when they disagree or may not belong to the title. The walk back
    from the title, inside its line, steps over the words of `possessives` and `title_adjectives`. A determiner of
    `feminine_determiners` or `masculine_determiners` gives the gender, and an adjective of another gender makes it
    "kept", as `Lo nota Prof. Rossi`, where "nota" is a verb. Where the walk reaches the start of the line, the words
    are a letter heading, and the adjectives give the gender (Accademia della Crusca, consulenza 33625: "Egregia
    dottoressa Rossi"), or "kept" when they disagree. Where another word stops the walk, as "mattina" in `Questa mattina
    Prof. Rossi`, an adjective of one gender makes it "kept", because the word may be a verb, as "nota" in `Come nota
    Prof. Rossi`."""
    line = text[text.rfind("\n", 0, position) + 1:position]
    adjectives: set[str] = set()
    determiner = None
    stopped = False
    for word in reversed(re.findall(r"[^\W\d_]+['’]?|[^\w\s]", line)):
        lower = word.lower().replace("’", "'")
        if lower in data["title_adjectives"]:
            adjectives.add(data["title_adjectives"][lower])
        elif lower not in data["possessives"]:
            if lower in data["feminine_determiners"]:
                determiner = F.value
            elif lower in data["masculine_determiners"]:
                determiner = M.value
            elif lower not in data["label_determiners"]:
                stopped = True
            break
    gendered = adjectives - {"both"}
    if determiner:
        return determiner if gendered <= {determiner} else "kept"
    if stopped:
        return "kept" if gendered else ""
    return "kept" if len(gendered) > 1 else next(iter(gendered), "")


ROMAN = re.compile("M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})")


def guard_holds(condition: str, text: str, span: Span, request: Request) -> bool:
    """Whether one condition of `abbreviation_guards` holds at the abbreviation: `digit`, `roman` and `year` for the
    word after it, `colon` for a colon right after it, `after_digit`, `after_ordinal`, `after_bracket`,
    `after_month` and `after:<word>` for what comes before it."""
    before = text[:span.start]
    rest = text[span.end:].lstrip(" ")
    word = "".join(takewhile(str.isalnum, rest))
    spaced = before.endswith(" ")
    if condition == "digit":
        return rest[:1].isdigit()
    if condition == "roman":
        return bool(word) and ROMAN.fullmatch(word) is not None and rest[len(word):len(word) + 1] not in (".", "'", "’")
    if condition == "year":
        return len(word) == 4 and word.isdigit()
    if condition == "colon":
        return text[span.end:span.end + 1] == ":"
    if condition == "after_digit":
        return spaced and before[-2:-1].isdigit()
    if condition == "after_ordinal":
        return spaced and before[-2:-1] in (*request.data["ordinal_marks"], *request.data["noun_ordinal_marks"])
    if condition == "after_bracket":
        return before[-1:] in ("(", "[")
    if condition == "after_month":
        return word_before(text, span.start).lower() in month_names(request.variety.tag)
    return word_before(text, span.start).lower() == condition.removeprefix("after:")


@dataclass(frozen=True)
class Abbreviation(CoreAbbreviation):
    """The abbreviations of the core. The recognizer name of a title of `feminine_titles` ends in the gender of
    `title_gender`, and a title whose gender is "kept" stays as written. A key of `abbreviation_guards` reads only
    where one of its conditions holds."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for span in super().find(text, tokens, request):
            conditions = data["abbreviation_guards"].get(span.fields["key"])
            if conditions and not any(guard_holds(condition, text, span, request) for condition in conditions):
                continue
            if span.fields["key"] in data["feminine_titles"]:
                gender = title_gender(text, span.start, data)
                span = replace(span, recognizer=f"{self.name}:{gender}", keep=gender == "kept")
            yield span


def speak_abbreviation(span: Span, context: SpanContext) -> str:
    """A mark of `DimensionMark` reads the `dimension_word`. A run of codes of `LetterCode` reads the name of each letter and the number. The full word of the abbreviation, with a capital where a clause starts. A title of `feminine_titles` whose
    recognizer name ends in the feminine gender reads its feminine word: "la prof. Gallo" reads "la professoressa
    Gallo"."""
    request = context.request
    data = request.data
    key = span.fields["key"]
    if span.recognizer == DimensionMark.name:
        return data["dimension_word"]
    if span.recognizer == GluedDimension.name:
        return f" {data['dimension_word']} ".join(SPELLER.cardinal(part, Features(), request)
                                                  for part in re.split("[^0-9]+", key))
    if span.recognizer == LetterCode.name:
        bare = request.params.letter_code == "letters"
        return " ".join((letter.lower() if bare else data["letter_names"][letter.lower()]) if letter
                        else zero_padded(digits, request) for letter, digits in CODE_PART.findall(key))
    if span.recognizer == f"{Abbreviation.name}:{F.value}":
        return data["feminine_titles"][key]
    word = next(data[table][key] for table in ("titles", "abbreviations", "number_abbreviations")
                if data[table].get(key) is not None)
    return word[0].upper() + word[1:] if not context.before else word


def speak_date(span: Span, context: SpanContext) -> str:
    """A date of `DateNumbers` reads as its three numbers, in the order written. Other dates read the words of
    chronologia: "primo maggio duemilaventiquattro". A span whose recognizer name ends in
    `:elided` reads day 1 as "uno": "uno maggio"."""
    fields = span.fields
    if span.recognizer == DateNumbers.name:
        request = context.request
        parts = {"D": lambda: SPELLER.cardinal(str(int(fields["day"])), Features(), request),
                 "M": lambda: zero_padded(fields["month"], request), "Y": lambda: zero_padded(fields["year"], request)}
        return " ".join(parts[letter]() for letter in fields["written_order"])
    try:
        reading = parsers.spoken_date(context.request.variety.tag, day=fields["day"], month=fields["month"],
                                      year=fields["year"])
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no date {fields['day']}/{fields['month']}: {error}") from error
    if span.recognizer.endswith(":elided"):
        return f"{SPELLER.cardinal('1', Features(), context.request)} {reading.split(' ', 1)[1]}"
    return reading


def speak_time(span: Span, context: SpanContext) -> str:
    """The time words of chronologia: "tredici e quarantacinque". A whole hour 0 or 12 reads "mezzanotte" or
    "mezzogiorno", unless the word before it is a word of `time_articles` with no form for that hour, as "le". The
    word of `time_articles` that `Clock` puts in the `prefix` field takes the form of its entry: "alle 12:00" reads "a
    mezzogiorno" and "alle 1:30" "all'una e trenta"."""
    fields, request = span.fields, context.request
    hour, minute = day_hour(fields["hour"], fields["period"]), fields["minute"]
    word = fields["prefix"].strip()
    before = word or (context.before[-1] if context.before else "")
    forms = request.data["time_articles"].get(before.lower())
    named = minute == 0 and not fields["second"] and hour in (0, 12) and (forms is None or str(hour) in forms)
    try:
        if named:
            reading = parsers.spoken_time(request.variety.tag, hour, clock="12h", period=True)
        else:
            reading = parsers.spoken_time(request.variety.tag, hour, minute)
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no time {hour}:{minute:02}: {error}") from error
    if not word:
        return reading
    if word[-1] in ELISION_MARKS:
        return word + reading
    article = request.data["time_articles"][word.lower()][str(hour)]
    article = article[0].upper() + article[1:] if word[0].isupper() else article
    return article + reading if article.endswith("'") else f"{article} {reading}"


@dataclass(frozen=True)
class BeforeWord:
    """A whole number and one space before a lowercase word that ends the word. For 1, the recognizer name of each span
    ends in a role:
    `label` after a label abbreviation or a noun of `label_nouns` (`art. 1`, `numero 1`), after another label noun
    before a word that it does not count (`binario 1`, `Formula 1 è`), after a number and a word of `score_words`
    (`2 a 1`), before a word of `score_words` (`1 a 0`, `1 su 3`, `1 contro tutti`), a preposition that no
    article comes before, and after an elided article, a letter and an apostrophe (`dall'1 al 5`, `nell'1 per
    cento`): "uno";
    `noun` before a noun that it counts: the article of the noun, "un anno", "uno zaino", "una gatta", "un'ora";
    `pronoun` before a word of `partitive_words`: "uno di loro", "una delle città";
    `article` before another word: the masculine article form, "un altro", "uno strano";
    `capital` before a word with a capital that is no label, as a name or a unit symbol that the file does not list:
    "un", as in `con 1 Airbus` and `fino a 1 Gbps`.
    Before a word of `kept_links`, as in `tra 1 e 2 ore`, 1 stays as written: its noun comes later. A number of
    another value whose words end in a scale word takes the role `scale` before a noun of the list or its plural:
    "due milioni di persone", "due milioni di abitanti". Before a word that neither list holds, as `2.000.000
    follower`, it stays as written."""
    name: str = "before_word"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for number in numbers_in(text, request):
            if (number.sign or number.fraction is not None or not text.startswith(" ", number.end)
                    or (number.start and is_word_char(text[number.start - 1]))):
                continue
            word = "".join(takewhile(str.isalpha, text[number.end + 1:]))
            if not word:
                continue
            rest = text[number.end + 1 + len(word):]
            if rest[:1] and is_word_char(rest[0]):
                continue
            end, keep = number.end, False
            if number.integer != "1" or number.end - number.start != 1:
                if (not word.islower() or word in data["scales"] or word in data["label_determiners"]
                        or word in data["partitive_words"] or rest[:1] in ("'", "’") or (link := scale_link(word)) == ""
                        or not ends_in_scale_word(number.integer, request)):
                    continue
                role, keep = "scale", link is None
            elif (word in data["score_words"] or after_score(text, number.start, request)
                  or (text[number.start - 1:number.start] in ("'", "’")
                      and is_word_char(text[number.start - 2:number.start - 1] or " "))
                  or word_before(text, number.start).lower() in {*data["label_abbreviations"], *data["label_nouns"]}
                  or (is_label(text, number.start, request) and not counts_after_label(word, rest, request))):
                role = "label"
            elif not word.islower():
                role = "capital"
            elif word in data["kept_links"]:
                gender = linked_gender(rest, request)
                before = word_before(text, number.start).lower()
                if gender is None or before in data["label_determiners"] or before in data["time_words"]:
                    role, keep = "label", True
                else:
                    role = f"linked_{gender}"
            elif word in data["partitive_words"]:
                role = "pronoun"
            elif (gender := counted_noun(word, request)) is not None:
                role = "noun"
                end += gender == F.value and elides(word)
            else:
                role = "article"
            yield Span(number.start, end, Form.CARDINAL,
                       FrozenMap({"digits": number.integer, "sign": "", "lead": "",
                                  "script": number.script}), recognizer=f"{self.name}:{role}", keep=keep)


def may_be_clock(number: Number) -> bool:
    """Whether a number with two decimals may be a clock time: an hour up to 24 and two digits up to 59."""
    return (number.fraction is not None and len(number.fraction) == 2 and int(number.fraction) <= 59
            and len(number.integer) <= 2 and int(number.integer or "0") <= 24)


@dataclass(frozen=True)
class KeptDecimal:
    """In a variety with `keep_decimals`, a number with a decimal point that may be another form stays as written, also
    in an amount, a measure or a percentage: three digits after the point, as in `1.000`, may be a thousands group,
    and a letter right after the digits, as in `802.11g`, makes a name. With `clock`, a number that no amount,
    measure or percentage claims stays as written when it may be a clock time, as `8.00` and `12.30`: an hour up to
    24 and two digits up to 59."""
    name: str = "kept_decimal"
    form: Form = Form.DECIMAL
    clock: bool = False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.data.get("keep_decimals"):
            for number in numbers_in(text, request):
                if number.fraction is None:
                    continue
                if may_be_clock(number) if self.clock else (
                        len(number.fraction) == 3 or (number.end < len(text) and text[number.end].isalpha())):
                    yield Span(number.start, number.end, Form.DECIMAL, number.amount(), recognizer=self.name,
                               keep=True)


@dataclass(frozen=True)
class KeptCommaTime:
    """A number with a decimal comma right after a word of `time_words`, as `ore 15,00` and `dalle ore 8,30`, stays
    as written when it may be a clock time. A clock time reads only with a mark of `clock_marks`, and no source gives
    the comma as a mark of the clock."""
    name: str = "kept_comma_time"
    form: Form = Form.DECIMAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in numbers_in(text, request):
            if (may_be_clock(number) and text[number.end - 3] == ","
                    and word_before(text, number.start).lower() in request.data["time_words"]):
                yield Span(number.start, number.end, Form.DECIMAL, number.amount(), recognizer=self.name, keep=True)


@dataclass(frozen=True)
class KeptApostrophe:
    """An acute accent (U+00B4) or a grave accent (U+0060) next to a letter stays as written: Italian writes an accent
    on its vowel, never as a mark of its own, so the mark stands for the apostrophe of an elision or a truncation, as
    in `l´Italia` or `Fra´ Giuseppe`, or for a quotation mark, as in `´Umbertì´`."""
    name: str = "kept_apostrophe"
    form: Form = Form.SYMBOL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in re.finditer(r"(?<=[^\W\d_])[´`]|[´`](?=[^\W\d_])", text):
            yield Span(match.start(), match.end(), Form.SYMBOL, FrozenMap({"symbol": match[0]}),
                       recognizer=self.name, keep=True)


@dataclass(frozen=True)
class KeptSign:
    """A sign of `sign_words` right after an opening bracket, then one space and a decimal or a number with a mark
    after it, as in `(- 2,8%)`, stays as written with the number and the form that the number starts: the space parts
    the sign from the number, so the sign may be a minus or a dash. So does a whole number with one word or symbol
    after it and before the closing bracket, as in `(- 9 km)`. A whole number alone, as in `(+ 2)`, reads."""
    name: str = "kept_sign"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        signs = "".join(request.data["sign_words"]) + "−"
        for match in re.finditer(rf"\(([{re.escape(signs)}]) ([0-9]+(?:[.,][0-9]+)*)", text):
            end = match.end()
            while end < len(text) and not text[end].isspace() and text[end] not in ")]":
                end += 1
            end = match.start(1) + len(text[match.start(1):end].rstrip(".,;:!?"))
            if end == match.end() and match[2].isdigit():
                measure = WORD_BEFORE_BRACKET.match(text, end)
                if measure is None:
                    continue
                end = measure.end() - 1
            yield Span(match.start(1), end, Form.CARDINAL,
                       FrozenMap({"digits": match[2], "sign": "", "lead": "",
                                  "script": "Latn"}), recognizer=self.name, keep=True)


@dataclass(frozen=True)
class PairOperand:
    """A slash pair, one space, an operator of `operators`, one space and a whole number, as in `3/6 + 2`: the pair
    stays as written, and the operator and the number read, "3/6 più due"."""
    name: str = "pair_operand"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in pair_operands(text):
            yield Span(match.start(3), match.end(), Form.CARDINAL,
                       FrozenMap({"digits": match[4], "sign": "", "lead": "",
                                  "script": "Latn"}), recognizer=f"{self.name}:{match[3][0]}")


@dataclass(frozen=True)
class KeptPair:
    """The slash pair of `PairOperand` stays as written."""
    name: str = "kept_pair"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in pair_operands(text):
            yield Span(match.start(), match.end(2), Form.FRACTION,
                       FrozenMap({"whole": "", "numerator": match[1], "denominator": match[2], "sign": ""}),
                       recognizer=self.name, keep=True)


@dataclass(frozen=True)
class DateNamed:
    """`25 dicembre`, `1 maggio`, `1° maggio`: a day, one space and a month name of chronologia. Only 1 takes
    the degree sign. A year after the month reads as a cardinal, which is the form of `spoken_year`. Day 1 after an
    elided article, as in `dall'1 maggio`, takes the recognizer name `date_named:elided`, and with the degree sign
    it stays as written."""
    name: str = "date_named"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        months = month_names(request.variety.tag)
        for number in numbers_in(text, request):
            if (number.sign or number.fraction is not None or number.end - number.start > 2
                    or (number.start and is_word_char(text[number.start - 1]))):
                continue
            end = number.end + (number.integer == "1" and text[number.end:number.end + 1] == "°")
            word = "".join(takewhile(str.isalpha, text[end + 1:])) if text.startswith(" ", end) else ""
            if word not in months:
                continue
            stop = end + 1 + len(word)
            day, month = int(number.integer), months.index(word) + 1
            if is_bounded(text, number.start, stop) and is_valid(None, month, day):
                elided = day == 1 and text[number.start - 1:number.start] in ("'", "’")
                yield Span(number.start, stop, Form.DATE,
                           FrozenMap({"year": None, "month": month, "day": day, "month_written": "name", "era": ""}),
                           recognizer=f"{self.name}:elided" if elided else self.name, keep=elided and end > number.end)


@dataclass(frozen=True)
class DateNumeric(CoreDateNumeric):
    """The numeric dates of the core. Day 1 after an elided article, as in `l'1/2/2003`, takes the recognizer name
    `date_numeric:elided`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            if span.fields["day"] == 1 and text[span.start - 1:span.start] in ("'", "’"):
                span = replace(span, recognizer=f"{self.name}:elided")
            yield span


DATE_NUMBERS = re.compile(r"([0-9]{1,4})([/.\- ])([0-9]{1,4})(?:([/.\- ])([0-9]{1,4}))?")
DATE_FIELDS = {"month_written": "digits", "era": ""}


def stands_alone(text: str, start: int, end: int) -> bool:
    """Whether text[start:end] has no word character on either side, no digit and separator before it and no
    separator and digit after it."""
    before, after = text[max(start - 2, 0):start], text[end:end + 2]
    return (is_bounded(text, start, end)
            and not (len(before) == 2 and before[0].isdigit() and before[1] in "/.,- ")
            and not (len(after) == 2 and after[0] in "/.,-" and after[1].isdigit()))


@dataclass(frozen=True)
class DateNumbers:
    """With `numeric_date="numbers"`, a date that reads as its numbers in the order written. The span keeps the
    numbers as written, in the fields `day`, `month` and `year`.

    - Three numbers that a full stop, a hyphen or a slash parts, in the order of `date_order`, with a 2-digit or a
      4-digit year: `08/04/2026`, `21.04.2026`, `8-4-26`.
    - Three numbers that a space parts, with a year of 1000 to 2999, as `09 6 2026`, unless a word of `no_date_words`
      comes before them or a space and a digit follow them, as in a telephone number.
    - A month of 2 digits and a year of 1000 to 2999, as `03/2026`.
    - A day and a month with no year, as `20-7`, after a word of `date_cues` or with a month that starts with
      `0`. A pair that a full stop parts needs the cue, because `alle 08.04` is a clock time. A pair of `kept_day_months`, a pair before a form of di of `of_words` and a pair before a word of
      `no_date_after`, a month name or a unit stay as written, as in `il 3/4 di litro`, `del 5-6 volte` and `del
      2-3 giugno`. A pair that a hyphen parts needs a cue of `date_cues_dash`."""
    name: str = "date_numbers"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.numeric_date != "numbers":
            return
        data, order = request.data, request.params.date_order
        for match in DATE_NUMBERS.finditer(text):
            first, sep, second, sep_after, third = match.groups()
            start, end = match.span()
            if sep_after != sep:
                third, end = None, match.end(3)
            if not stands_alone(text, start, end):
                continue
            if third is not None:
                parts = dict(zip(order, (first, second, third)))
                day, month, year = parts["D"], parts["M"], parts["Y"]
                if sep == " ":
                    year_fits = len(year) == 4 and 1000 <= int(year) <= 2999 and not text[end:end + 2].strip().isdigit()
                    year_fits = year_fits and word_before(text, start).lower() not in data["no_date_words"]
                else:
                    year_fits = len(year) in (2, 4)
                valid = year_fits and len(day) <= 2 and len(month) <= 2 and is_valid(None, int(month), int(day))
                written = order
            elif sep == " ":
                continue
            elif len(first) == 2 and len(second) == 4:
                day, month, year, written = "", first, second, "MY"
                valid = 1 <= int(month) <= 12 and 1000 <= int(year) <= 2999
            elif len(first) <= 2 and len(second) <= 2:
                written = order.replace("Y", "")
                parts = dict(zip(written, (first, second)))
                day, month, year = parts["D"], parts["M"], ""
                after = text[end:].split(" ", 2)
                of_phrase = len(after) == 3 and not after[0] and after[1] in data["of_words"] and after[2][:1].isalpha()
                symbols = (*data["unit_symbols"], *data["unit_aliases"])
                rest = text[end + text.startswith(" ", end):].lower()
                counted = any(rest.startswith(word) and not rest[len(word):len(word) + 1].isalpha()
                              for word in after_date_words(request.variety.tag, tuple(data["no_date_after"]), symbols))
                cues = data["date_cues_dash"] if sep == "-" else data["date_cues"]
                cued = sep != "." and month[0] == "0" and len(month) == 2 or cue_before(text, start).lower() in cues
                valid = (is_valid(None, int(month), int(day)) and cued and not of_phrase and not counted
                         and match[0] not in data["kept_day_months"])
            else:
                continue
            if valid:
                yield Span(start, end, Form.DATE,
                           FrozenMap({"year": year, "month": month, "day": day, "written_order": written,
                                      **DATE_FIELDS}), recognizer=self.name)


ALNUM_RUN = re.compile("[A-Za-z0-9]+")
CODE_PART = re.compile("([A-Za-z])|([0-9]+)")
CODE_TAIL = re.compile(",[0-9]{1,2}")
CODE_GAPS = (" - ", "- ", " -", "-", " ")


def is_letter_code(run: str) -> bool:
    """Whether the run is single letters and digit runs, with at least one of each: `A4`, `3D`, `B2B`, `H1N1`."""
    digits = [char.isdigit() for char in run]
    return any(digits) and not all(digits) and all(a or b for a, b in zip(digits, digits[1:]))


def joins_numbers(code: str, marks: frozenset[str]) -> bool:
    """Whether the code is a digit run, one letter of `marks` and a digit run, as `15h30` and `3x2`."""
    head = code.rstrip("0123456789")
    return len(head) < len(code) and len(head) > 1 and head.lstrip("0123456789") in marks


ADDRESS_MARKS = frozenset("#@_/\\")
ADDRESS_STOPS = frozenset(".:")


def in_address(text: str, start: int, end: int) -> bool:
    """Whether text[start:end] is part of an e-mail address, a link, a hex colour, a hashtag or a name with `_`."""
    before, after = text[start - 1:start], text[end:end + 1]
    return (before in ADDRESS_MARKS or after in ADDRESS_MARKS
            or before in ADDRESS_STOPS and text[start - 2:start - 1].isalnum()
            or after in ADDRESS_STOPS and text[end + 1:end + 2].isalnum())


@dataclass(frozen=True)
class LetterCode:
    """With `letter_code="names"` or `"letters"`, a token of single letters and digit runs, as `L4`, `3D`, `B2B` and
    `b800`, as words of its own, and a run of such tokens that a hyphen or a space parts, as `L4-L5` and `l5 s1`. A
    token of a letter of `letter_code_letters` and 1 or 2 digits may take a comma and 1 or 2 digits more, as `L4,5`;
    any other token before a comma and a digit stays as written, and so does a token that belongs to an e-mail
    address, a link, a hex colour, a hashtag or a name with `_`. A digit run, a letter of `unit_symbols` or
    `dimension_marks`, and a digit run stay as written, as `15h30` and `3x2`. The span keeps the run as written in
    the field `key`."""
    name: str = "letter_code"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.letter_code == "written":
            return
        marked = frozenset(request.data["letter_code_letters"])
        joiners = frozenset((*request.data["unit_symbols"], *request.data["dimension_marks"]))
        run = None
        for match in ALNUM_RUN.finditer(text):
            start, end = match.span()
            code = match[0]
            if not is_letter_code(code) or joins_numbers(code, joiners):
                continue
            tail = CODE_TAIL.match(text, end)
            if tail and len(code) <= 3 and code[0].lower() in marked and code[1:].isdigit():
                end = tail.end()
            if (not is_bounded(text, start, end) or in_address(text, start, end)
                    or text[end:end + 1] == "," and text[end + 1:end + 2].isdigit()):
                continue
            if run and text[run[1]:start] in CODE_GAPS:
                run = run[0], end
                continue
            if run:
                yield self.span(text, *run)
            run = start, end
        if run:
            yield self.span(text, *run)

    def span(self, text: str, start: int, end: int) -> Span:
        return Span(start, end, Form.ABBREVIATION, FrozenMap({"key": text[start:end]}), recognizer=self.name)


UNIT_RANGE = re.compile("[0-9]+(?:[.,][0-9]+)*[-–][0-9]+(?:[.,][0-9]+)*")
DOT_DECIMAL = re.compile("[0-9]+[.][0-9]+")


@dataclass(frozen=True)
class UnitRange:
    """Two numbers that a hyphen or an en dash joins with no space, and a unit after one space, as `2-3 mm`: a
    measure whose numbers read one after the other and whose unit agrees with the second. A word of `range_words` or
    the plural name of a unit symbol after the pair, as `2-3 giorni`, stays as written and the numbers read one after
    the other. A bare pair of whole numbers with no unit or word reads the same way (`bare`). A third number, a sign
    before the pair and a letter or a digit that touches the pair stay as written."""
    name: str = "unit_range"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        gaps = tuple(gap for gap in number_gaps(request.data) if gap)
        for match in UNIT_RANGE.finditer(text):
            start, end = match.span()
            if not stands_alone(text, start, end) or start and text[start - 1] in "-–+−":
                continue
            ends = [numbers_in(part, request) for part in re.split("[-–]", match[0])]
            if any(len(found) != 1 or found[0].sign for found in ends):
                continue
            low, high = ends[0][0], ends[1][0]
            unit = unit_after_number(text, end, high.fraction is not None, request, gaps)
            if unit is not None:
                symbol, stop, suffix = unit
                yield Span(start, stop, Form.MEASURE,
                           FrozenMap({"amount": (low.amount(), high.amount()), "relation": "range", "unit": symbol,
                                      "suffix": suffix}), recognizer=self.name)
            elif self.reads_word(text, end, request) or self.bare(text, start, end, match[0], request):
                yield Span(start, end, Form.MEASURE,
                           FrozenMap({"amount": (low.amount(), high.amount()), "relation": "range", "unit": ""}),
                           recognizer=self.name)

    @staticmethod
    def bare(text: str, start: int, end: int, written: str, request: Request) -> bool:
        """Whether text[start:end] is a bare range of two whole numbers, as `2012-2014`, `3-4` and the score `5-0`,
        with no unit or word of `range_words` after it. An end with more than four digits or a leading zero, and a pair after a word of
        `phone_words`, or one of the two words before it in `code_words`, may be part of a code or a telephone number, a month name after the pair makes it a date, and a pair that can be a day and a month after
        a cue of `date_cues` or a weekday may be a date, so each stays as written."""
        ends = re.split("[-–]", written)
        if not all(end_.isdigit() and len(end_) <= 4 and (end_ == "0" or end_[0] != "0") for end_ in ends):
            return False
        following = "".join(takewhile(str.isalpha, text[end + 1:])).lower() if text.startswith(" ", end) else ""
        before = word_before(text, start).lower()
        last_two = {word.strip("()[]:;,\"'«»") for word in text[:start].lower().split()[-2:]}
        if (following in month_names(request.variety.tag) or before in request.data["phone_words"]
                or last_two & set(request.data["code_words"])):
            return False
        return not ((cue_before(text, start).lower() in request.data["date_cues"] or before in request.data["weekdays"])
                    and is_valid(None, int(ends[1]), int(ends[0])))

    @staticmethod
    def reads_word(text: str, end: int, request: Request) -> bool:
        """Whether one space and a word of `range_words` or the plural name of a unit symbol follow text[:end]."""
        word = "".join(takewhile(str.isalpha, text[end + 1:])) if text.startswith(" ", end) else ""
        if not word or not is_bounded(text, end + 1, end + 1 + len(word)):
            return False
        symbols = (*request.data["unit_symbols"], *request.data["unit_aliases"])
        return word in request.data["range_words"] or any(
            unit_reading(request, symbol, "other")[0] == f"{{0}} {word}" for symbol in symbols)


@dataclass(frozen=True)
class DotDecimal:
    """With `decimal_fraction="number"`, `3.4` reads as `3,4` does, where the point is no decimal mark of the
    variety. With `measure`, the recognizer reads such a number and the unit after it, as `3.4 mm`. Three digits
    after the point may be a thousands group, and a first group with a leading zero or a digit after a space may be
    part of a telephone number, so each stays as written. So do a pair with a sign of `symbols` after it, a pair
    after a currency sign (not a currency word), a pair after a word of `date_cues` or `version_words`, a section
    number at the start of a line before a capital letter, and a number that a letter, a digit or another group of
    digits touches."""
    name: str = "dot_decimal"
    form: Form = Form.DECIMAL
    measure: bool = False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.decimal_fraction != "number":
            return
        parsed = {number.start for number in numbers_in(text, request) if number.fraction is not None}
        for match in DOT_DECIMAL.finditer(text):
            start, end = match.span()
            integer, fraction = match[0].split(".")
            number = Number(start, end, "", integer, fraction, "Latn")
            if (start in parsed or len(fraction) == 3 or len(integer) > 1 and integer[0] == "0"
                    or text[end:end + 1] == " " and text[end + 1:end + 2].isdigit() or not stands_alone(text, start, end)):
                continue
            unit = unit_after_number(text, end, True, request)
            if self.measure:
                if unit is not None:
                    symbol, stop, suffix = unit
                    yield Span(start, stop, Form.MEASURE,
                               FrozenMap({"amount": number.amount(), "relation": "", "unit": symbol,
                                          "suffix": suffix}), recognizer=self.name)
                continue
            sign = start
            while sign and text[sign - 1] in " \u00a0":
                sign -= 1
            before = text[sign - 1] if sign else ""
            heading = not text[:start].rsplit("\n", 1)[-1].strip(" \t") and text.startswith(" ", end) \
                and text[end + 1:end + 2].isupper()
            cue = cue_before(text, start).lower()
            if (unit is None and text[end:].lstrip(" \u00a0")[:1] not in request.data["symbols"] and not heading
                    and request.data["symbols"].get(before) != "money"
                    and cue not in request.data["date_cues"] and cue not in request.data["version_words"]):
                yield Span(start, end, Form.DECIMAL, number.amount(), recognizer=self.name)


@dataclass(frozen=True)
class DimensionMark:
    """A mark of `dimension_marks` with one space on each side, between two numbers or two measures, as in
    `3 cm x 2 cm` and `3 x 2`: it reads as the `dimension_word`. A mark with no number or measure on one side, as in
    `raggi x`, stays as written."""
    name: str = "dimension_mark"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        numbers = numbers_in(text, request)
        ends = {number.end for number in numbers}
        ends.update(span.end for measure in (SHARED["measure"], SHARED["word_measure"])
                    for span in measure.find(text, tokens, request))
        starts = {number.start for number in numbers}
        for mark in request.data["dimension_marks"]:
            for match in re.finditer(f" {re.escape(mark)} ", text):
                if match.start() in ends and match.end() in starts:
                    yield Span(match.start() + 1, match.end() - 1, Form.ABBREVIATION, FrozenMap({"key": mark}),
                               recognizer=self.name)


@lru_cache(maxsize=4)
def glued_dimension_pattern(marks: tuple[str, ...]) -> re.Pattern:
    """Two or more digit runs that a mark of `dimension_marks` joins with no space."""
    mark = "|".join(re.escape(mark) for mark in marks)
    return re.compile(f"[0-9]+(?:(?:{mark})[0-9]+)+")


@dataclass(frozen=True)
class GluedDimension:
    """`10x15`, `10×15x20`: digit runs that a mark of `dimension_marks` joins, with no unit, read with the
    `dimension_word`. A run with a leading zero, as in `0x10` and `007x3`, a letter or a sign that touches the
    pair, as in `a3x2`, `1920x1080p` and `10-15x20`, and a decimal next to it stay as written."""
    name: str = "glued_dimension"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in glued_dimension_pattern(tuple(request.data["dimension_marks"])).finditer(text):
            start, end = match.span()
            parts = re.split("[^0-9]+", match[0])
            if (stands_alone(text, start, end) and not any(part[0] == "0" and len(part) > 1 for part in parts)
                    and parts[0] != "0" and all(bounded_integer(part) is not None for part in parts)):
                yield Span(start, end, Form.ABBREVIATION, FrozenMap({"key": match[0]}),
                           recognizer=self.name)


@dataclass(frozen=True)
class DateDayMonth:
    """`il 13/11`, `dal 22/02`, `al 25/12`: a day above 12, a slash and a month 1 to 12 right after a word of
    `date_words`, a definite article or a preposition joined with one, read as a date with no year. A day of 12 or
    below may be a fraction, a time signature, a day range or a rating (`Il 3/4 è una frazione`, `il 4/4`, `del 3/4
    luglio`, `il 5/10 in pagella`), so in that place a pair with such a day stays as written, and so does a pair of
    `kept_day_months`, as `24/7`. Before a form of di of `of_words` and a word, as in `il 31/12 del quinto anno`, the
    pair stays as written too."""
    name: str = "date_day_month"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in re.finditer(r"(?<![0-9/])([0-9]{1,2})/([0-9]{1,2})(?![0-9/])", text):
            start, end = match.span()
            word = cue_before(text, start)
            day, month = int(match[1]), int(match[2])
            after = text[end:].split(" ", 2)
            kept = (day <= 12 or match[0] in request.data["kept_day_months"]
                    or (text.startswith(" ", end) and len(after) == 3 and after[1] in request.data["of_words"]
                        and after[2][:1].isalpha()))
            if (word.lower() in request.data["date_words"] and is_bounded(text, start, end)
                    and is_valid(None, month, day)):
                yield Span(start, end, Form.DATE,
                           FrozenMap({"year": None, "month": month, "day": day, "month_written": "digits",
                                      "era": ""}), recognizer=self.name,
                           keep=kept)


ELISION_MARKS = "'\u2019"
_ELIDED_ONE = re.compile("[A-Za-z]+['\u2019]1[:.][0-9][0-9]")


@dataclass(frozen=True)
class Clock(TimeClock):
    """The clock times of the core, with `:` or `.` between the hour and the minutes and a word of `time_words`
    before them. A word of `time_articles` with a form for the hour, right before a whole hour 0 or 12 or before the
    hour 1, joins the span with its space in the field `prefix`: `alle 12:00`, `alle 1:30`. The elided form of the
    hour 1 in `time_articles`, written onto the digit with `'` or `’`, is evidence by itself and joins the span with
    no space, as in `È l'1:30` and `all’1.15`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        elided = {forms["1"].lower() for forms in request.data["time_articles"].values() if "1" in forms}
        for match in _ELIDED_ONE.finditer(fold_digits(text)):
            start, end = match.span()
            word = match.group()[:match.group().index("1")]
            if ((start and is_word_char(text[start - 1])) or (end < len(text) and is_word_char(text[end]))
                    or word[:-1].lower() + "'" not in elided or int(match.group()[-2:]) > 59):
                continue
            yield Span(start, end, Form.TIME,
                       FrozenMap({"hour": 1, "minute": int(match.group()[-2:]), "second": None, "period": None,
                                  "prefix": text[start:start + len(word)]}), recognizer=self.name)
        for span in super().find(text, tokens, request):
            fields = span.fields
            hour = day_hour(fields["hour"], fields["period"])
            word = word_before(text, span.start)
            forms = request.data["time_articles"].get(word.lower(), {})
            if str(hour) in forms and (hour == 1 or (fields["minute"] == 0 and not fields["second"])):
                yield replace(span, start=span.start - len(word) - 1,
                              fields=FrozenMap({**fields, "prefix": text[span.start - len(word) - 1:span.start]}))
            else:
                yield span


@dataclass(frozen=True)
class ZeroPadded:
    """With `leading_zeros="digits"`, a run of 2 to 4 digits that starts with `0` and that no mark joins to another
    digit, as `06` in `il 06 del mese`. By default such a run stays as written."""
    name: str = "zero_padded"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.leading_zeros != "digits":
            return
        for number in numbers_in(text, request):
            written = text[number.start:number.end]
            if written.isdecimal() and 2 <= len(written) <= 4 and written[0] == "0" \
                    and is_bounded(text, number.start, number.end):
                yield Span(number.start, number.end, Form.CARDINAL,
                           FrozenMap({"digits": written, "sign": "", "lead": "",
                                      "script": number.script}), recognizer=self.name)


def ordinal_fits(text: str, number: Number, mark: str, request: Request) -> bool:
    """`1º`, `2ª`: a mark of the `ordinal_marks` table. A mark of `noun_ordinal_marks` makes an ordinal only before
    one space and a noun of `ordinal_nouns`, as in `3° piano` and `21° secolo`: in other places it is the degree sign
    of an angle or a coordinate, as in `46° nord`. A suffix of `glued_ordinal_suffixes` makes an ordinal from 11 on,
    as in `26esimo`. A suffix of `age_suffixes` makes an age adjective from 11 to 99, as in `25enne`; a number that
    ends in 3, as `23enne`, stays as written, because no source gives its form."""
    data = request.data
    value = bounded_integer(number.integer) or 0
    if mark in data["glued_ordinal_suffixes"]:
        return value > 10
    if mark in data["age_suffixes"]:
        return 10 < value < 100 and value % 10 != 3
    if mark not in data["noun_ordinal_marks"]:
        return True
    word = "".join(takewhile(str.isalpha, text[number.end + 2:]))
    return text.startswith(" ", number.end + 1) and word in data["ordinal_nouns"]


LANGUAGE = LanguageSpec(
    code="it",
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], DateNumbers(), Telephone(declines=True, plans=PLANS), KeptSign(), DateNamed(), DateDayMonth(),
                 DateNumeric(), Clock(), Telephone(plans=PLANS), KeptDecimal(), SHARED["money"],
                 SHARED["kept_money"], SHARED["percent"], UnitRange(), DotDecimal(name="dot_measure", form=Form.MEASURE, measure=True),
                 SHARED["measure"],
                 SHARED["word_measure"], UnitFirstMeasure(stop=True),
                 KeptPair(), PairOperand(), SHARED["expression"], DimensionMark(), GluedDimension(), SHARED["fraction"],
                 OrdinalMark(accept=ordinal_fits, tables=("ordinal_marks", "noun_ordinal_marks", "glued_ordinal_suffixes", "age_suffixes")), SHARED["roman"],
                 Abbreviation(), LetterCode(), KeptDecimal(name="kept_clock", clock=True),
                 KeptCommaTime(),
                 DotDecimal(), SHARED["decimal"], BeforeWord(), ZeroPadded(), SHARED["cardinal"], SHARED["emoji"], KeptApostrophe(),
                 SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.DATE: speak_date, Form.TIME: speak_time, Form.MONEY: speak_money,
        Form.PERCENT: speak_percent, Form.MEASURE: speak_measure, Form.EXPRESSION: speak_expression,
        Form.FRACTION: speak_fraction, Form.ORDINAL: speak_ordinal, Form.ROMAN: speak_roman,
        Form.ABBREVIATION: speak_abbreviation,
        Form.DECIMAL: speak_decimal, Form.CARDINAL: speak_cardinal, Form.SYMBOL: speak_symbol, Form.EMOJI: speak_emoji,
        Form.TELEPHONE: speak_telephone,
    },
    writers=("numtag", parsers.DATES),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER},
    attach=drop_affixes,  # the one prefix, a word of `time_articles` before a time, is a word of the time reading
    genders=frozenset({M, F}),
    default_gender=M,
    context_words=True,
    options={"date_order": frozenset({"DMY", "MDY", "YMD"}), "clock": frozenset({"24h"}),
             "default_gender": frozenset({"masculine", "feminine"}), "phone_regions": frozenset(PLANS),
             "leading_zeros": frozenset({"written", "digits"}), "numeric_date": frozenset({"date", "numbers"}),
             "letter_code": frozenset({"written", "names", "letters"}),
             "decimal_fraction": frozenset({"digits", "number"}), "punctuation": frozenset({"written", "spoken"})},
    not_applicable=frozenset(OPTIONS) - {"date_order", "clock", "default_gender", "phone_regions", *READING_OPTIONS} | {"unit_names", "label_numbers"},
)
