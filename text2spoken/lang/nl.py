"""Dutch: nl-NL, the default variety, nl-BE and nl-SR.

The module reads cardinals, ordinals, decimals, fractions, percentages, expressions, units, currencies, symbols,
titles, abbreviations, the Roman numerals of rulers, years, clock times and telephone numbers. Number words come
from numtag, dates from chronologia, and unit, currency and symbol names from CLDR 49. The comma is the decimal mark
and the full stop is the group mark.

The rules and their sources are in docs/languages/nl.md.
"""
from __future__ import annotations

import re
import unicodedata
from bisect import bisect_left
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace

from text2spoken.core.currencies import currency_name, currency_symbols, currency_table
from text2spoken.core.language import LanguageSpec, Request, Variety, drop_affixes, plural_category
from text2spoken.core.letters import Letters, reading, speak_letters
from text2spoken.core.numbers import GROUP_SPACES, SIGNS, THIN_SPACES, Number, written_amount
from text2spoken.core.recognizers import (PHONE_PLANS, SHARED, SPACE_GROUPS, VULGAR_FRACTIONS, Fraction, OrdinalMark,
                                          Telephone, TimeClock, amount_words, digit_run_matches,
                                          numbers_in, signed, speak_abbreviation, speak_cardinal, speak_decimal,
                                          speak_expression, speak_lexicon, speak_ordinal, speak_percent,
                                          speak_spoken_date, speak_telephone)
from text2spoken.core.recognizers import Abbreviation as CoreAbbreviation
from text2spoken.core.recognizers import Measure, Money as CoreMoney, speak_fraction as core_speak_fraction
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core import parsers
from text2spoken.core.spellers import NumtagSpeller, RbnfSpeller, bounded_integer, spell_digits
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.tokens import Token, digit_script, fold_digits, is_bounded, is_word_char, one_digit_set
from text2spoken.core.units import unit_reading, units_at
from text2spoken.errors import DeclinedReading
from text2spoken.params import DEFAULT_FORMS, OPTIONS, FrozenMap, Form, freeze

RATE_SIGNS = ("%", "\u2030")
"""The percent sign and the per mille sign."""

LIST_AFTER = re.compile(r"([ ]*[,/&\u2013-][ ]*|[ ]+(en|of|tot|t/m)[ ]+)[IVX]+")
"""A second Roman numeral that a list mark or word joins to the numeral of a ruler, as in `Willem I, II en III`."""

_VULGAR_CHARS = "".join(VULGAR_FRACTIONS)
VULGAR = re.compile(f"⅟[0-9]*|[{_VULGAR_CHARS}]")
NUMBER_AFTER = re.compile(f"[ \u00a0\u202f]*[-+\u2212€$£¥(]*[ \u00a0\u202f]?[0-9⅟{_VULGAR_CHARS}]")
"""A number after a vulgar fraction, with a sign, a currency sign or a bracket before it or none."""
WALL = "qqq"

FRACTION_ONE = "een"
"""The numerator 1 of a fraction, as Onze Taal writes "een derde"."""

WHOLE_AMOUNT_MARKS = (",--", ",–", ",-")
"""The comma and the dash after a whole amount in euros, as in `€ 5,–`, where two hyphens or one also type the
dash."""

WORD_JOINERS = "'\u2019-\u2010"
"""The apostrophe, the right single quotation mark, the hyphen-minus and the hyphen, which join a suffix or a second
word to a word, as in `euro's` and `euro-cent`."""

DIGIT_BEFORE = re.compile("[0-9][ \u00a0\u202f/:.,–-]?$")
DIGIT_AFTER = re.compile("[ \u00a0\u202f/:.,–-]?[0-9]")
"""A digit run that continues a number of groups after one space or one mark, as in a phone number."""

_DATE_MIDDLE = "(?:/[0-9]{1,2}/|[.][0-9]{1,2}[.]|-[0-9]{1,2}-)"
DATE_SHAPE = re.compile(f"[0-9]{{1,2}}{_DATE_MIDDLE}[0-9]{{4}}|[0-9]{{4}}{_DATE_MIDDLE}[0-9]{{1,2}}")
"""The shape of a numeric date, as `12-03-2024` and `2024-03-12`."""

KEPT_GROUPS = re.compile(f"[0-9]{{1,3}}(?:[{GROUP_SPACES}][0-9]{{3}})+"
                         f"(?:,[0-9]{{1,3}}(?:[{GROUP_SPACES}][0-9]{{1,3}})*)?"
                         f"|[0-9]+,[0-9]{{3}}(?:[{GROUP_SPACES}][0-9]{{1,3}})+")
"""`SPACE_GROUPS` with groups of one to three digits after the decimal comma, as in `830 333,66 4 000 000`. Such a
run is one number or two, so `KeptGroups` keeps it whole: a part read alone, as `4` of `4 000 000`, leaves the other
groups as written, and a say-as `telephone` reads them on a second pass."""

_CODAS = [*"bcdfghjklmnprstvwxz", "bb", "cc", "dd", "ff", "gg", "ll", "mm", "nn", "pp", "rr", "ss", "tt", "zz",
          "ch", "gh", "sh", "th", "ck", "sj", "bt", "ct", "dt", "fd", "ft", "gd", "ght", "gt", "kt", "md", "mf", "mp", "mt",
          "nc", "nd", "ng", "nk", "nt", "pt", "rb", "rc", "rd", "rf", "rg", "rk", "rl", "rm", "rn", "rp", "rt", "rw",
          "lb", "lch", "ld", "lf", "lg", "lk", "lm", "lp", "ls", "lt", "ms", "ns", "ks", "ps", "ts", "rs", "fs", "gs",
          "ds", "sd", "sk", "sp", "st", "wn", "cht", "sch", "tch", "nch", "rch", "nck", "nct", "mbt", "mpt", "ndt",
          "ngd", "ngt", "nkt", "rdt", "rft", "rgd", "rgt", "rkt", "rmd", "rmt", "rnt", "rpt", "rsd", "nsd", "lfd",
          "lgd", "lgt", "lft", "ldt", "lmd", "lmt", "lpt", "rfd", "mst", "kst", "lst", "fst", "nst", "rst", "tst", "ckt",
          "lkt", "ncht", "sht", "xt", "lx", "nx", "rx"]
LETTER_CODAS = sorted({*_CODAS,
                       *(coda + "t" for coda in _CODAS if coda[-1] not in "dt"),
                       *(coda + end for coda in _CODAS for end in ("s", "st") if coda[-1] != "s")})
"""The syllable codas of the `LETTERS` form: those of `_CODAS`, each with the t of a verb form, as in `burcht`, and
each with the s or the st that a word adds, as in `werelds` and `vondst`."""

_LETTER_NAMES = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    "aa", "bee", "cee", "dee", "ee", "ef", "gee", "haa", "ie", "jee", "kaa", "el", "em", "enn", "oo", "pee", "kuu",
    "err", "es", "tee", "uu", "vee", "wee", "iks", "Griekse ij", "zet")))
_MARKED = (("accent aigu", "aá eé ií oó uú"), ("accent grave", "aà eè iì oò uù"),
           ("accent circonflexe", "aâ eê iî oô uû"), ("trema", "aä eë iï oö uü"),
           ("cedille", "cç"), ("tilde", "nñ"))
"""Each mark and its letters, as pairs of the plain letter and the letter with the mark."""
_ROMAN_VALUES = {tens + unit: 10 * ten + one for ten, tens in enumerate(("", "X", "XX", "XXX"))
                 for one, unit in enumerate(("", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"))
                 if tens + unit}
_ROMAN = [numeral for numeral in _ROMAN_VALUES if len(numeral) > 1]
"""The Roman numerals from II to XXXIX. A numeral with L, C, D or M is left out, because `CD`, `CV` and `MC` are
initialisms."""

DATA = freeze({
    "number_marks": {"Latn": [{"decimal": ",", "group": "."}]},
    "sign_words": {"-": "min", "+": "plus"},
    "digit_words": ["nul", "één", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen"],
    "decimal_word": "komma",
    "decimal_break": ",",
    "mixed_word": "en",
    "mixed_half": {"other": "een half"},
    "leads": {"nr. ": "nummer", "Nr. ": "Nummer"},
    "ordinal_marks": ["ste", "de", "e"],
    "percent": {"signs": ["%"], "position": "after", "word": "procent"},
    "currency_symbols": ["EUR"],
    "currencies": {"JPY": {"symbols": ["¥"]}},
    "subunits": {"EUR": "cent"},
    "currency_words": {"euro": "EUR", "Euro": "EUR", "EURO": "EUR"},
    "defaults": {"date_order": "DMY"},
    "year_words": ["in het jaar", "anno"],
    "version_words": ["versie", "versies", "versienummer", "release", "v", "artikel", "artikelen", "art", "paragraaf", "§"],
    "year_prepositions": ["in", "sinds", "sedert", "uit", "van", "tussen", "rond", "omstreeks", "voor", "na", "tot",
                          "tot en met", "t/m", "vanaf", "begin", "eind", "medio", "jaar", "jaren", "zomer", "winter",
                          "herfst", "lente", "voorjaar", "najaar"],
    "year_range_marks": ["-", "–"],
    "year_range_word": "tot en met",
    "year_range_between": ["tussen", "tussen de", "tussen de jaren"],
    "year_range_between_word": "en",
    "year_range_blockers": ["pincode", "factuur", "model", "iso", "dossier", "uitslag", "stand", "score"],
    "year_range_endings": ["nummer", "code"],
    "month_abbreviations": {written: full for short, month in (
        ("jan", "januari"), ("feb", "februari"), ("febr", "februari"), ("mrt", "maart"), ("apr", "april"), ("jun", "juni"), ("jul", "juli"),
        ("aug", "augustus"), ("sep", "september"), ("sept", "september"), ("okt", "oktober"), ("nov", "november"),
        ("dec", "december")) for written, full in ((f"{short}.", month), (f"{short.title()}.", month.title()))},
    "count_words": ["man", "kind", "vrouw", "persoon", "stuk", "paar", "keer", "maal", "x", "jaar", "maand", "week",
                    "dag"],
    "measure_words": ["uur", "kwartier", "minuut", "seconde", "meter", "meters", "kilometer", "kilometers",
                      "centimeter", "millimeter", "mijl", "voet", "kilo", "kilogram", "gram", "ton", "liter", "liters",
                      "hectare", "watt", "volt", "dollar", "dollars", "euro's", "pond", "gulden", "frank", "franken",
                      "yen", "duizend", "miljoen", "miljoenen", "miljard"],
    "months": ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober",
               "november", "december"],
    "scales": {"miljoen": "miljoen", "miljard": "miljard"},
    "unit_symbols": ["kg", "g", "km", "m", "cm", "mm", "l", "ml"],
    "unit_aliases": {"km/h": "km/u", "KM": "km", "KG": "kg", "CM": "cm", "MM": "mm",
                     "KM/U": "km/u", "KM/H": "km/u"},
    "dimension_marks": ["x", "×"],
    "operators": {"+": "plus", "−": "min", "=": "is"},
    "patterns": {"expression": "[-−+]?[0-9]+(?: ?[+−=] ?[-−+]*[0-9]+)+"},
    "titles": {"ing.": "ingenieur", "Ing.": "Ingenieur"},
    "abbreviations": {"dr.": "doctor", "Dr.": "Doctor", "drs.": "doctorandus", "Drs.": "Doctorandus",
                      "ir.": "ingenieur", "Ir.": "Ingenieur", "prof.": "professor", "Prof.": "Professor",
                      "mr.": "meester", "dhr.": "de heer", "Dhr.": "De heer", "mevr.": "mevrouw", "Mevr.": "Mevrouw",
                      "bijv.": "bijvoorbeeld", "bv.": "bijvoorbeeld", "enz.": "enzovoort", "o.a.": "onder andere",
                      "d.w.z.": "dat wil zeggen", "i.p.v.": "in plaats van", "m.b.t.": "met betrekking tot",
                      "ca.": "circa", "evt.": "eventueel"},
    "sentence_final": ["enz.", "jan.", "feb.", "febr.", "mrt.", "apr.", "jun.", "jul.", "aug.", "sep.", "sept.", "okt.",
                       "nov.", "dec."],
    "final_titles": ["dr.", "Dr.", "drs.", "Drs.", "ir.", "Ir.", "ing.", "Ing.", "prof.", "Prof.", "mr."],
    "sentence_starters": ["Daarna", "Daarom", "Dat", "Dit", "En", "Er", "Het", "Hij", "Ik", "Je", "Jij", "Maar", "Nu",
                          "Ook", "Toen", "Wat", "Wij", "We", "Ze", "Zij", "Zijn"],
    "regnal_names": ["Albert", "Alexander", "Benedictus", "Bonifatius", "Boudewijn", "Christiaan", "Clemens",
                     "Edward", "Elisabeth", "Elizabeth", "Ferdinand", "Filip", "Filips", "Frans", "Frederik",
                     "George", "Gregorius", "Gustaaf", "Hendrik", "Innocentius", "Johannes", "Julius", "Karel",
                     "Leo", "Leopold", "Lodewijk", "Maximiliaan", "Napoleon", "Nicolaas", "Paulus", "Pius",
                     "Ramses", "Richard", "Rudolf", "Sixtus", "Urbanus", "Willem"],
    "cardinal_numerals": {"Willem": ["I", "II", "III"]},
    "titled_names": ["Frans"],
    "ruler_titles": ["keizer", "keizerin", "koning", "koningin", "paus"],
    "other_ranks": ["aartshertog", "graaf", "hertog", "keizer", "prins", "stadhouder"],
    "home_country": "Nederland",
    "verse_words": ["hoofdstuk", "vers", "verzen"],
    "street_words": ["laan", "lei", "plein", "straat"],
    "one_and_half_nouns": {"jaar": "anderhalf", "miljoen": "anderhalf", "uur": "anderhalf",
                           "bladzijde": "anderhalve", "maand": "anderhalve", "meter": "anderhalve",
                           "minuut": "anderhalve", "week": "anderhalve"},
    "number_abbreviations": {"blz.": "bladzijde"},
    "symbols": {"%": "percent", "€": "money", "$": "money", "£": "money", "¥": "money", "°": "measure",
                "×": "measure"},
    "phone_words": ["telefoon", "telefoonnummer", "tel", "gsm", "mobiel", "fax", "bel", "bellen", "opbellen",
                    "alarmnummer", "noodnummer"],
    "short_codes": ["101", "112"],
    "letter_names": {**_LETTER_NAMES, **{marked: f"{_LETTER_NAMES[plain]} {mark}"
                                         for mark, pairs in _MARKED for plain, marked in pairs.split()}},
    "unnamed_letters": "as_written",
    "letter_vowels": [*"aeiouyáàâäéèêëíìîïóòôöúùûü", "ij", "uw", "ew", "ow", "aw"],
    "letter_onsets": [*"bcdfghjklmnprstvwz",
                      *(first + "r" for first in "bcdgkptvwf"), *(first + "l" for first in "bcgkpvf"), "ch", "chr",
                      "chl", "kn", "sn", "gn", "fn", "pn", "sm", "sl", "sp", "st", "sk", "sc", "sch", "zw", "spr",
                      "spl", "str", "skr", "scr", "skl", "scl", "schr", "sh", "th", "thr", "ph", "qu", "ts", "tsj",
                      "pf", "ps", "ks", "pt", "kw", "tw", "dw", "tj", "gh", "wh", "sf", "sj", "sw", "squ", "gw", "kh", "rh", "zj", "pj", "ç", "ñ"],
    "letter_codas": LETTER_CODAS,
    "letter_runs": {**dict.fromkeys(("AAW", "ABS", "ADD", "AED", "AEK", "AEX", "AOV", "AOW", "AWW", "BLEU", "CAO",
                                     "CEO", "CIA", "CIZ", "COC", "DAC", "ECS", "EEG", "EHBO", "IAU", "ICAO", "ICT",
                                     "IMF", "IPA", "ISS", "IUGS", "MUP", "NAP", "NOS", "OVSE", "SOS", "SUV", "TIA",
                                     "URL", "UWV", "VAE", "VOF", "WAO", "WHO", "WOZ", "AZ", "EK", "EO", "EU", "OV", "WWW"),
                                    "letters"),
                    **dict.fromkeys(("FAQ", "IJ", "MEVR", "OK", "SERV", "HÉ", "HÈ", "ÉN", "ÓF", "TÉ", "ÍK", "ZÓ",
                                     "DÉ", "DÚ", "NÚ", "KSST", "HMPF", "TSK", *_ROMAN), "word"),
                    **dict.fromkeys(("AF", "AH", "AL", "DE", "EN", "ER", "GA", "HA", "HO", "IK", "IN", "JA", "JE",
                                     "IS", "ME", "NA", "NU", "OF", "OH", "OM", "OP", "TE", "UW", "WE", "ZE",
                                     "ZO"), "word"),
                    **dict.fromkeys(("BRR", "BRRR", "BRRRR", "GRR", "GRRR", "GRRRR", "HM", "HMM", "HMMM", "HMMMM", "MM",
                                     "MMM", "MMMM", "OW", "PFF", "PFFF", "PFFFF", "PSST", "PSSST", "PST", "SHH",
                                     "SHHH", "SSST", "SSSST", "SST", "TSS", "TSSS"), "word")},
    "letter_words": ["DE", "EN", "IN", "IS", "IK", "JE", "JA", "OP", "TE", "NU", "ZE", "ZO", "WE", "ER", "OM", "OF",
                     "ME", "UW", "NA", "GA", "AL", "AF", "OH", "IE", "PA", "MA", "AH", "UH", "EH", "LA", "HO", "HA",
                     "EX", "AT", "AS", "EL", "EI", "GO", "AI", "AU", "AM", "RE", "GE", "ET", "RA", "FI", "DU", "DO",
                     "MI", "SI", "VA", "OS", "OI", "KA", "MU", "PI", "BA", "HU", "UI", "NE", "PO", "ES", "MN", "MW", "VR", "ZN"],
    "letter_initialisms": ["adsl", "btw", "cao", "cc", "cd", "cfk", "cv", "dvd", "gps", "gsm", "hbo", "html", "http",
                           "ict", "isdn", "mbo", "nv", "pc", "pdf", "pvc", "sms", "tbc", "tv", "usb", "vof", "vwo",
                           "vzw", "wc", "zzp"],
    "list_links": ["en", "of"],
    "function_words": ["de", "naar"],
    "not_plurals": [
        "als", "alleen", "anders", "bovendien", "binnen", "boven", "buiten", "destijds", "dus", "een", "eens", "en",
        "ergens", "even", "geen", "geleden", "hen", "iets", "immers", "indien", "is", "jongstleden", "langs", "men",
        "meteen", "misschien", "nadien", "nergens", "niets", "onlangs", "ons", "pas", "reeds", "samen", "sinds",
        "sindsdien", "steeds", "straks", "tegen", "tijdens", "toen", "trouwens", "tussen", "volgens", "voordien",
        "wegens", "zelfs",
        "was", "waren", "zijn", "werden", "worden", "hadden", "hebben", "konden", "kunnen", "moesten", "moeten",
        "mochten", "mogen", "wilden", "willen", "zouden", "zullen", "kwamen", "komen", "gingen", "gaan", "kregen",
        "krijgen", "begonnen", "beginnen", "stonden", "staan", "lagen", "liggen", "zaten", "zitten", "bleven",
        "blijven", "vielen", "zagen", "gaven", "deden", "doen", "liepen", "vonden", "braken", "trokken", "brachten",
        "maakten", "woonden", "werkten", "speelden", "leefden", "stierven", "trouwden", "verhuisden", "openden",
        "sloten", "kozen", "wonnen", "schreven", "bouwden", "ontstonden",
        "geboren", "gestorven", "gekomen", "gegaan", "gevonden", "gegeven", "gebleven", "geworden", "gebroken",
        "gesloten", "gekozen", "geschreven", "gehouden", "genomen", "gezien", "gelopen", "gereden", "gestaan",
        "gelegen", "gezeten", "geslagen", "verscheen", "verdween", "scheen", "koos", "wees", "las", "rees", "verrees",
        "lees", "kies", "verhuis", "precies", "gratis", "links", "rechts", "dagelijks", "wekelijks", "jaarlijks", "gewonnen", "verloren", "verschenen", "verdwenen", "vertrokken", "verboden",
        "vergeten", "verkregen", "bevonden", "bezweken", "besloten", "betrokken", "ontstaan", "ontvangen",
        "ontslagen", "ontworpen", "overleden", "overgenomen", "overwonnen", "overgebleven", "opgenomen",
        "uitgegeven", "aangenomen", "afgesloten", "opgegraven",
        "namen", "haalden", "bereikten", "stemden", "heetten", "volgden", "probeerden", "geloofden", "stelden",
        "gebruikten", "leidden", "richtten", "betoogden", "weigerden", "zorgden", "vormden", "slaagden", "voorspelden",
        "steunden", "beloofden", "raakten", "reageerden", "behoorden", "veranderden", "creëerden", "voelden",
        "hoefden", "ontwikkelden", "deelden", "verwachtten", "stuitten", "daalden", "eisten", "verdienden", "toonden",
        "groeiden", "voerden", "vertelden", "veroorzaakten", "noemden", "ontdekten", "kondigden", "faalden",
        "beschikten", "ontmoetten", "beweerden", "onderzochten", "vertegenwoordigden", "ondertekenden", "antwoordden",
        "publiceerden", "introduceerden", "accepteerden", "stuurden", "dienden", "verklaarden", "concludeerden",
        "dreigden", "onderkenden", "rapporteerden", "negeerden", "meenden", "verkeerden", "leverden", "investeerden",
        "hoopten", "herinnerden", "klaagden", "waarschuwden", "legden", "begrepen", "wisten", "lieten", "leken",
        "dachten", "hielden", "zeiden", "vroegen", "stegen", "spraken", "bleken", "ontvingen", "riepen", "droegen",
        "hielpen", "vochten", "bestonden", "dwongen", "sloegen", "verlieten", "schoten", "keken", "bezaten",
        "sprongen", "joegen", "dronken", "kochten", "zochten", "streden", "drongen", "bezochten", "aten", "worstelden",
        "breidden", "hoorden", "onderstreepten", "keerden", "stortten", "opleverden", "benadrukten", "ondersteunden",
        "bevorderden", "kelderden", "lanceerden", "twijfelden", "betaalden", "behaalden", "beschouwden", "uitmaakten"],
    "clock_marks": [{"mark": ":", "seconds": True, "needs": "evidence"},
                    {"mark": ".", "seconds": False, "needs": "evidence"}],
    "time_suffixes": [" uur"],
    "time_words": ["om"],
    "time_leads": ["het is"],
    "time_vetoes": ["per", "procent", "procentpunt", "percent", "promille", "euro", "Euro", "EURO", "cent", "EUR",
                    "kg", "g", "km", "m", "cm", "mm", "l", "ml"],
    "phone_shapes": [],
    "phone_unit_shapes": [],
    "phone_kept_shapes": [],
    "no_phone_shapes": ["(?:1[0-9]{3}|20[0-9]{2})-(?:1[0-9]{3}|20[0-9]{2})", "[1-9][0-9]{0,2}(?:[.][0-9]{3})+",
                        "(?:1[0-9]{3}|20[0-9]{2})(?: (?:1[0-9]{3}|20[0-9]{2}))+",
                        "[1-9][0-9]{2} (?:1[0-9]{3}|20[0-9]{2})", "(?:1[0-9]{3}|20[0-9]{2}) [1-9][0-9]{2}"],
})

PLANS = FrozenMap({
    **PHONE_PLANS,
    "BE": FrozenMap({"country_code": "32", "trunk": "0", "lengths": (8, 9)}),
    "NL": FrozenMap({"country_code": "31", "trunk": "0", "lengths": (9,)}),
})
"""The numbering plans of the core and those of Belgium and the Netherlands, where Dutch is an official language: the
country calling code of ITU-T E.164, the trunk prefix and the lengths of the national significant number."""

DOLLAR = {"currencies": {"USD": {"symbols": ["$"], "one": "dollar", "other": "dollar"}}}
"""`$` is the dollar in the Netherlands and Belgium (Taaladvies.net, "de dollar ($)")."""

VARIETIES = (
    Variety("nl-NL", freeze(DOLLAR)),
    Variety("nl-BE", freeze(DOLLAR)),
    Variety("nl-SR"),
)


def ordinal_ending(number: int) -> str:
    """The ending `ste` or `de` of the ordinal word of a number, by its last two digits."""
    last = number % 100
    return "ste" if last == 0 or last >= 20 or last in (1, 8) else "de"


def space_after_thousand(words: str) -> str:
    """The number words with a space after "duizend" where a word follows in the same number word, as Dutch writes it:
    "vierduizendtwee" gives "vierduizend twee". The ordinal "duizendste" keeps its one word."""
    first, *rest = words.split("duizend")
    parts = [first]
    for part in rest:
        joined = part[:1].isalpha() and part.split(" ", 1)[0] != "ste"
        parts.append(("duizend " if joined else "duizend") + part)
    return "".join(parts)


class DutchSpeller:
    """Cardinals and ordinals through numtag, years through CLDR RBNF, and decimals and fractions built from both."""

    def __init__(self):
        self.words = NumtagSpeller({})
        self.rbnf = RbnfSpeller(cardinal={Features(): "spellout-cardinal"}, ordinal={Features(): "spellout-ordinal"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self.words.cardinal(digits, features, request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return self.words.ordinal(digits, features, request)

    def year(self, digits: str, features: Features, request: Request) -> str:
        year = bounded_integer(digits)
        if 1100 <= year <= 1999:
            hundreds, rest = divmod(year, 100)
            # The cardinal of 100 + rest is "honderd" plus the compound form of rest ("honderdeen", not "één").
            return self.cardinal(str(hundreds), features, request) + self.cardinal(str(100 + rest), features, request)
        words = space_after_thousand(self.rbnf.year(digits, features, request))
        # The numeral that stands alone has its accents, as in the cardinal, so that it is not read as the article.
        return re.sub(" een$", " één", words)

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        whole = self.cardinal(integer or "0", features, request)
        return f"{whole} {request.data['decimal_word']} {spell_digits(fraction, request)}"

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        top = FRACTION_ONE if bounded_integer(numerator) == 1 else self.cardinal(numerator, features, request)
        if bounded_integer(denominator) == 2:
            return f"{top} half"
        if bounded_integer(denominator) == 4:
            return "driekwart" if bounded_integer(numerator) == 3 else f"{top} kwart"
        return f"{top} {self.ordinal(denominator, features, request)}"


SPELLER = DutchSpeller()


_YEAR_BEFORE_GROUP = re.compile(f"(?:1[0-9]{{3}}|20[0-9]{{2}})[{GROUP_SPACES}][1-9][0-9]{{0,2}}[{GROUP_SPACES}][0-9]{{3}}")
_YEAR_AND_SYMBOL = re.compile(f"(?:1[0-9]{{3}}|20[0-9]{{2}})[{GROUP_SPACES}]?([^0-9A-Za-z{GROUP_SPACES}])")
_PRICE_PREPOSITIONS = frozenset({"van", "voor", "vanaf", "tot", "na", "tussen", "rond", "en", "of", "met"})
"""The words that stand before a price as often as before a year."""
_YEAR_AND = re.compile("[12][0-9]{3} (?:en|of|tot)$")


def _hidden_date(match: re.Match) -> str:
    """The match as `x`, or as it is when a digit, or a digit and a date mark, joins it on either side."""
    text, (start, end) = match.string, match.span()
    marks = "/.–-"
    joined = text[start - 1:start].isdecimal() \
        or text[start - 1:start] in tuple(marks) and text[start - 2:start - 1].isdecimal()
    goes_on = text[end:end + 1].isdecimal() or text[end:end + 1] in tuple(marks) and text[end + 1:end + 2].isdecimal()
    return match[0] if joined or goes_on else "x" * len(match[0])


def group_text(text: str) -> str:
    """The text with its digits folded and the digits of each numeric date and of each year before a number in groups
    as `x`, so that the number after or before them, as in `12-03-2024 10 000 euro` and `sinds 1985 25 000 euro`, is
    no part of a longer run of groups. The offsets do not change."""
    folded = DATE_SHAPE.sub(_hidden_date, fold_digits(text))
    return _YEAR_BEFORE_GROUP.sub(_hidden_year, folded)


def _hidden_year(match: re.Match) -> str:
    """The match with its year as `x` when a word of `year_prepositions`, `year_words` or `months`, or a year and a
    word of `list_links`, stands right before it."""
    return "xxxx" + match[0][4:] if _year_cue_before(match.string, match.start()) else match[0]


def _year_cue_before(text: str, start: int) -> bool:
    """Whether a word of `year_prepositions`, `year_words` or `months`, or a year and `en`, `of` or `tot`, and one space
    stand right before `start`."""
    before = text[max(0, start - 20):start - 1].lower()
    cues = (*DATA["year_prepositions"], *DATA["year_words"], *DATA["months"])
    return text[max(0, start - 1):start] in tuple(GROUP_SPACES) \
        and (any(before == cue or before.endswith(cue) and not before[-len(cue) - 1].isalnum() for cue in cues)
             or _YEAR_AND.search(before) is not None)


def is_group_run(folded: str, start: int, end: int, leading_zero: bool = False) -> bool:
    """Whether the run of digit groups from `start` to `end` is one number: no digit run continues it, and its first
    group does not start with 0, as the phone number `020 123 4567` does, unless `leading_zero` is true. The groups of
    another run read alone."""
    return (leading_zero or folded[start] != "0") and not DIGIT_BEFORE.search(folded, max(start - 3, 0), start) \
        and not DIGIT_AFTER.match(folded, end)


def spaced_numbers(text: str, leading_zero: bool = False) -> tuple[Number, ...]:
    """The numbers written with a space between groups of three digits, as in `12 000`, and with a decimal comma
    after the groups, as in `12 000,50`. A sign right before the digits belongs to the number. With `leading_zero`,
    a run whose first group starts with 0, as in `012 000`, is a number too."""
    folded = group_text(text)
    found = []
    for match in digit_run_matches(SPACE_GROUPS, folded):
        start, end = match.span()
        script = digit_script(text[start:end])
        integer, _, fraction = match.group().partition(",")
        if script is None or not any(space in integer for space in GROUP_SPACES) \
                or any(space in fraction for space in GROUP_SPACES) \
                or not is_group_run(folded, start, end, leading_zero):
            continue
        sign = ""
        if start and text[start - 1] in SIGNS and (start == 1 or not is_word_char(text[start - 2])):
            sign, start = SIGNS[text[start - 1]], start - 1
        elif start and is_word_char(text[start - 1]):
            continue
        found.append(Number(start, end, sign, re.sub("[^0-9]", "", integer), fraction or None, script))
    return tuple(found)


@dataclass(frozen=True)
class SpacedMeasure:
    """`10 000 km`: a whole number with a space between its groups and a unit after it, with no space or one space
    between them. After a number and a dimension mark, as in `3 × 12 000 m`, the span takes the first number too, and
    the measure stays as written as `3 × 4 m` does. A measure whose first group starts with 0, as in `012 000 kg`,
    stays as written, so that no group reads alone."""
    name: str = "spaced_measure"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in spaced_numbers(text, leading_zero=True):
            if number.fraction is not None:
                continue
            start, relation, amount = number.start, "", number.amount()
            before = text[:number.start].rstrip(GROUP_SPACES)
            if before[-1:] in request.data["dimension_marks"]:
                head = before[:-1].rstrip(GROUP_SPACES)
                first = next((n for n in (*spaced_numbers(text), *numbers_in(text, request)) if n.end == len(head)),
                             None)
                if first is None:
                    continue
                start, relation, amount = first.start, "dimension", (first.amount(), amount)
            for at in (number.end, number.end + 1):
                if at > number.end and text[number.end:at] not in GROUP_SPACES:
                    break
                unit = next((u for u in units_at(text, at, request)
                             if at + len(u) == len(text) or not (is_word_char(text[at + len(u)])
                                                                 or text[at + len(u)] == "/")), None)
                if unit is not None:
                    yield Span(start, at + len(unit), Form.MEASURE,
                               FrozenMap({"amount": amount, "relation": relation, "unit": unit}),
                               recognizer=self.name, keep=number.integer.startswith("0"))
                    break


@dataclass(frozen=True)
class ByteMeasure:
    """`500 GB`: a number with `KB`, `MB`, `GB` or `TB` after a space. The number touches no mark, so the letters of
    `8/16 GB` and `8-16 GB` stay letters. The letters of a postcode are no unit."""
    name: str = "byte_measure"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        spaced = spaced_numbers(text)
        ends = {number.end for number in spaced}
        for number in (*spaced, *(n for n in numbers_in(text, request) if n.end not in ends)):
            unit = _BYTES.match(text, number.end)
            if unit is None:
                continue
            after = text[unit.end():unit.end() + 1] or " "
            if (after in _BYTES_TOUCH or is_word_char(after)
                    or number.start and text[number.start - 1] not in _BEFORE_BYTES
                    or is_postcode(text, number.start, unit.end())):
                continue
            yield Span(number.start, unit.end(), Form.MEASURE,
                       FrozenMap({"amount": number.amount(), "relation": "",
                                  "unit": "kB" if unit[1] == "KB" else unit[1]}), recognizer=self.name)


@dataclass(frozen=True)
class DutchMeasure(Measure):
    """The measures, but for a postcode whose letters are a unit symbol, as in `1017 KM Amsterdam`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return (span for span in super().find(text, tokens, request) if not is_postcode(text, span.start, span.end))


@dataclass(frozen=True)
class SpacedCardinal:
    """`12 000`, `1 000 000`: a whole number with a space between its groups, with no letter after it and no sign of
    the `symbols` table next to it. A currency sign before it is the exception: an amount reads that sign, as in
    `1€ 12 000`, so the groups after it read as a cardinal. So is a percent sign after a number before it: the
    percentage reads that sign, as in `50% 1 000`, and a second pass, which sees its words, reads the groups too.
    `KeptGroups` after it keeps the others as written."""
    name: str = "spaced_cardinal"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        symbols = request.data["symbols"]
        for number in spaced_numbers(text):
            if number.fraction is not None:
                continue
            head = text[:number.start].rstrip(GROUP_SPACES)
            before = head[-1:]
            after = number.end + (text[number.end:number.end + 1] in GROUP_SPACES)
            if (before in symbols and unicodedata.category(before) != "Sc"
                    and not (symbols[before] == "percent" and head[:-1].rstrip(GROUP_SPACES)[-1:].isdecimal())) \
                    or text[after:after + 1] in symbols \
                    or (text[number.end:number.end + 1] and is_word_char(text[number.end])):
                continue
            yield Span(number.start, number.end, Form.CARDINAL,
                       FrozenMap({"digits": number.integer, "sign": number.sign, "lead": "",
                                  "script": number.script}), recognizer=self.name)


@dataclass(frozen=True)
class YearTelephone(Telephone):
    """The shared telephone numbers, where a run that stays as written does not take a year and the number in groups
    after it, as in `In 1998 10 000 bezoekers`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            year = span.keep and _YEAR_BEFORE_GROUP.match(text, span.start)
            if not year or _hidden_year(year) == year[0]:
                yield span


@dataclass(frozen=True)
class KeptGroups:
    """A number with a space between its groups that no other recognizer of the file reads, as in `12 000,5 liter`,
    kept as written so that no recognizer reads one group alone. A run of groups that a digit run continues, or whose
    first group starts with 0, as in the phone number `020 123 4567`, is no number of groups, so its groups read as
    cardinals. A run whose first group starts with 0 and that has a decimal comma, as in `012 000,5 kg`, is no phone
    number, so it stays as written. A run that a letter joins, as in `Type A12 000 kg`, is part of a code and stays as
    written too."""
    name: str = "kept_groups"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        folded = group_text(text)
        for match in digit_run_matches(KEPT_GROUPS, folded):
            start, end = match.span()
            script = digit_script(text[start:end])
            integer, comma, _ = match.group().partition(",")
            leading_zero = bool(comma)
            if script is None or not is_group_run(folded, start, end, leading_zero):
                continue
            yield Span(start, end, Form.CARDINAL,
                       FrozenMap({"digits": re.sub("[^0-9]", "", match.group()), "sign": "", "lead": "",
                                  "script": script}), recognizer=self.name, keep=True)


def version_before(text: str, start: int, request: Request) -> bool:
    """Whether an entry of `version_words`, with an optional colon, stands right before `start`: a word, `§`, or `v`
    with or without its full stop."""
    end = start
    while end and text[end - 1] in f":{GROUP_SPACES}{THIN_SPACES}":
        end -= 1
    if text.endswith("§", 0, end):
        return "§" in request.data["version_words"]
    dotted = text.endswith(".", 0, end)
    end -= dotted
    begin = end
    while begin and text[begin - 1].isalpha():
        begin -= 1
    word = text[begin:end].lower()
    # `v` after a full stop ends an abbreviation, as in `m.i.v.`; only `v.` and `art.` take a full stop here.
    if word == "v" and text.endswith(".", 0, begin) or dotted and word not in ("v", "art"):
        return False
    return word in request.data["version_words"]


@dataclass(frozen=True)
class NumericDate:
    """A numeric date in the order day, month, year, or year, month, day: `12-03-2024`, `12/3/2024`, `12.03.2024`
    and `2024-03-12` (Taaladvies.net, "Datumnotatie"; Onze Taal, "Datumnotatie"). A date that fits the order
    month, day, year only, a number with full stops after a word of `version_words` and a run that reads as a phone
    number, as in `Bel 12-03-2024`, are no dates."""
    name: str = "date_numeric"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        phones = [(phone.start, phone.end) for phone in Telephone(plans=PLANS).find(text, tokens, request)
                  if not phone.keep]
        for span in SHARED["date_numeric"].find(text, tokens, request):
            written = text[span.start:span.end]
            if span.fields["written_order"] == "MDY" or "." in written and version_before(text, span.start, request):
                continue
            index = bisect_left(phones, (span.end,))
            if index and phones[index - 1][1] > span.start:
                continue
            yield span


def speak_date(span: Span, context: SpanContext) -> str:
    """The day and the month as `chronologia` reads them, then the year. A year from 1100 to 2099 reads in the year
    form of this file, and any other year as a cardinal."""
    year = span.fields["year"]
    if year is None:
        return speak_spoken_date(span, context)
    spell = SPELLER.year if 1100 <= year <= 2099 else SPELLER.cardinal
    words = spell(str(year), Features(), context.request)
    if span.fields["month"] is None:
        return words
    day_month = speak_spoken_date(replace(span, fields=FrozenMap({**span.fields, "year": None})), context)
    return f"{day_month} {words}"


@dataclass(frozen=True)
class KeptDate:
    """A numeric date that `NumericDate` refuses, as `12-13-2024`, kept as written: the span keeps its digits from
    the cardinal recognizer, as the core language does (design.md#design-6-1)."""
    name: str = "kept_date"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in SHARED["date_numeric"].find(text, tokens, request):
            written = text[span.start:span.end]
            yield Span(span.start, span.end, Form.CARDINAL,
                       FrozenMap({"digits": re.sub("[^0-9]", "", fold_digits(written)), "sign": "", "lead": "",
                                  "script": digit_script(written)}),
                       recognizer=self.name, keep=True)


_LETTERS = "[A-Za-zÀ-ÖØ-öø-ÿ]+"
_NEXT_WORD = re.compile(f"[ \u00a0\u202f]({_LETTERS}(?:['\u2019-]{_LETTERS})*)")
_POSTCODE = re.compile("[ \u00a0][A-Z]{2}[ \u00a0]{1,2}(?:[A-Z][a-zà-ÿ]|IJ[a-z]|['\u2019][st][- ][A-Z])")
"""The letters of a postcode before a place name, as in `1234 AB Ede` and `1975 GB IJmuiden`."""
_POSTCODE_NUMBER = re.compile("[1-9][0-9]{3}[ \u00a0][A-Z]{2}")
_POSTCODE_LEAD = re.compile("(?:[Pp]ostcodes?|POSTCODES?)(?: is| was)?[ \u00a0\n:=(\"'\u2018\u201c]+$")
_HOUSE_NUMBER = re.compile("(?:straat|laan|weg|plein|gracht|kade|dijk|singel|steeg|hof|dreef|markt|park|plantsoen|wal"
                           "|boulevard)[ \u00a0][0-9]{1,5}(?:-[a-z0-9]{1,3}| ?(?:[a-z]|bis|hs|i{2,3}))?,?[ \u00a0\n]+$")
_BYTES = re.compile("[ \u00a0\u202f]?([KMGT]B)")
_BYTES_TOUCH = ("-", "\u2013", "/", "'", "\u2019")
_BEFORE_BYTES = " \u00a0\u202f\t\n(\"'[\u2018\u201c\u00ab"


def is_postcode(text: str, start: int, end: int) -> bool:
    """Whether text[start:end] is a postcode: four digits and two capitals, before a place name, after the word
    postcode, or after a street and a house number, as in `Kerkstraat 5, 1017 GB`."""
    if not _POSTCODE_NUMBER.fullmatch(text, start, end):
        return False
    before = text[max(0, start - 40):start]
    return bool(_POSTCODE.match(text, start + 4) or _POSTCODE_LEAD.search(before) or _HOUSE_NUMBER.search(before.lower()))


_NO_ADJECTIVE = frozenset({
    "de", "ze", "we", "je", "me", "alle", "deze", "die", "enkele", "dezelfde", "beide", "sommige", "vele", "twee", "drie", "elfde", "eerste",
    "tweede", "derde", "vierde", "vijfde", "zesde", "zevende", "achtste", "negende", "tiende", "twaalfde", "dertiende",
    "veertiende", "vijftiende", "zestiende", "zeventiende", "achttiende", "negentiende", "twintigste", "honderdste",
    "duizendste"})
_YEAR_RANGE = re.compile("([0-9]{4})([-–])([0-9]{4})")


def _counted_word(word: str, data, after_day: bool) -> bool:
    """Whether `word` after a number shows a count: a unit, a currency, a scale word or `uur`, from `measure_words` or
    `time_vetoes`. With no day before the number, also a word of `count_words`, or the shape of a plural noun, a
    lowercase word in -en or -s that is not in `not_plurals`. `per` of `time_vetoes` is no unit."""
    if word in data["measure_words"] or word in data["time_vetoes"] and not (after_day and word == "per"):
        return True
    return not after_day and (word in data["count_words"]
                              or word.islower() and word.endswith(("en", "s")) and word not in data["not_plurals"])


def count_follows(text: str, end: int, request: Request, after_day: bool = False) -> bool:
    """Whether the words after the number at `end` show a count, as in `1998 huizen`, `1200 nieuwe huizen` and
    `2000 euro`, or the number stands before the letters of a postcode. An adjective ends in -e, so the word after
    such a word counts too. After a day and a month name, `after_day`, the number is a year but for a measure."""
    if _POSTCODE.match(text, end):
        return True
    word = _NEXT_WORD.match(text, end)
    if word is None:
        return False
    if _counted_word(word[1], request.data, after_day):
        return True
    if not word[1].endswith("e") or not word[1].islower() or word[1] in _NO_ADJECTIVE:
        return False
    following = _NEXT_WORD.match(text, word.end())
    return following is not None and _counted_word(following[1], request.data, after_day)


def day_before(text: str, end: int) -> bool:
    """Whether a day of 1 to 31, with an optional ordinal ending, and one space stand right before `end`."""
    day = end - 1
    if day <= 0 or text[day] not in GROUP_SPACES:
        return False
    stop = next((day - len(ending) for ending in ("ste", "de", "e") if text.endswith(ending, 0, day)), day)
    begin = stop
    while begin and stop - begin < 3 and text[begin - 1].isdecimal():
        begin -= 1
    return begin < stop and 1 <= int(text[begin:stop]) <= 31 and is_bounded(text, begin, day)


def month_year(text: str, start: int, end: int, request: Request) -> bool:
    """Whether text[start:end] is the year of a date with a month name, in any case, as in `1 mei 1998` and
    `mei 1998`, or with a day and a month abbreviation, as in `1 jan. 1998`. The number can be a count, as
    `count_follows` finds it; after a day, only a measure makes it one."""
    month = start - 1
    if month < 1 or text[month] not in GROUP_SPACES:
        return False
    stop = month - 1 if text[month - 1] == "." else month
    first = stop
    while first and text[first - 1].isalpha():
        first -= 1
    if not is_bounded(text, first, month):
        return False
    if stop < month:
        if text[first:month] not in request.data["month_abbreviations"] or not day_before(text, first):
            return False
    elif text[first:month].lower() not in request.data["months"]:
        return False
    return not count_follows(text, end, request, after_day=day_before(text, first))


def _after_word(text: str, end: int) -> int:
    """The end of the text before `end` with no space and no colon at its end."""
    while end and text[end - 1] in " :":
        end -= 1
    return end


@dataclass(frozen=True)
class Year:
    """A year from 1000 to 2099: right after an entry of the `year_words` table, as in `in het jaar 1998`; after a
    month name, as `month_year` finds it; or, from 1100, after a word of `year_prepositions` and one space, as in
    `sinds 1985`, when no word after it shows a count. A year that `list_links`, a comma, `tot`, `tot en met` or
    `t/m` joins to a year before it needs no word of its own, as in `in 1998 en 1999`, and neither does the first of two
    years that `t/m` or `tot en met` joins. A count after
    such a link makes the number before it a count too, as in `tussen 1200 en 1500 mensen`."""
    name: str = "year"
    form: Form = Form.YEAR

    @staticmethod
    def _after(text: str, start: int, phrases) -> bool:
        return any(text[max(0, start - len(phrase) - 1):start - 1].lower() == phrase
                   and is_bounded(text, start - len(phrase) - 1, start - 1) for phrase in phrases)

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        years = [number for number in numbers_in(text, request)
                 if not number.sign and number.fraction is None and number.end - number.start == 4
                 and 1000 <= int(number.integer) <= 2099 and is_bounded(text, number.start, number.end)]
        words = {f" {word} " for word in (*data["list_links"], "tot", "tot en met", "t/m")}
        links = [index > 0 and text[years[index - 1].end:number.start].lower() for index, number in enumerate(years)]
        counts = [count_follows(text, number.end, request) for number in years]
        for index in range(len(years) - 2, -1, -1):
            counts[index] = counts[index] or links[index + 1] in words and counts[index + 1]
        year_before = False
        for number, link, after, count in zip(years, links, [*links[1:], False], counts):
            start = number.start
            space = text[start - 1:start]
            if space in GROUP_SPACES and self._after(text, start, data["year_words"]):
                year = True
            elif month_year(text, start, number.end, request):
                year = True
            else:
                evidence = year_before and (link in words or link == ", ") \
                    or after in (" t/m ", " tot en met ") \
                    or int(number.integer) >= 1100 and space == " " \
                    and self._after(text, start, data["year_prepositions"])
                year = evidence and not count
            year_before = year
            if year:
                yield Span(start, number.end, Form.YEAR, FrozenMap({"digits": number.integer}),
                           recognizer=self.name)


BETWEEN = "year_range_between"
"""The recognizer name of a year range after a word of `year_range_between`, as in `tussen 1914-1918`."""


def _words_before(text: str, end: int, count: int) -> list[str]:
    """The last `count` words of the line before `end`, nearest first, in lower case and without the marks around them.
    The list ends at a word that is not only letters and hyphens, and at a word that `LETTERS` spells: a number or a
    spelled run reads as several words, so a word before it would leave the list on a second pass."""
    line = text[max(0, end - 60):end].split("\n")[-1]
    words = []
    for written in reversed(line.split()[-count:]):
        word = written.strip(":.,;()")
        parts = word.split("-")
        if word and not "".join(parts).isalpha():
            break
        spelled = any(reading(part, DATA) == "letters" or part.lower() in DATA["letter_initialisms"] for part in parts)
        if len(parts) > 1 or not spelled:
            words.append(word.lower())
        if spelled:
            break
    return words


@dataclass(frozen=True)
class YearRange:
    """Two years with a mark of `year_range_marks` and no space, the second later, as in `1940-1945`. It stays as
    written before a count and after a word that makes it a number or a score: a word of `phone_words` among the three
    before it, a word of `year_range_blockers` or one that ends in an entry of `year_range_endings` among the two
    before it, or `met` right before it, as in `Hij won met 1200-1500`. A word of `year_prepositions` right before
    it makes it years again."""
    name: str = "year_range"
    form: Form = Form.RANGE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for match in _YEAR_RANGE.finditer(fold_digits(text)):
            start, end = match.span()
            low, mark, high = match.groups()
            if mark not in data["year_range_marks"] or not 1000 <= int(low) < int(high) <= 2099 \
                    or not is_bounded(text, start, end) or not one_digit_set(text[start:end]) \
                    or count_follows(text, end, request) or self._blocked(text, start, data) \
                    or start > 1 and text[start - 1] in "-./," and text[start - 2].isalnum() \
                    or text[end:end + 1] in ("-", "/", ".", ",") and text[end + 1:end + 2].isalnum():
                continue
            words = _words_before(text, start, 3)
            between = any(words[:len(cue)] == cue
                          for cue in (after.split()[::-1] for after in data["year_range_between"]))
            yield Span(start, end, Form.RANGE, FrozenMap({"low": low, "high": high, "prefix": "", "suffix": ""}),
                       recognizer=BETWEEN if between else self.name)

    @staticmethod
    def _blocked(text: str, start: int, data) -> bool:
        words = _words_before(text, start, 3)
        if words and words[0] in data["year_prepositions"]:
            return False
        return any(word in data["phone_words"] for word in words) or words[:1] == ["met"] \
            or any(word in data["year_range_blockers"] or word.endswith(tuple(data["year_range_endings"]))
                   for word in words[:2])


ADDRESS_CHUNK = re.compile("@|://|_|[A-Za-z0-9][.][A-Za-z][A-Za-z]|(?:^|[\"'(])[.~]{0,2}/[A-Za-z0-9]")
"""A stretch with no space that holds an address mark, as `site.nl/pc`."""


@dataclass(frozen=True)
class DutchLetters(Letters):
    """The runs of capital letters. An address and a path, as `info@NOS.nl`, read as with no `LETTERS` form, and so
    does a shouted sentence, but for its initialisms (`_is_initialism`). A capital ordinal, as `2DE`, and a capital abbreviation, as `DR.`, stay as written."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        addresses = [chunk.span() for chunk in re.finditer("[^ \t\r\n]+", text) if ADDRESS_CHUNK.search(chunk.group())]
        abbreviated = _abbreviated(data)
        shouted = list(_shouted_sentences(text, data))
        for span in super().find(text, tokens, request):
            run = text[span.start:span.end]
            if any(start <= span.start < end for start, end in addresses) or (
                    not _is_initialism(run, data, abbreviated) and any(start <= span.start < end for start, end in shouted)):
                continue
            if re.fullmatch("[0-9]+(?:E|DE|STE)", run) or (text.startswith(".", span.end) and run.lower() + "." in abbreviated):
                span = replace(span, fields=FrozenMap({**span.fields, "reading": "word", "clause": ()}), keep=True)
            yield span


def _abbreviated(data) -> frozenset[str]:
    """The abbreviations with a full stop, in lowercase: those of the file, and `st.`."""
    keys = (*data["titles"], *data["abbreviations"], *data["number_abbreviations"], *data["leads"], "st.")
    return frozenset(key.strip().lower() for key in keys)


def _is_initialism(run: str, data, abbreviated: frozenset[str]) -> bool:
    """Whether a run of capitals can be no shouted word: the file lists it as an initialism, or it has no vowel. A
    run with no vowel is a word when `letter_words` holds it or when it stretches a letter, as `GRRRR`."""
    letters = run.strip("0123456789")
    if len(letters) < 2 or reading(run, data) != "letters" or letters.lower() + "." in abbreviated:
        return False
    if data["letter_runs"].get(letters) == "letters" or letters.lower() in data["letter_initialisms"]:
        return True
    return (letters not in data["letter_words"] and not any(3 * letter in letters for letter in set(letters))
            and not set(letters.lower()) & set("".join(data["letter_vowels"])))


def _shouted_sentences(text: str, data) -> Iterator[tuple[int, int]]:
    """The start and the end of each shouted sentence: the words in capitals that stay words are two or more, and
    more than the words with a lowercase letter. An initialism counts as the lowercase words that it reads as, so
    that a second pass counts the same. A sentence ends at a line break, or at `.`, `!`, `?` or `…` before
    a space, but not at the full stop of an abbreviation."""
    abbreviated = _abbreviated(data)
    short = frozenset(data["letter_words"])
    start = 0
    for stop in (*re.finditer("\n|[.!?…]+[\"'»”’)]*(?=[ \t\r\n])", text), None):
        if stop is not None and stop.group() == ".":
            if text[start:stop.end()].split()[-1].lower() in abbreviated:
                continue
        end = len(text) if stop is None else stop.end()
        words = "".join(char if is_word_char(char) else " " for char in text[start:end]).split()
        capitals = sum(word == word.upper() and (word in short or reading(word, data) == "word") for word in words)
        lowercase = sum(len(word) if _is_initialism(word, data, abbreviated) or word.lower() in data["letter_initialisms"]
                        else word != word.upper() for word in words)
        if capitals > 1 and capitals > lowercase:
            yield start, end
        start = end


def _starts_sentence(text: str, start: int, data) -> bool:
    """Whether text[start:] begins a sentence: the start of the text or of a line, or after `.`, `!`, `?` or `…`
    that no title or abbreviation holds."""
    before = text[:start].rstrip(" \t\r\"'([«“‘")
    if not before or before[-1] in "\n!?…":
        return True
    if before[-1] != ".":
        return False
    last = before.split()[-1]
    return last in data["sentence_final"] or not (last in data["abbreviations"] or last in data["titles"])


@dataclass(frozen=True)
class LowercaseInitialisms:
    """A word of `letter_initialisms` in lowercase, as `btw`, or with a capital at the start of a sentence, as `Tv`,
    read letter by letter with the `LETTERS` form. The word touches no letter or digit, and stands in no address."""
    name: str = "lowercase_initialisms"
    form: Form = Form.LETTERS

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        listed = request.data["letter_initialisms"]
        for chunk in re.finditer("[^ \t\r\n]+", text):
            if ADDRESS_CHUNK.search(chunk.group()):
                continue
            for match in re.compile("[A-Za-z]+").finditer(text, chunk.start(), chunk.end()):
                word = match.group()
                if word[1:].islower() and word.lower() in listed and is_bounded(text, *match.span()) \
                        and (word.islower() or _starts_sentence(text, match.start(), request.data)):
                    yield Span(*match.span(), Form.LETTERS,
                               FrozenMap({"letters": word, "reading": "letters", "clause": ()}), recognizer=self.name)


def ordinal_ending_fits(text: str, number: Number, mark: str, request: Request) -> bool:
    """`1e`, `3de`, `21ste`: an ending that agrees with the ordinal word of the number; `e` fits any number."""
    value = bounded_integer(number.integer)
    return mark == "e" or (value is not None and ordinal_ending(value) == mark)


_YEAR_AFTER = re.compile("[ \u00a0\u202f][12][0-9]{3}(?:[^0-9]|$)")


@dataclass(frozen=True)
class Abbreviation(CoreAbbreviation):
    """The shared abbreviations. A title of `final_titles` keeps its full stop at the end of the text and before a
    word of `sentence_starters`, which starts a sentence and is no name.

    A key that one mark joins to a word or a number before it, as in `0-blz.` and `4_Dr.`, stays as written. A key
    joined to a digit would wait on the digit while the number waits on the key, and a second pass, which reads the
    number as a word, would read both.

    A key of `month_abbreviations` reads only after a day, as in `1 jan.`, and one with a capital only when a year
    follows it, because `Jan.` is also a name."""

    def tables(self, data):
        return (*super().tables(data), ("month_abbreviations", list(data["month_abbreviations"]), lambda _: True))

    def refuses(self, text: str, position: int, table: str, data) -> bool:
        if table == "month_abbreviations":
            key_end = text.index(".", position) + 1
            return not day_before(text, position) \
                or text[position].isupper() and not _YEAR_AFTER.match(text, key_end)
        return position >= 2 and not text[position - 1].isspace() and not is_word_char(text[position - 1]) \
            and is_word_char(text[position - 2])

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for span in super().find(text, tokens, request):
            if span.fields["key"] in data["final_titles"]:
                rest = text[span.end:].lstrip()
                word = re.match(r"([^\W\d_]*)([-'\u2019][^\W\d_])?", rest)
                if not rest or word[2] is None and word[1] in data["sentence_starters"]:
                    span = replace(span, trail=".")
            yield span


@dataclass(frozen=True)
class ClockBeforePercent(TimeClock):
    """The shared clock times, without a number before a percent or per mille sign, as in `het is 3.30%`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            if not text[span.end:].lstrip(GROUP_SPACES).startswith(RATE_SIGNS):
                yield span


@dataclass(frozen=True)
class KeptRateFraction(Fraction):
    """The shared fractions, where one and a half or a number and three quarters before a percent or per mille sign,
    as in `1 1/2 %`, stays as written, as it does with no space before the sign."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            fields = span.fields
            if (fields["whole"] == "1" or fields["whole"] and fields["numerator"] == "3") \
                    and text[span.end:].lstrip(GROUP_SPACES).startswith(RATE_SIGNS):
                span = replace(span, keep=True)
            yield span


def word_before(text: str, end: int) -> str:
    """The letters before the spaces, or before the line break, that end at *end*, or an empty string."""
    if text[end - 1:end] == "\n":
        end -= 1
    while text[end - 1:end] == " ":
        end -= 1
    start = end
    while text[start - 1:start].isalpha():
        start -= 1
    return text[start:end]


def attached_end(text: str, at: int) -> int:
    """The end of the letters and digits at *at*, also after a hyphen, an apostrophe or a low line."""
    while True:
        joiner = text[at:at + 1] in ("-", "'", "\u2019", "_")
        if not text[at + joiner:at + joiner + 1].isalnum():
            return at
        at += joiner + 1


def number_start(text: str, end: int) -> int:
    """The start of the number right before `end`, with no space or one space between them, or `end` with none. Digit
    groups that one space or mark joins are one number. The digits after `⅟` are its denominator, no number."""
    start = end - 1 if end and text[end - 1] in GROUP_SPACES else end
    if not (start and text[start - 1].isdecimal()):
        return end
    while start and (text[start - 1].isdecimal()
                     or text[start - 1] in ".," + GROUP_SPACES and start > 1 and text[start - 2].isdecimal()):
        start -= 1
    return end if text[start - 1:start] == "⅟" else start


def own_number(text: str, start: int, end: int) -> bool:
    """Whether the number from `start`, one space before the vulgar fraction at `end`, is no whole part of it: a year
    or another number of four digits or more in a row, a number with a mark, as `3.30`, or the minutes of a time."""
    if start == end or text[end - 1] not in GROUP_SPACES:
        return False
    number = text[start:end - 1]
    return bool(re.search("[.,]|[0-9]{4}", number)) or text[start - 1:start] == ":"


def slash_text(text: str) -> tuple[str, list[int], dict[int, int]]:
    """The text with each vulgar fraction written with a slash, after a space when a digit comes before it, so that
    `1½` gives `1 1/2`. The second value is the position in `text` of each character of the result, and the third is
    the position of each slash fraction in the result by the position of its vulgar fraction.

    `WALL`, a word that no rule reads, parts a fraction from a number that is not its own: a number before it that is
    no whole part (`own_number`), and a number after it, which would make `2 3/4 3` of `2¾ 3`. A half needs no wall
    after it, because it reads only before a word that the file knows."""
    written, positions, fractions = [], [], {}
    done = 0
    for match in VULGAR.finditer(text):
        start, end = match.span()
        fraction = VULGAR_FRACTIONS.get(match[0])
        part = "/".join(fraction) if fraction else "1/" + match[0][1:]
        if own_number(text, number_start(text, start), start):
            part = f"{WALL} {part}"
        elif start and text[start - 1].isdecimal():
            part = " " + part
        offset = len(part) - len(part.lstrip(" " + WALL))
        wall = f" {WALL}" if fraction != ("1", "2") and NUMBER_AFTER.match(text, end) else ""
        written.append(text[done:start])
        positions.extend(range(done, start))
        fractions[start] = len(positions) + offset
        written.append(part + wall)
        positions.extend([start] * (len(part) - 1) + [end - 1] * (1 + len(wall)))
        done = end
    written.append(text[done:])
    positions.extend(range(done, len(text)))
    return "".join(written), positions, fractions


@dataclass(frozen=True)
class VulgarFraction:
    """A vulgar fraction, as `½` and `2¾`, reads as the same text written with a slash, `1/2` and `2 3/4`. It stays
    as written with the number before it where the fraction recognizer does not claim that number and the slash form
    together, and where a word is attached to it, also after a hyphen, an apostrophe or a low line, so that no part
    of it reads alone."""
    name: str = "vulgar_fraction"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        written, positions, fractions = slash_text(text)
        if not fractions:
            return
        spans = list(KeptRateFraction().find(written, tokens, request))
        index = claimed = 0
        for match in VULGAR.finditer(text):
            if match.start() < claimed:
                continue
            at = fractions[match.start()]
            while index < len(spans) and spans[index].end <= at:
                index += 1
            span = spans[index] if index < len(spans) and spans[index].start <= at else None
            claimed = attached_end(text, match.end())
            start = number_start(text, match.start())
            if own_number(text, start, match.start()):
                start = match.start()
            if span is not None and claimed == match.end() and (span.fields["whole"] or start == match.start()):
                yield replace(span, start=positions[span.start], end=positions[span.end - 1] + 1,
                              recognizer=self.name)
            else:
                yield Span(start, claimed, Form.FRACTION,
                           FrozenMap({"whole": "", "numerator": "", "denominator": "", "sign": ""}),
                           recognizer=self.name, keep=True)


@dataclass(frozen=True)
class RegnalNumber:
    """A Roman numeral from I to XXXIX after a name of `regnal_names`, as in `Leopold II`: an ordinal after "de". A
    name of `titled_names`, also a common noun, reads only right after a word of `ruler_titles`, as `koning Frans I`.
    A pair of `cardinal_numerals`, as `Willem III`, is a cardinal, for the Dutch kings: not after a word of
    `other_ranks`, nor before "van" and a place other than `home_country`.

    Before a word of `street_words`, with a space or a hyphen, the numeral is a cardinal. Another hyphen, an apostrophe
    or a capitalised word after the numeral can make it part of the name of a thing, so there it stays as written,
    except for a cardinal pair, which reads before a capitalised word too. A list of numerals, a Bible reference and a
    single letter with a full stop before a word, which can be an initial, stay as written."""
    name: str = "regnal_number"
    form: Form = Form.ROMAN

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        names = "|".join(data["regnal_names"])
        verses = "|".join(data["verse_words"])
        for match in re.finditer(f"({names}) ([IVX]+)", text):
            name, numeral = match.groups()
            if numeral not in _ROMAN_VALUES or not is_bounded(text, *match.span()):
                continue
            rest = text[match.end():]
            listed = LIST_AFTER.match(rest)
            if listed and not rest[listed.end():listed.end() + 1].isalnum():
                continue
            if re.match(rf",?[ ]*(?:(?:{verses})\b|:\S)", rest) \
                    or len(numeral) == 1 and re.match(r"[.][ ]*[^\W\d_]", rest):
                continue
            title = word_before(text, match.start()).lower()
            if name in data["titled_names"] and title not in data["ruler_titles"]:
                continue
            next_word = re.match(r"[- ]?([^\W\d_]*)", rest)[1]
            place = re.match(r"[ ]van[ ]([A-Z][^\W\d_]*)", rest)
            cardinal = numeral in data["cardinal_numerals"].get(name, ()) and title not in data["other_ranks"] \
                and (place is None or place[1] == data["home_country"])
            if next_word in data["street_words"]:
                cardinal = True
            elif rest[:1] in ("-", "'", "\u2019") or next_word[:1].isupper() and not cardinal:
                continue
            yield Span(match.start(2), match.end(), Form.ROMAN,
                       FrozenMap({"value": _ROMAN_VALUES[numeral], "role": "cardinal" if cardinal else "ordinal"}),
                       recognizer=self.name)


def speak_roman(span: Span, context: SpanContext) -> str:
    """The number of a ruler with a capital: "de Tweede", or "Twee" for the role "cardinal"."""
    cardinal = span.fields["role"] == "cardinal"
    word = (SPELLER.cardinal if cardinal else SPELLER.ordinal)(str(span.fields["value"]), Features(), context.request)
    word = word[0].upper().replace("\u00c9", "E") + word[1:]
    return word if cardinal else f"de {word}"


@dataclass(frozen=True)
class Money(CoreMoney):
    """The shared money recognizer, with a negative amount after the symbol, as in `€ -12`, the comma and the dash
    of a whole amount, as in `€ 5,–`, and an amount with a space between its groups, as in `€ 12 000`. An amount
    whose whole part starts with 0 and holds more digits, as in `€ 05,00` and `€ 012 000,50`, stays as written, so
    that no group reads alone."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        found = (*super().find(text, tokens, request), *self._negative(text, tokens, request),
                 *self._words(text, tokens, request))
        ends = {span.start: span.end for span in sorted(found, key=lambda span: span.end)}
        for span in found:
            year = _YEAR_AND_SYMBOL.match(text, span.start)
            if year and year.end(1) <= span.end and year.start(1) in ends and _year_cue_before(text, span.start) \
                    and self._own_amount(text, span.start, year[1], ends[year.start(1)], request):
                continue
            mark = next((mark for mark in WHOLE_AMOUNT_MARKS if text.startswith(mark, span.end)), "")
            end = span.end + len(mark)
            if mark and not span.fields["amount"]["fraction"] and (end == len(text) or not is_word_char(text[end])):
                span = replace(span, end=end)
            integer = span.fields["amount"]["integer"]
            if len(integer) > 1 and integer.startswith("0"):
                span = replace(span, keep=True)
            yield span

    @staticmethod
    def _own_amount(text: str, start: int, symbol: str, end: int, request: Request) -> bool:
        """Whether the symbol after the year at `start` belongs to the number after it, which ends at `end`, as in
        `In 1998 € 500`. It does not when that number has the symbol after it, as in `van 1500 € 2000 €`, or when it
        counts a noun after a word that stands before prices too, as in `Voor 1500 € 3 nachten`."""
        if text[end:].lstrip(GROUP_SPACES).startswith(symbol):
            return False
        return _PRICE_PREPOSITIONS.isdisjoint(_words_before(text, start, 1)) or not count_follows(text, end, request)

    def numbers(self, text: str, tokens: Sequence[Token], request: Request) -> Sequence[Number]:
        """The numbers of the text, where a number with a space between its groups replaces the numbers of its
        groups, also when its first group starts with 0, as in `€ 012 000`."""
        folded = group_text(text)
        runs = [match.span() for match in digit_run_matches(SPACE_GROUPS, folded)
                if is_group_run(folded, *match.span(), leading_zero=True)]
        outside = []
        for number in numbers_in(text, request):
            index = bisect_left(runs, (number.end,))
            if not index or runs[index - 1][1] <= number.start:
                outside.append(number)
        return (*outside, *spaced_numbers(text, leading_zero=True))

    def _words(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        """`2,50 euro`: an amount and a currency word of `currency_words` after it, with one space between them. When
        letters, an apostrophe or a hyphen continue the word, as in `2,50 euro's` and `2,50 euro-cent`, an amount
        with a decimal part stays as written with the word, because its cents would read after the suffix. A whole
        amount reads, as in `5 euro's`. The currency name reads in lower case, so before a suffix in capitals, as in
        `5 EURO'S`, only the number reads and the word stays as written."""
        for number in self.numbers(text, tokens, request):
            for word, code in request.data["currency_words"].items():
                end = number.end + 1 + len(word)
                if text[number.end:end] not in (f" {word}", f"\u00a0{word}") \
                        or not is_bounded(text, number.start, number.end):
                    continue
                glued = end
                while glued < len(text) and (is_word_char(text[glued]) or text[glued] in WORD_JOINERS):
                    glued += 1
                fields = FrozenMap({"amount": number.amount(), "currency": code, "written_symbol": word, "scale": ""})
                if glued > end and number.fraction is not None:
                    yield Span(number.start, glued, Form.MONEY, fields, recognizer=self.name, keep=True)
                elif is_bounded(text, number.start, end) and text[end:glued] == text[end:glued].lower():
                    yield Span(number.start, end, Form.MONEY, fields, recognizer=self.name)

    def _negative(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in self.numbers(text, tokens, request):
            if not number.sign:
                continue
            for symbol, code in currency_symbols(request):
                start = next((number.start - len(gap) - len(symbol) for gap in ("", " ", "\u00a0")
                              if text[:number.start].endswith(symbol + gap)), None)
                if start is not None and is_bounded(text, start, number.end):
                    yield Span(start, number.end, Form.MONEY,
                               FrozenMap({"amount": number.amount(), "currency": code, "written_symbol": symbol,
                                          "scale": ""}), recognizer=self.name)
                    break


def speak_fraction(span: Span, context: SpanContext) -> str:
    """The fraction, except 1/2: its word "half" takes the form "halve" before some nouns, and the file does not know
    the noun. A mixed number reads through the core reading, which reads only a half with no word after it. One
    and a half is one word: "anderhalf" with no word after it, and the form of `one_and_half_nouns` before a noun of
    that table. A whole number and three quarters reads the number and "en driekwart"."""
    if span.fields["whole"] and (span.fields["numerator"], span.fields["denominator"]) == ("3", "4"):
        whole = SPELLER.cardinal(span.fields["whole"], Features(), context.request)
        return signed(f"{whole} {context.request.data['mixed_word']} driekwart", span.fields["sign"], context.request)
    if span.fields["whole"] == "1":
        if (span.fields["numerator"], span.fields["denominator"]) != ("1", "2"):
            raise DeclinedReading("the file reads only a half or three quarters after a whole number 1")
        noun = context.after[0] if context.after and context.after[0][:1].isalpha() else None
        word = "anderhalf" if noun is None else context.request.data["one_and_half_nouns"].get(noun)
        if word is None:
            raise DeclinedReading(f"the form of anderhalf before {noun!r} is not known")
        return signed(word, span.fields["sign"], context.request)
    if span.fields["whole"]:
        return core_speak_fraction(span, context)
    if bounded_integer(span.fields["denominator"]) == 2:
        raise DeclinedReading("the Dutch word for a half agrees with the noun after it")
    return core_speak_fraction(span, context)


def speak_money(span: Span, context: SpanContext) -> str:
    """The amount, a scale word when the text writes one, and the currency name. Zero decimals read as a whole
    amount. Two decimals of a currency in `subunits` read after the currency name, or with the subunit word when the
    whole part is zero."""
    request = context.request
    fields = span.fields
    amount = FrozenMap({**fields["amount"], "sign": ""})
    if not amount["fraction"].strip("0"):
        amount = FrozenMap({**amount, "fraction": ""})
    currency = currency_table(request)[fields["currency"]]
    subunit = request.data["subunits"].get(fields["currency"])
    fraction = amount["fraction"]
    if subunit and not fields["scale"] and len(fraction) == 2:
        amount = FrozenMap({**amount, "fraction": ""})
        cents = amount_words(FrozenMap({**amount, "integer": fraction.lstrip("0")}), request)
        if not amount["integer"].strip("0"):
            return signed(f"{cents} {subunit}", fields["amount"]["sign"], request)
        fraction_words = f" {cents}"
    else:
        fraction_words = ""
    words = amount_words(amount, request)
    if fields["scale"]:
        words = f"{words} {request.data['scales'][fields['scale']]} {currency_name(currency, 'other')}"
    else:
        words = f"{words} {currency_name(currency, plural_category(request, written_amount(amount)))}{fraction_words}"
    return signed(words, fields["amount"]["sign"], request)


def speak_year(span: Span, context: SpanContext) -> str:
    return SPELLER.year(span.fields["digits"], Features(), context.request)


def speak_year_range(span: Span, context: SpanContext) -> str:
    """The two years with `year_range_word` between them, or `year_range_between_word` after `tussen`."""
    request = context.request
    low, high = (SPELLER.year(span.fields[end], Features(), request) for end in ("low", "high"))
    link = request.data["year_range_between_word" if span.recognizer == BETWEEN else "year_range_word"]
    return f"{low} {link} {high}"


def speak_dutch_abbreviation(span: Span, context: SpanContext) -> str:
    """The month of `month_abbreviations`, or the reading of the shared tables."""
    month = context.request.data["month_abbreviations"].get(span.fields["key"])
    return month or speak_abbreviation(span, context)


def speak_time(span: Span, context: SpanContext) -> str:
    """The hour, "uur" and the minutes, which drop when they are zero. The " uur" after the digits is the "uur" of
    the reading. With no "uur" written, an hour of 1 to 11 reads :15 as "kwart over" the hour and :30 as "half" and
    the next hour, as one word."""
    fields = span.fields
    if fields["second"] is not None:
        raise DeclinedReading("no Dutch source gives a reading of the seconds of a clock time")
    request = context.request
    hour, minute = fields["hour"], fields["minute"]
    if not fields["suffix"] and 1 <= hour <= 11 and minute in (15, 30):
        if minute == 15:
            return f"kwart over {SPELLER.cardinal(str(hour), Features(), request)}"
        return f"half{SPELLER.cardinal(str(hour + 1), Features(), request)}"
    words = f"{SPELLER.cardinal(str(hour), Features(), request)} uur"
    return f"{words} {SPELLER.cardinal(str(minute), Features(), request)}" if minute else words


def speak_measure(span: Span, context: SpanContext) -> str:
    request = context.request
    if span.fields["relation"]:
        raise DeclinedReading("no source gives the Dutch word for a dimension mark")
    amount = span.fields["amount"]
    pattern, _ = unit_reading(request, span.fields["unit"], plural_category(request, written_amount(amount)))
    return pattern.replace("{0}", amount_words(amount, request))


LANGUAGE = LanguageSpec(
    code="nl",
    varieties=VARIETIES,
    data=DATA,
    default_forms=DEFAULT_FORMS | {Form.LETTERS},
    recognizers=(SHARED["lexicon"], VulgarFraction(), YearTelephone(declines=True, plans=PLANS), NumericDate(),
                 YearTelephone(plans=PLANS), Money(),
                 SHARED["kept_money"], SpacedMeasure(), ByteMeasure(), SpacedCardinal(), KeptGroups(), KeptDate(),
                 ClockBeforePercent(), SHARED["percent"], DutchMeasure(), SHARED["expression"], KeptRateFraction(),
                 OrdinalMark(accept=ordinal_ending_fits),
                 YearRange(), Year(), Abbreviation(), RegnalNumber(), DutchLetters(), LowercaseInitialisms(),
                 SHARED["decimal"], SHARED["cardinal"], SHARED["emoji"], SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.TELEPHONE: speak_telephone, Form.MONEY: speak_money,
        Form.PERCENT: speak_percent, Form.MEASURE: speak_measure, Form.EXPRESSION: speak_expression,
        Form.FRACTION: speak_fraction,
        Form.ORDINAL: speak_ordinal, Form.ROMAN: speak_roman, Form.ABBREVIATION: speak_dutch_abbreviation,
        Form.DECIMAL: speak_decimal,
        Form.CARDINAL: speak_cardinal, Form.YEAR: speak_year, Form.RANGE: speak_year_range, Form.DATE: speak_date, Form.TIME: speak_time, Form.SYMBOL: speak_symbol, Form.EMOJI: speak_emoji,
        Form.LETTERS: speak_letters,
    },
    writers=("numtag", "unicode-rbnf", parsers.DATES),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER,
              Form.YEAR: SPELLER},
    attach=drop_affixes,
    genders=frozenset(),
    default_gender=None,
    context_words=True,
    options={"phone_regions": frozenset(PLANS)},
    not_applicable=frozenset(OPTIONS) - {"phone_regions"},
)
