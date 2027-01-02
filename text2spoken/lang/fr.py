"""French: fr-FR, the default variety, fr-CA and fr-CH. Every other `fr-*` tag reads as fr-FR.

Number words come from the numtag writer, by the tag, so `fr-BE` and `fr-CH` say "septante" and "nonante",
`fr-CH` says "huitante", and every other region says "soixante-dix", "quatre-vingts" and "quatre-vingt-dix". A
number with "et" takes the hyphens of the 1990 spelling, "vingt-et-un" and "soixante-et-onze", because a voice can
pause at a space.

A number that ends in 1 says "un" or "une" with its noun. The gender of a number comes from the hint of the
caller, from the words after the number, from `default_gender`, and from the file, which is masculine. The gender of
a noun comes from `data/wiktionary/fr_noun_genders.json`.

The rules and their sources are in docs/languages/fr.md.
"""
from __future__ import annotations

import json
import re
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import lru_cache
from importlib.resources import files

from text2spoken.core.currencies import currency_symbols
from text2spoken.core.dates import is_valid
from text2spoken.core.language import LanguageSpec, Request, Variety, plural_category
from text2spoken.core.color import speak_color
from text2spoken.core.numbers import GROUP_SPACES, SIGNS, Number, written_amount
from text2spoken.core import roman
from text2spoken.core.recognizers import (
    PHONE_PLANS,
    SHARED,
    Cardinal,
    Decimal as DecimalRecognizer,
    Measure,
    Money,
    OrdinalMark,
    Percent,
    PercentRange,
    Range,
    Telephone,
    TimeClock,
    Year,
    _affixes,
    _scale,
    amount_words,
    join_ranges,
    number_gaps,
    numbers_in,
    signed,
    speak_abbreviation,
    speak_decimal,
    speak_expression,
    speak_idiom,
    speak_lexicon,
    speak_mixed_half,
)
from text2spoken.core.spans import Features, Span, SpanContext, clause_breaks, clause_window, context_words
from text2spoken.core.spellers import NumtagSpeller, spell_digits
from text2spoken.core.times import twelve_hour
from text2spoken.core.tokens import (
    Token,
    fold_digits,
    is_bounded,
    is_word_char,
    next_visible,
    one_digit_set,
)
from text2spoken.params import Form, FrozenMap, GrammaticalGender, READING_OPTIONS, freeze

FEMININE, MASCULINE = GrammaticalGender.FEMININE, GrammaticalGender.MASCULINE
GROUP = GROUP_SPACES + "'\u2019"
"""The group marks of a number: the spaces of `GROUP_SPACES`, and the apostrophe that Switzerland writes, as in
`1'000`."""
_SPACE = "[" + GROUP_SPACES + "]"

_ROMAN_RUN = re.compile("[IVX]+")

MONTHS = [
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
]
MONTH_ABBREVIATIONS = {"janv": 1, "févr": 2, "fév": 2, "avr": 4, "juil": 7, "juill": 7, "sept.": 9, "oct": 10, "nov": 11,
                       "déc": 12}
"""The abbreviated months of CLDR 49 fr and fr-CA, whose full stop may be missing, and the shorter "fév.".
"Sept" with no full stop is the number seven, so September keeps its full stop. The table of the language data adds
"août" written "aout", the spelling of the 1990 rectifications."""


def _either_case(word: str) -> str:
    """A pattern for the word with a capital or a small first letter."""
    return f"[{word[0].upper()}{word[0]}]{re.escape(word[1:])}"


_MONTH = ("(" + "|".join(map(_either_case, [*MONTHS, "aout"])) + "|(?:"
          + "|".join(_either_case(m) for m in sorted(MONTH_ABBREVIATIONS, key=len, reverse=True)) + ")[.]?)")
_YEAR = "([0-9][0-9][0-9][0-9])"
_DAY = "([0-9][0-9]?)(er|\u1d49\u02b3)?"

FEMININE_NOUNS = ("page", "pages", "part", "parts", "orange", "oranges", "souris")
"""The nouns of both gender categories of `fr_noun_genders.json` that count things only as feminine nouns. The English
Wiktionary gives the feminine "page" of a book and the masculine "page", a page boy; the feminine "part", a share or a
slice, and the masculine "part", a newborn; the feminine "orange", the fruit, and the masculine "orange", the colour;
and the feminine "souris", a mouse, and the masculine "souris", "archaic, literary" for a smile."""

DETERMINERS = {
    **dict.fromkeys(("le", "un", "ce", "cet", "mon", "ton", "son", "du", "au"), "masculine"),
    **dict.fromkeys(("la", "une", "cette", "ma", "ta", "sa"), "feminine"),
    **dict.fromkeys(("l'", "notre", "votre", "leur"), "singular"),
    **dict.fromkeys(("les", "des", "ces", "mes", "tes", "ses", "nos", "vos", "leurs", "aux"), "plural"),
}
"""The articles, demonstratives and possessives, by the gender or the number that they mark: the forms of the French
Wiktionary, "le", "la", "les", "ce", "cette", "ces", "mon", "ma", "mes", and the contractions "du", "au" and "aux"
of "de" and "à" with "le" and "les"."""

PREPOSED_ADJECTIVES = {
    **dict.fromkeys(("vieux", "vieil", "beau", "bel", "beaux", "joli", "jolis", "bon", "bons", "petit", "petits",
                     "grand", "grands", "gros", "meilleur", "meilleurs", "nouveau", "nouvel", "nouveaux", "seul",
                     "seuls"), "masculine"),
    **dict.fromkeys(("vieille", "vieilles", "belle", "belles", "jolie", "jolies", "bonne", "bonnes", "petite",
                     "petites", "grande", "grandes", "grosse", "grosses", "meilleure", "meilleures", "nouvelle",
                     "nouvelles", "seule", "seules"), "feminine"),
    **dict.fromkeys(("jeune", "jeunes"), "both"),
}
"""The adjectives that come before the noun, in each form: Bureau de la traduction, Clés de la rédaction, "adjectif
(place de l'adjectif avec un nom)": "L'adjectif est généralement placé avant le nom dans les cas suivants : il est
court ou très courant (jeune, vieux, beau, joli, bon, petit, grand, gros, meilleur, nouveau, etc.) : une belle fille
une nouvelle maison un vieux vêtement", and "un seul homme". An adjective agrees with its noun, so a form that marks a
gender gives the gender of the number before it, as in "une belle maison", and "jeune", which marks none, passes to
the next word."""


NO_DE_WORDS = (
    "adementiers", "adens", "adoncques", "aels", "ailleurs", "alakons", "alias", "alles", "alors", "als", "après",
    "après-après-demain", "après-demain", "aprés", "assez", "assés", "au-dedans", "au-dehors", "au-dessous",
    "au-dessus", "aucunefois", "aucunes", "aucunesfois", "aucuns", "auprès", "autrefois", "aux", "auxdites", "auxdits",
    "auxquelles", "auxquels", "avecques", "bis", "celles", "celles-ci", "celles-là", "celleux", "certaines", "certains",
    "certes", "ces", "cesdites", "cesdits", "ceulles", "ceuss", "ceusses", "ceux", "ceux-ci", "ceux-là", "ceuxelles",
    "chacunes", "chacuns", "chacunx", "chaques", "cheux", "chez", "ci-après", "ci-delez", "ci-dessous", "ci-dessus",
    "ci-plus-bas", "ci-plus-haut", "clas", "class", "combiennièmes", "combientièmes", "céans", "dans", "decies",
    "dedans", "dehors", "depuis", "des", "desdites", "desdits", "desquelles", "desquels", "dessous", "dessus", "devers",
    "directos", "discrétos", "dix-huitièmement", "dix-neuvièmement", "dix-septièmement", "ds", "duodecies",
    "duotricies", "dès", "dès-méshui", "désormais", "elles", "elles-mêmes", "elleux", "embas", "emprès", "endéans",
    "entre-temps", "entretemps", "envers", "es-qualité", "esdites", "esdits", "eusses", "eux", "eux-autres",
    "eux-mêmes", "ex-aequo", "ex-æquo", "exprès", "extramuros", "fors", "gratis", "gratos", "guères", "hormis", "hors",
    "hors-service", "icelles", "iceux", "ici-bas", "ici-dedans", "iels", "ilelles", "illes", "ils", "ils-elles",
    "intra-muros", "intramuros", "jadis", "jamais", "je-ne-sais-quoi", "jusques", "labès", "lars", "les", "lesdites",
    "lesdits", "lesquelles", "lesquels", "leurs", "leursdites", "leursdits", "leurszigues", "leurzigues", "lez",
    "lombienquess", "long-temps", "long-tems", "longtemps", "longtems", "lors", "là-bas", "là-dedans", "là-delez",
    "là-dessous", "là-dessus", "lès", "léans", "maintefois", "maintes", "maints", "mais", "malgrés", "max", "mes",
    "mesdites", "mesdits", "mesmes", "mi-jambes", "mi-mars", "miennes", "miens", "mieux", "minoribus", "moins",
    "mordicus", "mouais", "moultes", "moults", "naguères", "nix", "nonies", "nos", "noszigues", "nous", "nous-même",
    "nous-mêmes", "novovicies", "nozigues", "nu-bras", "néanmoins", "nôtres", "octies", "octotricies", "octovicies",
    "ols", "oncques", "onques", "orains", "ordoncques", "ores", "par-dehors", "par-dessous", "par-dessus", "par-devers",
    "parfois", "parmis", "pedibus", "peinardos", "pis", "plus", "plusieurs", "près", "puis", "pus", "qqns", "quantes",
    "quaterdecies", "quatertricies", "quelquefois", "quelques", "quelques-ans", "quelques-unes", "quelques-uns",
    "quindecies", "quinquies", "quintricies", "quinvicies", "quèques", "raiz", "rapidos", "ras-le-cresson", "rasibus",
    "razibus", "rez", "rémotis", "sans", "sans-façon", "septies", "septtricies", "septvicies", "ses", "sexies",
    "sextricies", "sexvicies", "siennes", "siens", "soubs", "sous", "souventefois", "ss", "sus", "tandis", "terdecies",
    "tertricies", "tes", "tiennes", "tiens", "tjrs", "tjs", "toujours", "tous", "toustes", "toutefois", "toutes",
    "toutxs", "touz", "toûjours", "tranquillos", "tricies", "très", "ts", "ttes", "uls", "undecies", "untricies", "unx",
    "vers", "versus", "vicies", "volontiers", "vos", "voszigues", "vous", "vous-même", "vous-mêmes", "vozigues", "vs",
    "vôtres", "yels", "z-en", "à-la-fois", "æls", "çauz", "ès",
)
"""The French function words that end in "s", "x" or "z", which take no "de" after a round million: the determiners,
pronouns, prepositions, conjunctions and adverbs of the French Wiktionnaire part-of-speech categories, such as
"Prépositions en français", "Adverbes en français", "Pronoms personnels en français" and "Déterminants possessifs en
français", with their hyphenated members that have such a part, such as "là-bas", "au-dessus", "eux-mêmes" and
"après-demain". The words that also read as a noun or a preposed adjective after a number are not in the table, so
"un million de fois", "un million de pas", "un million d'autres choses" and "un million de vis-à-vis" keep their
"de"."""

NO_DE_ADJECTIVES = (
    "derniers", "dernières", "premiers", "premières", "précédents", "précédentes", "inclus", "incluses", "passés",
    "passées", "déversés", "déversées", "supplémentaires", "nets", "nettes", "bruts", "brutes", "annuels",
    "annuelles", "restants", "restantes", "cumulés", "cumulées",
)
"""The adjectives and participles that follow a bare amount with no noun between them, as in "deux millions
supplémentaires". The table holds each one that a measurement found right after a number, in figures or written
as a scale noun, in Tatoeba French (730,700 sentences) and the FLORES+ French dev and devtest splits, with its
other genders, and the adjectives "supplémentaires", "nets", "bruts", "annuels", "restants" and "cumulés". The
class is open, so an adjective that the table lacks takes a wrong "de"."""

NO_DE_PARTICIPLES = (
    "versés", "versées", "investis", "investies", "répartis", "réparties", "placés", "placées", "prévus", "prévues",
    "promis", "promises", "économisés", "économisées", "dépensés", "dépensées", "perçus", "perçues", "gagnés",
    "gagnées", "perdus", "perdues", "levés", "levées", "alloués", "allouées", "engagés", "engagées", "débloqués",
    "débloquées", "empruntés", "empruntées", "remboursés", "remboursées", "collectés", "collectées",
)
"""The participles that follow a sum of money with no noun between them, as in "deux millions versés en deux fois",
in their plural forms. A singular form ends in no "s" and takes no "de" by the plural check. No form occurs as a
counted noun after an amount in Tatoeba French or the FLORES+ French dev and devtest splits. The class is open, so
a participle that the table lacks takes a wrong "de"."""

INVERTED_PRONOUNS = ("je", "tu", "il", "elle", "on", "nous", "vous", "ils", "elles")
"""The subject pronouns, which follow the verb when the subject is inverted: "vois-tu", "disent-ils", "a-t-on". A
hyphenated word with one of them after its first part is that verb and takes no "de", unless `invariable_plurals`
holds it."""

IMPERATIVE_PRONOUNS = ("moi", "toi", "le", "la", "les", "lui", "leur", "y", "en")
"""The object pronouns that close a verb in the imperative: "croyez-moi", "allez-y", "avouons-le". Office québécois de
la langue française, Banque de dépannage linguistique, "Trait d'union pour unir différents éléments du discours": "Le
trait d'union unit également le pronom personnel complément, qu'il soit complément direct ou indirect", as in
"Repose-toi" and "Dites-le-moi"; and "Ajout d'un S entre le verbe et les pronoms EN et Y": "Vas-y sans tarder",
"Manges-en autant que tu en veux". A hyphenated word whose last part is one of them is that verb and takes no "de",
unless `invariable_plurals` holds it. Only the last part counts, so "cessez-le-feu" stays a noun. A noun that ends in
one of them, such as "chez-moi", "revenez-y" or "chromosomes-Y", takes no "de" either."""

ELIDED_PRONOUNS = ("m", "t")
"""The elided pronouns "m'" and "t'" that close a verb in the imperative: "donnez-m'en", "souviens-t'en". Office
québécois de la langue française, "Verbes à l'impératif : ordre des pronoms et trait d'union": "Devant les pronoms en
et y, on fait l'élision des pronoms me et te (qui se substituent à moi et toi)", as in "Donnez-m'en un kilo" and
"Occupe-t'en". The word ends at the apostrophe, so a last part of the word that is one of them marks that verb only
when a mark of `elision_marks` follows it. A letter label keeps its "de": "lymphocytes-T"."""

INVARIABLE_PLURALS = ("abat-jour", "graffiti", "people", "rendez-vous", "garde-à-vous")
"""Nouns whose plural is the singular, and which take "de" after a round million. The plural check stops "abat-jour",
"graffiti" and "people", which have no part that ends in "s", "x" or "z". The pronoun check stops "rendez-vous" and
"garde-à-vous", which have the form of a verb with an inverted subject. The French Wiktionnaire gives "abat-jour" as
invariable in the traditional spelling, "graffiti" as a plural of "graffito", "people" as its own plural,
"rendez-vous" as invariable, and "garde-à-vous" as "masculin, singulier et pluriel identiques"."""

ASPIRATED_H = (
    "hache", "hagard", "haie", "haillon", "haine", "haïr", "hall", "halo", "halte", "hamac", "hambourg", "hamburger",
    "hameau", "hampe", "hamster", "hanche", "handicap", "hangar", "hanter", "happer", "harceler", "hardi", "harem",
    "hareng", "harfang", "hargne", "haricot", "harnais", "harpe", "hasard", "hâte", "hausse", "haut", "havre", "hennir",
    "hérisser", "hernie", "héron", "héros", "hêtre", "heurter", "hibou", "hic", "hideur", "hiérarchie", "hippie",
    "hisser", "hocher", "hockey", "hollande", "homard", "hongr", "honte", "hoquet", "horde", "hors", "hotte", "houblon",
    "houle", "housse", "huard", "hublot", "huche", "huer", "huit", "humer", "hurler", "huron", "husky", "hutte",
)
"""The principal words with an aspirated h, as the Office québécois de la langue française lists them, with the starts
"hongr" and "hambourg" from its page "Noms propres : quand faire l'élision": "(par exemple, hongrois : de Hongrie)",
"les habitants de Hambourg". The French Wiktionnaire marks "Hambourg" and the noun "hambourgeois" as "h aspiré". A
word that starts with one of them, less a final "e", "er" or "ir" when four letters remain, has an aspirated h, as
the derived words of the list do: "handicapés", "hauteurs", "hockeyeurs", "harceleurs", "hérissons"."""

MUTE_H = (
    "hallucin", "halogèn", "haltè", "haltér", "hallali", "hallo", "hippiq", "hippism", "huitre", "hurluberlu",
)
"""The starts of words with a mute h that the start of an `aspirated_h` word would match, as the French Wiktionnaire
gives them with no aspirated-h mark: "hallucination", "halogène", "haltère", "hippique", "hippisme" (\\i.pism\\,
"h muet"), "huitre"."""


def _unit(one: str, gender: str = "masculine", other: str | None = None, many: str | None = None) -> dict:
    """A unit: its name for one, for other numbers and after "million", and its gender. The name after a million
    takes "de", or "d'" before a vowel or a mute h: "un million d'euros", "deux millions de kilomètres"."""
    other = other or one + "s"
    de = "d'" if other[0] in "aeiouyéèêàâîôûh" and not other.startswith(("hertz", "huit")) else "de "
    return {"one": one, "other": other, "many": many or de + other, "gender": gender}


UNITS = {
    "kg": _unit("kilogramme"),
    "g": _unit("gramme"),
    "mg": _unit("milligramme"),
    "km": _unit("kilomètre"),
    "m": _unit("mètre"),
    "cm": _unit("centimètre"),
    "mm": _unit("millimètre"),
    "m2": _unit("mètre carré", other="mètres carrés", many="de mètres carrés"),
    "km2": _unit("kilomètre carré", other="kilomètres carrés", many="de kilomètres carrés"),
    "cm2": _unit("centimètre carré", other="centimètres carrés", many="de centimètres carrés"),
    "m3": _unit("mètre cube", other="mètres cubes", many="de mètres cubes"),
    "cm3": _unit("centimètre cube", other="centimètres cubes", many="de centimètres cubes"),
    "km/h": _unit("kilomètre par heure", other="kilomètres par heure", many="de kilomètres par heure"),
    "mg/ml": _unit("milligramme par millilitre", other="milligrammes par millilitre",
                   many="de milligrammes par millilitre"),
    "km/s": _unit("kilomètre par seconde", other="kilomètres par seconde", many="de kilomètres par seconde"),
    "lb": _unit("livre", "feminine"),
    "m/s": _unit("mètre par seconde", other="mètres par seconde", many="de mètres par seconde"),
    "tr/min": _unit("tour par minute", other="tours par minute", many="de tours par minute"),
    "l": _unit("litre"),
    "L": _unit("litre"),
    "ml": _unit("millilitre"),
    "mL": _unit("millilitre"),
    "cl": _unit("centilitre"),
    "cL": _unit("centilitre"),
    "dl": _unit("décilitre"),
    "dL": _unit("décilitre"),
    "m²": _unit("mètre carré", other="mètres carrés", many="de mètres carrés"),
    "km²": _unit("kilomètre carré", other="kilomètres carrés", many="de kilomètres carrés"),
    "m³": _unit("mètre cube", other="mètres cubes", many="de mètres cubes"),
    "ha": _unit("hectare"),
    "h": _unit("heure", "feminine"),
    "min": _unit("minute", "feminine"),
    "mn": _unit("minute", "feminine"),
    "s": _unit("seconde", "feminine"),
    "sec": _unit("seconde", "feminine"),
    "cts": _unit("centime"),
    **{symbol: _unit("cuillère à soupe", "feminine", "cuillères à soupe") for symbol in ("c. à soupe", "c. à s.")},
    **{symbol: _unit("cuillère à café", "feminine", "cuillères à café") for symbol in ("c. à café", "c. à c.")},
    "c. à thé": _unit("cuillère à thé", "feminine", "cuillères à thé"),
    "c. à table": _unit("cuillère à table", "feminine", "cuillères à table"),
    "°C": _unit("degré Celsius", other="degrés Celsius", many="de degrés Celsius"),
    "°F": _unit("degré Fahrenheit", other="degrés Fahrenheit", many="de degrés Fahrenheit"),
    "°": _unit("degré"),
    "Hz": _unit("hertz", other="hertz"),
    "kHz": _unit("kilohertz", other="kilohertz"),
    "MHz": _unit("mégahertz", other="mégahertz"),
    "GHz": _unit("gigahertz", other="gigahertz"),
    "kW": _unit("kilowatt"),
    "MW": _unit("mégawatt"),
    "Wh": _unit("wattheure"),
    "kWh": _unit("kilowattheure"),
    "hPa": _unit("hectopascal"),
    "kPa": _unit("kilopascal"),
    "kcal": _unit("kilocalorie", "feminine"),
    "ko": _unit("kilooctet"),
    "Ko": _unit("kilooctet"),
    "Mo": _unit("mégaoctet"),
    "Go": _unit("gigaoctet"),
    "To": _unit("téraoctet"),
    "Kio": _unit("kibioctet"),
    "Mio": _unit("mébioctet"),
    "Gio": _unit("gibioctet"),
    "Tio": _unit("tébioctet"),
    "kbit/s": _unit("kilobit par seconde", other="kilobits par seconde", many="de kilobits par seconde"),
    "Mbit/s": _unit("mégabit par seconde", other="mégabits par seconde", many="de mégabits par seconde"),
    "Mb/s": _unit("mégabit par seconde", other="mégabits par seconde", many="de mégabits par seconde"),
    "Gb/s": _unit("gigabit par seconde", other="gigabits par seconde", many="de gigabits par seconde"),
    "Gbit/s": _unit("gigabit par seconde", other="gigabits par seconde", many="de gigabits par seconde"),
    "t": _unit("tonne", "feminine"),
    "µm": _unit("micromètre"),
    "nm": _unit("nanomètre"),
    "µg": _unit("microgramme"),
    "cm²": _unit("centimètre carré", other="centimètres carrés", many="de centimètres carrés"),
    "mm²": _unit("millimètre carré", other="millimètres carrés", many="de millimètres carrés"),
    "cm³": _unit("centimètre cube", other="centimètres cubes", many="de centimètres cubes"),
    "dm": _unit("décimètre"),
    "ms": _unit("milliseconde", "feminine"),
    "W": _unit("watt"),
    "V": _unit("volt"),
    "kV": _unit("kilovolt"),
    "mV": _unit("millivolt"),
}

EVERYDAY_UNITS = {
    "kg": _unit("kilo"),
    "km/h": _unit("kilomètre à l'heure", other="kilomètres à l'heure", many="de kilomètres à l'heure"),
    "°C": _unit("degré"),
}
"""The names of three units in everyday speech, which `unit_names="everyday"` says, the default. `UNITS` holds the names
in full, which `unit_names="full"` says. "Kilo" is "Kilogramme" (Wiktionnaire, "kilo"). For "kilomètre", Grevisse, Le Français
correct, § 1107, keeps "par heure" for "un usage technique" and gives "à l'heure" for "un usage courant". A temperature
is said in "degrés" with no scale: "il faisait trente-cinq degrés à l'ombre" (Wiktionnaire, "à l'ombre"). A degree
Fahrenheit keeps its scale, because a French listener takes a bare degree as Celsius."""


def _currency(
    symbols: list[str],
    one: str,
    gender: str,
    minor: str,
    minor_gender: str = "masculine",
    other: str | None = None,
    minor_other: str | None = None,
) -> dict:
    major = _unit(one, gender, other)
    cents = _unit(minor, minor_gender, minor_other)
    return {"symbols": symbols, **major, "minor": cents}


EURO = _currency(["€", "EUR"], "euro", "masculine", "centime")
DOLLAR = _currency(["$", "US$", "$US", "$ US", "$\u00a0US", "USD"], "dollar", "masculine", "cent")
POUND = _currency(["£", "GBP"], "livre", "feminine", "penny", "masculine", minor_other="pence")
FRANC = _currency(["CHF"], "franc suisse", "masculine", "centime", other="francs suisses")
CANADIAN = _currency(
    ["CA$", "C$", "$CA", "$ CA", "$\u00a0CA", "CAD"], "dollar canadien", "masculine", "cent", other="dollars canadiens"
)
CANADIAN["many"] = "de dollars canadiens"
FRANC["many"] = "de francs suisses"
POUND["minor"]["many"] = "de pence"

COLORS = {
    "000000": "noir",
    "000080": "bleu marine",
    "0000ff": "bleu",
    "008000": "vert",
    "008080": "sarcelle",
    "00ff00": "citron vert",
    "00ffff": "cyan",
    "800000": "bordeaux",
    "800080": "violet",
    "808000": "olive",
    "808080": "gris",
    "c0c0c0": "argent",
    "ff0000": "rouge",
    "ff00ff": "magenta",
    "ffa500": "orange",
    "ffc0cb": "rose",
    "ffff00": "jaune",
    "ffffff": "blanc",
}
"""The sixteen HTML 4 colour names and orange and pink, from the ovos-color-parser palette `fr-FR/dot-net-colors.json`
. The rest of that palette is machine-translated and is left out. Any other colour reads as
its digits."""

# DGFiP, "Description du fichier FANTOIR des voies et lieux-dits", section 2.5 "Nature de la voie", and
# formalitesvalides.fr, Fiche 24 "Table des abréviations admises" (norm AFNOR Z 10-011): the abbreviation of each
# type of street. The Fiche 24 reading wins where the two tables spell a type alike, and where FANTOIR gives it with
# no accent. A form with two names (DARS, SEN, VALL, CALL), a form that FANTOIR writes with no accent that French
# has (CHT, FOR, ILE), a form equal to its name, `bd`, which `titles` reads, `env`, which `abbreviations` reads,
# and the forms that are also a word before a name or after a house number (`voir`, `ter`, `mais`, `pas`, `pot`)
# carry no entry.
STREET_TYPES = {
    "ach": "ancien chemin", "all": "allée", "angl": "angle", "arc": "arcade", "art": "ancienne route",
    "aut": "autoroute", "av": "avenue", "ber": "berge", "brg": "bourg", "brtl": "bretelle", "bsn": "bassin",
    "can": "canal", "car": "carrefour", "casr": "caserne", "cc": "chemin communal", "cf": "chemin forestier",
    "cha": "chasse", "che": "chemin", "chem": "cheminement", "chl": "chalet", "chp": "champ", "chv": "chemin vicinal",
    "cite": "cité", "cive": "coursive", "clr": "couloir", "cor": "corniche", "coro": "coron", "cpg": "camping",
    "cr": "chemin rural", "crs": "cours", "crx": "croix", "ctr": "contour", "ctre": "centre", "dig": "digue",
    "dom": "domaine", "dra": "draille", "dsc": "descente", "embr": "embranchement", "emp": "emplacement",
    "enc": "enclos", "esc": "escalier", "esp": "esplanade", "espa": "espace", "fg": "faubourg",
    "fon": "fontaine", "fos": "fosse", "frm": "ferme", "gal": "galerie", "gbd": "grand boulevard",
    "gpl": "grande place", "gr": "grand rue", "hab": "habitation", "ham": "hameau", "hip": "hippodrome",
    "hle": "halle", "hlg": "halage", "htr": "hauteur", "imp": "impasse", "jard": "jardin", "jte": "jetée",
    "lice": "lices", "lign": "ligne", "lot": "lotissement", "mne": "morne", "mrn": "marina",
    "mte": "montée", "nte": "nouvelle route", "pae": "petite avenue", "pass": "passe",
    "pch": "petit chemin", "pche": "porche", "phar": "phare", "pist": "piste", "pkg": "parking", "pl": "place",
    "plag": "plage", "plci": "placis", "ple": "passerelle", "pln": "plaine", "plt": "plateau", "pnt": "pointe",
    "porq": "portique", "post": "poste", "pro": "promenade", "prom": "promenade",
    "prt": "petite route", "prv": "parvis", "pte": "porte", "ptr": "petite rue", "ptte": "placette",
    "qua": "quartier", "rac": "raccourci", "rem": "rempart", "rle": "ruelle", "roc": "rocade", "rpe": "rampe",
    "rpt": "rond-point", "rtd": "rotonde", "rte": "route", "ruet": "ruette", "ruis": "ruisseau", "rult": "ruellette",
    "rve": "ravine", "sq": "square", "stde": "stade", "tpl": "terre-plein", "tra": "traverse",
    "trab": "traboule", "trn": "terrain", "trt": "tertre", "tsse": "terrasse", "tun": "tunnel",
    "vc": "voie communale", "vche": "vieux chemin", "ven": "venelle", "vge": "village", "viad": "viaduc",
    "vil": "ville", "vla": "villa", "voy": "voyeul", "vte": "vieille route",
}


VERSE_BOOKS = ["Genèse", "Exode", "Lévitique", "Nombres", "Deutéronome", "Josué", "Juges", "Ruth", "Samuel", "Rois",
               "Chroniques", "Esdras", "Néhémie", "Esther", "Job", "Psaume", "Psaumes", "Proverbes", "Ecclésiaste", "Isaïe",
               "Ésaïe", "Jérémie", "Ézéchiel", "Daniel", "Osée", "Joël", "Amos", "Michée", "Matthieu", "Marc", "Luc", "Jean",
               "Actes", "Romains", "Corinthiens", "Galates", "Éphésiens", "Philippiens", "Colossiens",
               "Thessaloniciens", "Timothée", "Tite", "Hébreux", "Jacques", "Pierre", "Jude", "Apocalypse",
               "Jonas", "Zacharie", "Malachie", "Habacuc", "Aggée", "Abdias", "Nahum", "Sophonie", "Cantique", "Sagesse",
               "Sourate", "Coran", "Mt", "Mc", "Lc", "Jn", "Rm", "Ac", "Gn", "Ex", "Ps", "Is", "Jr"]
"""The books of the Bible and their abbreviations, and the Koran, whose chapter and verse, `Jean 3:16`, look like a clock time and a ratio."""


_WINDS = {"N": "nord", "S": "sud", "E": "est", "O": "ouest", "W": "ouest"}
COMPASS_POINTS = {
    points: "-".join(_WINDS[letter] for letter in points)
    for west in "OW" for points in ("N", "S", "E", west, "NE", "SE", "N" + west, "S" + west, "NNE", "ENE", "ESE", "SSE",
                                    "SS" + west, west + "S" + west, west + "N" + west, "NN" + west)}
"""The sixteen winds and their names (Wiktionnaire, "NO": "Nord-ouest", and "NNE": "Nord-nord-est"). Weather reports
also write `W` for west."""


ORDINAL_MARKS = {
        "masculine": ["er", "\u1d49\u02b3"],
        "feminine": ["re", "ère", "ere", "\u02b3\u1d49"],
        "masculine_plural": ["ers", "\u1d49\u02b3\u02e2"],
        "feminine_plural": ["res", "ères", "eres", "\u02b3\u1d49\u02e2"],
        "other": ["e", "ème", "eme", "\u1d49", "\u1d49\u1d50\u1d49"],
        "other_plural": ["es", "èmes", "emes", "\u1d49\u02e2", "\u1d49\u1d50\u1d49\u02e2"],
        "second": ["nd", "d", "\u207f\u1d48", "\u1d48"],
        "second_feminine": ["nde", "de", "\u207f\u1d48\u1d49", "\u1d48\u1d49"],
        "second_plural": ["nds", "ds", "\u207f\u1d48\u02e2", "\u1d48\u02e2"],
        "second_feminine_plural": ["ndes", "des", "\u207f\u1d48\u1d49\u02e2", "\u1d48\u1d49\u02e2"],
}

DATA = freeze(
    {
        "fraction_denominators": ("1000",),
        "number_marks": {"Latn": [{"decimal": ".,", "group": GROUP}, {"decimal": ",.", "group": GROUP}]},
        "number_gaps": ["", " ", "\u00a0", "\u202f"],
        "elision_marks": ["'", "\u2019"],
        "defaults": {
            "date_order": "DMY",
            "clock": "24h",
            "minute_style": "number",
            "decimal_mark": ",",
            "scale": "long",
            "register": "formal",
            "unit_names": "everyday",
        },
        "sign_words": {"-": "moins", "+": "plus"},
        "decimal_word": "virgule",
        "decimal_break": ",",
        "digit_words": ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf"],
        "leads": {"#": "numéro", "-": ""},
        "idioms": {
            "24h/24": "vingt-quatre heures sur vingt-quatre",
            "24 h/24": "vingt-quatre heures sur vingt-quatre",
            "7j/7": "sept jours sur sept",
            "7 j/7": "sept jours sur sept",
            "50/50": "cinquante-cinquante",
        },
        "range_word": "à",
        "range_marks": ["-", "–"],
        "ordinal_nouns": [
            "page", "l'an", "les années", "des années", "aux années", "numéro", "numéros", "paragraphe", "article",
        ],
        "scale_nouns": [
            "million", "millions", "milliard", "milliards", "billion", "billions", "billiard", "billiards",
            "trillion", "trillions",
        ],
        "no_de_words": NO_DE_WORDS,
        "no_de_adjectives": NO_DE_ADJECTIVES,
        "no_de_participles": NO_DE_PARTICIPLES,
        "inverted_pronouns": INVERTED_PRONOUNS,
        "imperative_pronouns": IMPERATIVE_PRONOUNS,
        "elided_pronouns": ELIDED_PRONOUNS,
        "invariable_plurals": INVARIABLE_PLURALS,
        "aspirated_h": ASPIRATED_H,
        "mute_h": MUTE_H,
        "eliding_h": ["haïti"],
        "eliding_y": ["yeux", "yeuse"],
        "no_elision": ["oui", "ouistiti"],
        "clock_marks": [{"mark": ":", "seconds": True, "needs": "evidence"}],
        "dimension_marks": ["x", "×"],
        "dimension_word": "par",
        "time_words": ["à", "vers", "dès", "avant", "après", "jusqu'à", "depuis"],
        "time_leads": ["il est", "il était", "il sera", "il est déjà", "il est maintenant", "il est presque",
                       "il est environ", "il est exactement"],
        "duration_words": ["durée", "dure", "duré", "temps", "chrono", "tour", "pendant", "en", "piste", "fait",
                           "chanson", "chansons", "morceau", "morceaux", "clip", "clips", "allure", "gainage", "titre", "extrait",
                           "bande-annonce", "passage", "record", "version", "vidéo", "vidéos", "podcast", "podcasts",
                           "minuteur", "minuteurs", "reste"],
        "verse_books": VERSE_BOOKS,
        "ratio_words": ["ratio", "ratios", "rapport", "rapports", "proportion", "proportions", "échelle", "dilution", "cote",
                        "score", "scores", "verset", "versets", "chapitre", "psaume", "psaumes"],
        "shape_words": ["écran", "écrans", "format", "formats", "image", "images", "vidéo", "vidéos", "télé", "télés",
                        "télévision", "téléviseur", "téléviseurs", "moniteur", "moniteurs", "projecteur", "affichage",
                        "photo", "photos"],
        "screen_shapes": ["16:9", "9:16", "16:10", "4:3", "3:4", "21:9", "32:9", "18:9", "5:4", "4:5"],
        "report_words": ["rapport", "rapports"],
        "proportion_words": ["ratio", "ratios", "proportion", "proportions", "dilution", "dosage"],
        "proportion_link": "pour",
        "map_words": ["échelle", "échelles", "carte", "cartes", "plan", "plans", "maquette", "maquettes"],
        "span_words": ["en", "pendant", "durant", "dure", "durée", "duré", "temps", "chrono"],
        "wind_words": ["vent", "vents", "rafale", "rafales", "brise", "brises", "houle", "houles"],
        "heading_words": ["direction", "cap"],
        "compass_points": COMPASS_POINTS,
        "weekday_words": ["le", "du", "au", "chaque", "dès", "jusqu'au"],
        "date_leads": ["le", "du", "au", "dès", "avant", "après", "depuis", "jusqu'au"],
        "score_words": ["score", "scores", "match", "gagne", "gagné", "gagnent", "gagner", "remporte", "remporté",
                        "remportent", "bat", "battu", "battent", "battus", "perd", "perdu", "perdent", "impose",
                        "battue", "battues", "finale", "imposent", "mène", "mènent", "menait", "victoire", "défaite", "nul",
                        "égalité", "mi-temps", "vainqueur", "vainqueurs"],
        "day_periods": {"am": ["am", "a.m.", "AM", "A.M."], "pm": ["pm", "p.m.", "PM", "P.M."]},
        "day_part_words": {"morning": "du matin", "afternoon": "de l'après-midi", "evening": "du soir"},
        "minute_phrases": {"15": "et quart", "30": "et demie", "45": "moins le quart"},
        "months": MONTHS,
        "month_abbreviations": {**MONTH_ABBREVIATIONS, "aout": 8},
        "weekdays": {"lun": "lundi", "mar": "mardi", "mer": "mercredi", "jeu": "jeudi", "ven": "vendredi",
                     "sam": "samedi", "dim": "dimanche"},
        "scales": {
            "k": "mille",
            "K": "mille",
            "M": "million",
            "Md": "milliard",
            "Mds": "milliard",
            "Mrd": "milliard",
            "Mio": "million",
            "Mia": "milliard",
            "million": "million",
            "millions": "million",
            "milliard": "milliard",
            "milliards": "milliard",
        },
        "currencies": {"EUR": EURO, "USD": DOLLAR, "GBP": POUND, "CHF": FRANC, "CAD": CANADIAN},
        "percent": {"signs": ["%", "‰", "%o"], "position": "after", "word": "pour cent", "permille_word": "pour mille"},
        "units": UNITS,
        "everyday_units": EVERYDAY_UNITS,
        "spaced_unit_symbols": ["s"],
        "symbols": {"%": "percent", "‰": "percent", "$": "money", "£": "money", "€": "money"},
        "operators": {"+": "plus", "−": "moins", "×": "fois", "÷": "divisé par", "=": "égale"},
        "color_words": ["couleur", "couleurs", "teinte", "teintes", "coloris", "rgb", "hexadécimal"],
        "colors": COLORS,
        "year_words": [
            "en",
            "depuis",
            "jusqu'en",
            "dès",
            "vers",
            "année",
            "années",
            "avant",
            "après",
            "millésime",
            "circa",
        ],
        "year_links": ["et", "ou", "à"],
        "function_words": [
            "le",
            "la",
            "les",
            "l'",
            "un",
            "une",
            "des",
            "de",
            "du",
            "et",
            "ou",
            "mais",
            "donc",
            "or",
            "ni",
            "car",
            "à",
            "au",
            "aux",
            "en",
            "dans",
            "sur",
            "sous",
            "pour",
            "par",
            "avec",
            "sans",
            "chez",
            "entre",
            "vers",
            "il",
            "elle",
            "on",
            "nous",
            "vous",
            "ils",
            "elles",
            "je",
            "tu",
            "ce",
            "cet",
            "cette",
            "ces",
            "est",
            "était",
            "a",
            "ont",
            "avait",
            "fut",
            "sont",
            "que",
            "qui",
            "où",
            "quand",
            "puis",
            "alors",
            "ne",
            "pas",
            "se",
            "sa",
            "son",
            "ses",
            "leur",
            "leurs",
            "mon",
            "ma",
            "mes",
            "dont",
            "si",
            "lors",
            "pendant",
            "depuis",
            "avant",
            "après",
            "jusqu'à",
            "déjà",
            "encore",
            "aujourd'hui",
            "maintenant",
            "tout",
            "tous",
            "toute",
            "toutes",
        ],
        "phone_words": [
            "tel",
            "tél",
            "téléphone",
            "telephone",
            "appelez",
            "appeler",
            "appel",
            "composez",
            "composer",
            "joindre",
            "portable",
            "mobile",
            "fax",
            "sms",
            "whatsapp",
        ],
        "short_codes": ["15", "17", "18", "112", "114", "115", "119", "191", "196", "3018", "3020", "3114", "3230", "3615",
                        "3635", "3639", "3646", "3919", "3939", "3949"],
        "list_links": ["et", "ou"],
        "phone_shapes": [],
        "phone_unit_shapes": [],
        "phone_kept_shapes": [],
        "no_phone_shapes": [],
        "phone_reading": "pairs",
        "roman_headings": [
            "chapitre",
            "acte",
            "tome",
            "livre",
            "partie",
            "article",
            "titre",
            "volume",
            "section",
            "scène",
            "séance",
            "classe",
            "niveau",
            "phase",
            "annexe",
            "planche",
            "cahier",
        ],
        "roman_names": [
            "Alexandre",
            "Alexis",
            "Alphonse",
            "Amédée",
            "Anne",
            "Baudouin",
            "Benoît",
            "Boniface",
            "Boris",
            "Casimir",
            "Catherine",
            "Charles",
            "Childéric",
            "Christian",
            "Clément",
            "Clovis",
            "Constantin",
            "Dagobert",
            "Édouard",
            "Élisabeth",
            "Étienne",
            "Ferdinand",
            "François",
            "Frédéric",
            "Georges",
            "Grégoire",
            "Guillaume",
            "Gustave",
            "Henri",
            "Hugues",
            "Innocent",
            "Isabelle",
            "Jacques",
            "Jean",
            "Jean-Paul",
            "Joseph",
            "Jules",
            "Léon",
            "Léopold",
            "Lothaire",
            "Louis",
            "Louis-Philippe",
            "Marguerite",
            "Marie",
            "Mathias",
            "Maximilien",
            "Michel",
            "Napoléon",
            "Nicolas",
            "Olaf",
            "Otton",
            "Paul",
            "Pépin",
            "Philippe",
            "Pie",
            "Pierre",
            "Ramsès",
            "Richard",
            "Robert",
            "Rodolphe",
            "Sigismond",
            "Sixte",
            "Théodore",
            "Urbain",
            "Victor",
            "Victoria",
            "Vladimir",
        ],
        "titles": {
            "M.": "Monsieur",
            "MM.": "Messieurs",
            "Mme": "Madame",
            "Mmes": "Mesdames",
            "Mlle": "Mademoiselle",
            "Mlles": "Mesdemoiselles",
            "Mme.": "Madame",
            "Mlle.": "Mademoiselle",
            "Dr": "Docteur",
            "Dr.": "Docteur",
            "Pr": "Professeur",
            "Pr.": "Professeur",
            "Mgr": "Monseigneur",
            "St": "Saint",
            "St.": "Saint",
            "Ste": "Sainte",
            "Ste.": "Sainte",
            "Me": "Maître",
            "M\u1d49": "Maître",
            "bd": "boulevard",
            "boul.": "boulevard",
        },
        "name_particles": ["le", "la", "de", "du", "des", "d'", "l'"],
        "abbreviations": {
            "etc.": "et cetera", "c.-à-d.": "c'est-à-dire", "p. ex.": "par exemple", "&": "et", "cf.": "confer",
            "env.": "environ", "av. J.-C.": "avant Jésus-Christ", "apr. J.-C.": "après Jésus-Christ",
            "ap. J.-C.": "après Jésus-Christ",
        },
        "rate_words": {
            "mois": "mois", "an": "an", "année": "année", "jour": "jour", "j": "jour", "semaine": "semaine",
            "heure": "heure", "h": "heure", "nuit": "nuit", "personne": "personne",
        },
        "sentence_final": ["etc.", "env.", "av. J.-C.", "apr. J.-C.", "ap. J.-C."],
        "pronoun_titles": ["Me"],
        "street_titles": ["bd"],
        "address_position": "first",
        "address_suffixes": STREET_TYPES,
        "title_exceptions": ["Me Too"],
        "number_abbreviations": {
            "n°": "numéro",
            "N°": "numéro",
            "nº": "numéro",
            "Nº": "numéro",
            "§": "paragraphe",
            "§§": "paragraphes",
            "p.": "page",
            "pp.": "pages",
            "art.": "article",
            "Art.": "Article",
            "chap.": "chapitre",
            "Chap.": "Chapitre",
            "vol.": "volume",
            "Vol.": "Volume",
            "fig.": "figure",
            "Fig.": "Figure",
        },
        "ordinal_marks": ORDINAL_MARKS,
        "ordinal_spellings": tuple(mark for marks in ORDINAL_MARKS.values() for mark in marks),
        "feminine_nouns": FEMININE_NOUNS,
        "preposed_adjectives": PREPOSED_ADJECTIVES,
        "adjective_links": ["et", "ou"],
        "adjective_adverbs": ["très", "si", "plus", "bien", "assez", "trop"],
        "no_noun_words": ["contre", "ensemble", "voici", "voilà"],
        "determiners": DETERMINERS,
        "era_abbreviations": ["av. J.-C.", "apr. J.-C.", "ap. J.-C."],
        "label_links": [", ", " et ", " ou ", " à ", "-", "–"],
        "mixed_word": "et",
        "mixed_half": {"feminine": "demie", "other": "demi"},
        "patterns": {
            "date_day_month": _DAY + _SPACE + _MONTH + "(?:" + _SPACE + _YEAR + ")?",
            "date_month_year": _MONTH + _SPACE + _YEAR,
            "clock_hour": "([0-9][0-9]?)" + _SPACE + "?[hH](?:" + _SPACE + "?([0-9][0-9]))?",
            "expression": "[-−]?[0-9]+(?: ?[+−×÷=] ?[-−]?[0-9]+)+",
        },
    }
)

VARIETIES = (
    Variety("fr-FR"),
    Variety(
        "fr-CA",
        freeze(
            {
                "units": {"pi": _unit("pied"), "po": _unit("pouce")},
                "phone_reading": "digits",
                "phone_shapes": [
                    "[(][2-9][0-9]{2}[)] [2-9][0-9]{2}[- ][0-9]{4}",
                    "[2-9][0-9]{2}-[2-9][0-9]{2}-[0-9]{4}",
                    "[2-9][0-9]{2} [2-9][0-9]{2}-[0-9]{4}",
                ],
                "currencies": {
                    "USD": {
                        "symbols": ["US$", "$US", "$ US", "$\u00a0US", "USD"],
                        "one": "dollar américain",
                        "other": "dollars américains",
                        "many": "de dollars américains",
                    },
                    "CAD": {
                        **{k: v for k, v in DOLLAR.items() if k != "symbols"},
                        "symbols": ["$", "CA$", "C$", "$CA", "$ CA", "$\u00a0CA", "CAD"],
                        "colloquial": {
                            "one": "piastre",
                            "other": "piastres",
                            "many": "de piastres",
                            "gender": "feminine",
                            "minor": {"one": "cenne", "other": "cennes", "many": "de cennes", "gender": "feminine"},
                        },
                    },
                },
            }
        ),
    ),
    Variety("fr-CH", freeze({"currencies": {"CHF": {"symbols": ["CHF", "Fr.", "fr."]}}})),
)


PLANS = FrozenMap(
    {
        **PHONE_PLANS,
        "BE": FrozenMap({"country_code": "32", "trunk": "0", "lengths": (8, 9)}),
        "CA": FrozenMap({"country_code": "1", "trunk": "1", "lengths": (10,)}),
        "CH": FrozenMap({"country_code": "41", "trunk": "0", "lengths": (9,)}),
    }
)
"""The numbering plans of the core and those of Belgium, Canada and Switzerland, where French is an official
language: the country calling code of ITU-T E.164, the trunk prefix and the lengths of the national significant
number."""


def _clock_edge(text: str, start: int, end: int) -> bool:
    """Whether no digit, and no mark of a number before a digit, continues text[start:end]. A dash does not
    continue it, so `9h-17h` is a range of two times. A slash after it does not either: the claim waits on the
    digit that the slash joins, so `4h/2` stays as written and `9h/17h` reads both times."""
    before = start == 0 or not (
        text[start - 1].isdecimal() or (text[start - 1] in "/:.," and start > 1 and text[start - 2].isdecimal())
    )
    after = end == len(text) or not (
        text[end].isdecimal() or (text[end] in ":.," and end + 1 < len(text) and text[end + 1].isdecimal())
    )
    return before and after


def _invariable(words: str) -> str:
    """The words of a numeral that stands for an ordinal: "cent" and "vingt" take no "s" (Académie française,
    "Nombres": "page deux cent ; page quatre-vingt ; l'an mille neuf cent"). "Millions" and "milliards" are nouns
    and keep theirs."""
    return " ".join(word[:-1] if word in ("cents", "quatre-vingts") else word for word in words.split(" "))


def _joined(words: str) -> str:
    """The words of a numeral with a hyphen on both sides of its "et": "vingt-et-une heures trente",
    "soixante-et-onze", "vingt-et-unième" (Conseil supérieur de la langue française, « Les rectifications de
    l'orthographe », 1990: "On lie par des traits d'union les numéraux formant un nombre complexe"). A voice can
    pause at a space, and a speaker makes no pause there."""
    return words.replace(" et ", "-et-")


class FrenchSpeller:
    """numtag cardinals and ordinals, and decimals that read the digits after the comma as one number when there are
    one or two of them."""

    def __init__(self):
        self.numtag = NumtagSpeller({MASCULINE: "masculine", FEMININE: "feminine"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return _joined(self.numtag.cardinal(digits, features, request))

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return _joined(self.numtag.ordinal(digits, Features(gender=features.gender or MASCULINE), request))

    def year(self, digits: str, features: Features, request: Request) -> str:
        """A year reads as a cardinal in which "cent" and "vingt" stay singular at its end, as numerals that
        stand for an ordinal do: "mille neuf cent", "mille neuf cent quatre-vingt", "deux mille quatre-vingt"
        (Académie française, "Nombres")."""
        return _invariable(self.cardinal(digits, Features(), request))

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """ "trois virgule cinq", "trois virgule cent quarante-et-un", "trois virgule zéro cinq". A fraction of one to
        four digits reads as one number after its leading zeros, each said "zéro": Bolon, « L'enseignement des
        décimaux à l'école élémentaire », Grand N 52, « six virgule vingt-cinq » (one to three digits), and Wiktionnaire,
        « virgule », « trois virgule quatorze cent seize » (four digits). The zero is eSpeak NG behaviour, and
        Eduscol keeps it in « 3 virgule 08 ». A longer fraction reads digit by digit, as no usage source shows a
        longer one as a number."""
        whole = self.cardinal(integer or "0", Features(), request)
        if len(fraction) <= 4:
            rest = fraction.lstrip("0")
            zeros = ["zéro"] * (len(fraction) - len(rest))
            tail = " ".join([*zeros, *([self.cardinal(rest, Features(), request)] if rest else [])])
        else:
            tail = spell_digits(fraction, request)
        return f"{whole} {request.data['decimal_word']} {tail}"

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        """ "un demi", "deux tiers", "trois quarts", "cinq huitièmes", "un centième". The other fraction names are
        masculine nouns, but "demi" before a noun agrees through its article only: "une demi-heure" (Wiktionnaire,
        "demi"), so a half takes the gender of `features`. Hyphens keep the name of the part one word, "un
        cent-vingt-cinquième", because "cent vingt-cinquièmes" is also 100/25."""
        bottom = denominator.lstrip("0")
        top = self.cardinal(numerator, features if bottom == "2" else Features(), request)
        plural = numerator.lstrip("0") != "1"
        names = {"2": ("demi", "demis"), "3": ("tiers", "tiers"), "4": ("quart", "quarts")}.get(bottom)
        if names is not None:
            return f"{top} {names[plural]}"
        part = self.ordinal(denominator, Features(), request).replace(" ", "-")
        return f"{top} {part}{'s' if plural else ''}"


SPELLER = FrenchSpeller()


@lru_cache(maxsize=8)
def _feminine(nouns: tuple[str, ...]) -> frozenset[str]:
    return frozenset(nouns)


@lru_cache(maxsize=1)
def noun_genders() -> dict[str, str]:
    """The gender of each noun of `data/wiktionary/fr_noun_genders.json`, by its singular as the list writes it:
    "masculine", "feminine", or "both" for a word of both categories or of several genders, as "élève"."""
    path = files("text2spoken") / "data" / "wiktionary" / "fr_noun_genders.json"
    table = json.loads(path.read_text(encoding="utf-8"))
    return {**dict.fromkeys(table["masculine"], "masculine"), **dict.fromkeys(table["feminine"], "feminine"),
            **dict.fromkeys(table["both"], "both")}


def _part_singulars(word: str) -> Iterator[str]:
    """`_singulars` of a word, and for a word with a hyphen, the word whose parts each lose a final "s" or "x", as
    "grands-mères" gives "grand-mère" and "eaux-de-vie" "eau-de-vie". Office québécois de la langue française,
    Vitrine linguistique, "Pluriel des noms composés": "Les deux éléments prennent la marque du pluriel lorsqu'il
    s'agit de deux noms dont le second qualifie le premier, d'un nom et d'un adjectif ou d'un adjectif et d'un nom",
    as "des coffres-forts", "des basses-cours", "des ronds-points"."""
    yield from _singulars(word)
    if "-" in word:
        yield "-".join(part[:-1] if len(part) > 2 and part.endswith(("s", "x")) else part for part in word.split("-"))


def _singulars(word: str) -> Iterator[str]:
    """The word, then the singulars that its plural can have: less a final "s" or "x", and "-al" or "-ail" for "-aux".
    A noun takes "s" in the plural, as the OQLF page on the plural of foreign words gives the general rule (see
    `_counted`), and the Office québécois de la langue française, Vitrine linguistique, gives the rest: "La plupart des
    noms qui se terminent en -au et en -eu ainsi que tous les noms qui se terminent en -eau prennent un x au pluriel"
    ("Pluriel des noms en -au, -eau et -eu"), "La plupart des noms qui se terminent en -al forment leur pluriel en
    -aux" ("Pluriel des noms en -al"), and "bail, corail, émail, fermail, gemmail, soupirail, travail, vantail, ventail
    et vitrail" form it "en -aux plutôt qu'en -ails" ("Pluriel des noms en -ail")."""
    yield word
    if word.endswith("aux"):
        yield word[:-3] + "al"
        yield word[:-3] + "ail"
    if word.endswith(("s", "x")):
        yield word[:-1]


def _noun_gender(word: str, data: FrozenMap) -> str | None:
    """The gender of a noun of `feminine_nouns` or of the noun list, in lowercase, and only then as the text writes
    it, because the list also holds proper nouns, such as "Année" and "Ami", and in the singular or the plural."""
    if word.lower() in _feminine(data["feminine_nouns"]):
        return "feminine"
    genders = noun_genders()
    for form in dict.fromkeys((word.lower(), word)):
        for singular in _part_singulars(form):
            if singular in genders:
                return genders[singular]
    return None


@lru_cache(maxsize=8)
def _stops(function_words: tuple[str, ...], no_de_words: tuple[str, ...], no_noun_words: tuple[str, ...]):
    return frozenset((*function_words, *no_de_words, *no_noun_words))


def _noun_after(words: Sequence[str], data: FrozenMap) -> GrammaticalGender | None:
    """The gender that the words after a number give it. "Des", or "de" and a plural determiner, starts a partitive,
    "un des", "une de ses", in which "une, forme féminine du pronom numéral un" agrees with the noun after it:
    "une des sculptrices", and "le féminin une ne peut être associé à un nom masculin" (Office québécois de la
    langue française, Banque de dépannage linguistique, "Accord du verbe avec un des… qui, un de ceux qui…").
    A number in digits after "des" counts the same noun, so the noun after it gives the gender: "1 des 3 voitures".

    An adjective of `preposed_adjectives` that marks a gender gives it, and one that marks none, or a link of
    `adjective_links` between two of them, passes to the next word, as in "une grande et belle maison" and "une
    jeune fille". An adverb of `adjective_adverbs` before such an adjective passes too: "une très belle maison". Then
    a noun of the list gives its gender, and a noun of both genders gives none. A function word of `function_words`,
    `no_de_words` or `no_noun_words` is no noun, although the list holds "de", "une" and "plus" as nouns, so it gives
    none either: "un de plus", "un des meilleurs films". The French Wiktionary gives the words of `no_noun_words`
    as no noun: "contre" a preposition, "ensemble" an adverb, "voici" and "voilà" a verb and a preposition; and the
    words of `adjective_adverbs` as adverbs ("Adverbes en français")."""
    adjectives = data["preposed_adjectives"]
    stops = _stops(tuple(data["function_words"]), tuple(data["no_de_words"]), tuple(data["no_noun_words"]))
    lowers = [word.lower() for word in words]
    start = 0
    if lowers[:1] == ["des"]:
        start = 1
    elif lowers[:1] == ["de"] and len(lowers) > 1 and data["determiners"].get(lowers[1]) == "plural":
        start = 2
    if start and start < len(lowers) and lowers[start].isdigit():
        start += 1
    for index in range(start, len(words)):
        lower = lowers[index]
        if lower in adjectives:
            if adjectives[lower] != "both":
                return GrammaticalGender(adjectives[lower])
            continue
        if index > start and lower in data["adjective_links"] and lowers[index - 1] in adjectives:
            continue
        if lower in data["adjective_adverbs"] and index + 1 < len(words) and lowers[index + 1] in adjectives:
            continue
        if lower in stops:
            return None
        gender = _noun_gender(words[index], data)
        return GrammaticalGender(gender) if gender in ("masculine", "feminine") else None
    return None


def _gender(context: SpanContext, noun: bool = True) -> GrammaticalGender:
    """The agreement order: the hint, the noun after the number, `default_gender`, then the file."""
    if context.hint is not None and context.hint.gender is not None:
        return context.hint.gender
    if noun and (found := _noun_after(context.after, context.request.data)) is not None:
        return found
    return context.request.params.default_gender.get(LANGUAGE.code) or MASCULINE


def _cardinal(digits: str, request: Request, gender: GrammaticalGender | None = None) -> str:
    return SPELLER.cardinal(digits, Features(gender=gender), request)


def _amount(amount: FrozenMap, request: Request, gender: GrammaticalGender | None = None) -> str:
    return amount_words(amount, request, Features(gender=gender))


def _name(record: FrozenMap, request: Request, written: str) -> str:
    """The unit or currency name for a written number: one for 0 and 1, "de ..." for a million."""
    return record.get(plural_category(request, written), record["other"])


_UNIT_NAMES = frozenset(unit["one"] for unit in UNITS.values())

_LABELLED = "fr_labelled"
"""The key of `Request.memo` that holds the starts of the cardinal and range spans that a label of `ordinal_nouns`
governs, as `FrenchCardinal` and `FrenchRange` find them."""


def _labelled(text: str, start: int, data: FrozenMap, nouns: Sequence[str]) -> bool:
    """Whether one of `nouns`, or its abbreviation in `number_abbreviations`, ends right before text[start:] with
    only spaces between, as in "page 80", "p. 80" and "l'an 800". A comma, a full stop or a word between them ends
    the label, so "Depuis un an, 21 personnes" holds none."""
    end = start
    while end and text[end - 1] in GROUP_SPACES:
        end -= 1
    for label in (*nouns, *(key for key, noun in data["number_abbreviations"].items() if noun in nouns)):
        begin = end - len(label)
        if begin >= 0 and text[begin:end].lower().replace("\u2019", "'") == label.lower() and not (
            begin and is_word_char(text[begin - 1])
        ):
            return True
    return False


def _word_before(text: str, start: int) -> tuple[str, int]:
    """The word that ends before text[start:] with only spaces between, with an elided article whole, as "l'", and
    its start; or "" when no such word is there."""
    end = start
    while end and text[end - 1] in GROUP_SPACES:
        end -= 1
    if end == start:
        return "", start
    begin = end
    while begin and (text[begin - 1].isalpha() or text[begin - 1] in "'\u2019"):
        begin -= 1
    return text[begin:end].replace("\u2019", "'"), begin


def _named(text: str, span: Span, data: FrozenMap) -> bool:
    """Whether the number names a numeral or a numéro: "Les numéraux employés comme noms sont précédés d'un
    déterminant. Ils expriment alors soit le chiffre, soit le numéro auquel ils correspondent", and "Employés comme
    noms, ces mots sont toujours invariables" (Office québécois de la langue française, Vitrine linguistique, "Les
    numéraux employés comme noms"). So a number right after a singular determiner of `determiners`, as in "le 21",
    names a number, as "le quatre-vingt de la rue des Érables (le numéro 80)" does ("Pluriel de vingt, de cent et de
    mille"). So does a number after a determiner and a word, as in "le joueur 1" and "la chambre 80", unless a
    plural word or an adjective of `preposed_adjectives` follows it, which belongs to the noun that the number
    counts: "le film 21 fois", "ce film 1 seule fois". So does the name of a unit, which no verb shares: "le train
    1 minute". A plural determiner counts: "les 21 pommes"."""
    determiners = data["determiners"]
    word, begin = _word_before(text, span.start)
    lower = word.lower()
    if determiners.get(lower, "plural") != "plural":
        return True
    if not word or lower in determiners or lower in data["function_words"] or not word.isalpha():
        return False
    if determiners.get(_word_before(text, begin)[0].lower()) is None:
        return False
    word = _word_after(text, span.end).lower()
    if word in data["preposed_adjectives"] or word in _UNIT_NAMES:
        return False
    return not word or not word.endswith(("s", "x", "z")) or word in data["function_words"]


def _word_after(text: str, end: int) -> str:
    """The word, with its hyphens, that follows text[:end] after spaces, or ""."""
    after = text[end:].lstrip(GROUP_SPACES)
    stop = 0
    while stop < len(after) and (after[stop].isalpha() or after[stop] == "-"):
        stop += 1
    return after[:stop]


def _counts(text: str, end: int, data: FrozenMap) -> bool:
    """Whether the number that ends at `end` counts the word after it: a noun of the noun list that is no function
    word, or an adjective of `preposed_adjectives`, as in "page 80 et 21 pages"."""
    word = _word_after(text, end)
    lower = word.lower()
    if not word or lower in _stops(tuple(data["function_words"]), tuple(data["no_de_words"]),
                                   tuple(data["no_noun_words"])):
        return False
    return lower in data["preposed_adjectives"] or _noun_gender(word, data) is not None


def _before_noun(text: str, end: int, data: FrozenMap) -> bool:
    """Whether a word that is no function word follows the number, as "an" in "de 1 an", so that the number is a
    determiner and names no figure, as in "de 1 à 10"."""
    lower = _word_after(text, end).lower()
    return bool(lower) and lower not in _stops(tuple(data["function_words"]), tuple(data["no_de_words"]),
                                               tuple(data["no_noun_words"]))


def _era(text: str, end: int, data: FrozenMap) -> bool:
    """Whether an era abbreviation of `era_abbreviations` follows the number, which is then a year: the Wiktionnaire
    gives "av. J.-C." and "apr. J.-C." as "Utilisé pour nommer les années, les siècles et les millénaires", and a
    year reads as `FrenchSpeller.year` does: "en quatre cent quatre-vingt avant Jésus-Christ"."""
    rest = text[end:].lstrip(GROUP_SPACES)
    return rest != text[end:] and rest.startswith(tuple(data["era_abbreviations"]))


_COUNTED = "fr_counted"
"""The key of `Request.memo` that maps the start of a cardinal or decimal span that a noun follows to the text
between the number and the noun, as `_counted` finds it, and to whether "de" elides before the noun."""

_ELIDING = frozenset("aeiouàâäéèêëîïôöùûüœæ")


def _aspirated_start(word: str) -> str:
    """The start that a word of `aspirated_h` gives its family: the word less a final "e", "er" or "ir" when four
    letters remain, so "hausse" gives "hauss" and "harceler" gives "harcel", and "huer" stays whole."""
    for ending in ("er", "ir", "e"):
        if word.endswith(ending) and len(word) - len(ending) >= 4:
            return word[: -len(ending)]
    return word


def _elides(word: str, data: FrozenMap) -> bool:
    """Whether "de" elides before `word`. A word that starts as a word of `eliding_h` does elides. Any other h elides
    unless the word is capitalised and not all in capitals, or starts as a word of `aspirated_h` does, and not as a
    word of `mute_h`. A y elides before a consonant, and before a vowel only in a word of `eliding_y`. The words of
    `no_elision` and their plurals take none. Any other vowel elides."""
    lower = word.lower()
    if lower.startswith(tuple(data["eliding_h"])):
        return True
    if lower[0] == "h":
        if word[0] == "H" and not word.isupper():
            return False
        aspirated = lower.startswith(tuple(_aspirated_start(h) for h in data["aspirated_h"]))
        return not aspirated or lower.startswith(tuple(data["mute_h"]))
    if lower[0] == "y":
        return lower[1] not in _ELIDING or lower.startswith(tuple(data["eliding_y"]))
    if any(lower in (w, w + "s") for w in data["no_elision"]):
        return False
    return lower[0] in _ELIDING


def _counted(text: str, end: int, data: FrozenMap) -> tuple[str, bool] | None:
    """The text between a number that ends at `end` and the noun it counts, with a written noun of `scale_nouns` in
    it if the text gives one, and whether "de" elides before the noun. None when spaces and a word do not follow, or
    when the word has one letter, is in `no_de_words`, `no_de_adjectives` or `no_de_participles`, is a verb with an
    inverted subject or an imperative with an object pronoun, or does not end as a plural noun does and is not in
    `invariable_plurals`. A word with a hyphen counts as one word, which is plural when any part is: "sans-abri",
    "années-lumière"."""
    position = end
    while position < len(text) and text[position] in GROUP_SPACES:
        position += 1
    if position == end:
        return None
    for noun in data["scale_nouns"]:
        stop = position + len(noun)
        if text.startswith(noun, position) and stop < len(text) and text[stop] in GROUP_SPACES:
            position = stop
            while position < len(text) and text[position] in GROUP_SPACES:
                position += 1
            break
    stop = position
    while stop < len(text) and (
        text[stop].isalpha() or text[stop] == "-" and stop + 1 < len(text) and text[stop + 1].isalpha()
    ):
        stop += 1
    word = text[position:stop].lower()
    parts = word.split("-")
    elided = stop < len(text) and text[stop] in data["elision_marks"]
    verb = len(parts) > 1 and (
        any(part in data["inverted_pronouns"] for part in parts[1:])
        or parts[-1] in data["imperative_pronouns"]
        or elided and parts[-1] in data["elided_pronouns"]
    )
    if (
        len(word) < 2
        or word in data["no_de_words"]
        or word in data["no_de_adjectives"]
        or word in data["no_de_participles"]
        or verb and word not in data["invariable_plurals"]
        or not (any(part.endswith(("s", "x", "z")) for part in parts) or word in data["invariable_plurals"])
    ):
        return None
    return text[end:position], _elides(text[position:stop], data)


def _with_de(words: str, span: Span, request: Request) -> str:
    """The words of a number with "de" or "d'" before the noun that `_counted` found after it."""
    found = request.memo.get(_COUNTED, {}).get(span.start)
    if found is None:
        return words
    between, elided = found
    return words + between.rstrip(GROUP_SPACES) + (" d'" if elided else " de ")


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A cardinal with the gender of the agreement order. Digits with a leading zero, which only a lead admits,
    read one by one. A number before a written noun of `scale_nouns` agrees with it, "un milliard de personnes", and all
    of these are masculine. A number that labels a page or a year stands for an ordinal, so it is masculine and "cent"
    and "vingt" take no "s": "page quatre-vingt"."""
    fields, request = span.fields, context.request
    digits = fields["digits"]
    if len(digits) > 1 and digits[0] == "0":
        words = spell_digits(digits, request)
    elif span.start in request.memo.get(_LABELLED, ()):
        words = _invariable(_cardinal(digits, request))
    else:
        counted = request.memo.get(_COUNTED, {}).get(span.start)
        gender = MASCULINE if counted and counted[0].strip(GROUP_SPACES) else _gender(context)
        words = _with_de(_cardinal(digits, request, gender), span, request)
    words = signed(words, fields["sign"], request)
    if fields["lead"]:
        lead = request.data["leads"][fields["lead"]]
        words = f"{lead} {words}" if lead else f" {words}"
    return words


_MASCULINE_ARTICLES = frozenset({"le", "au", "du", "ce", "un"})
"""The words that stand in place of "un" before a fraction of one: "le dixième de la somme", "une carte au dixième" and
"un centième de seconde", which people write `un 1/100e de seconde`."""


def speak_fraction(span: Span, context: SpanContext) -> str:
    """A fraction; a half before a feminine noun says "une demi", as in "une demi heure". A mixed number reads
    through `speak_mixed_half`. After an article a fraction of one has no "un": "le/un cinquième" (TLFi,
    "cinquième")."""
    if span.fields["whole"]:
        return speak_mixed_half(span, context)
    symbol = context.request.memo.get(_FRACTION_UNITS, {}).get(span.start)
    fields, features = span.fields, Features(gender=_gender(context))
    words = _fraction_of_unit(fields, symbol, context.request) if symbol is not None \
        else SPELLER.fraction(fields["numerator"], fields["denominator"], features, context.request)
    if fields["numerator"].lstrip("0") == "1" and not fields["sign"] and context.before \
            and (context.before[-1].casefold() in _MASCULINE_ARTICLES
                 or words.startswith("une ")
                 and context.before[-1].casefold().replace("\u2019", "'") in ("une", "d'une", "qu'une")):
        return words.partition(" ")[2]
    return signed(words, fields["sign"], context.request)


def _fraction_of_unit(fields: FrozenMap, symbol: str, request: Request) -> str:
    """ "1/2 l" is "un demi litre", "1/2 h" "une demi heure", "1/4 h" "un quart d'heure" and "3/4 kg" "trois quarts de
    kilo": a half stands before its noun, and any other fraction takes "de"."""
    unit = _unit_record(symbol, request)
    features = Features(gender=GrammaticalGender(unit["gender"]))
    words = SPELLER.fraction(fields["numerator"], fields["denominator"], features, request)
    link = "" if fields["denominator"] == "2" else "d'" if unit["many"].startswith("d'") else "de "
    return f"{words} {link}{unit['one']}"


_NOT_COUNTED = frozenset({"des", "les", "ces", "ses", "nos", "vos", "mes", "tes", "leurs", "dans", "sans", "sous", "chez", "dès",
                          "après", "puis", "mais", "vers"})
"""Words in "s" after a score that are no plural noun, as in `Victoire 1-0 des filles`."""


def speak_range(span: Span, context: SpanContext) -> str:
    """A range, and a ratio that `Ratio` finds, "seize neuvièmes" or "deux pour un". After a label of `ordinal_nouns` both ends read as `speak_cardinal` reads a labelled number. A
    score is masculine, "un à zéro", unless a plural noun after it shows that it counts something. A
    range whose high end is a round million takes "de" before its noun, as a cardinal does."""
    request = context.request
    link = request.memo.get(_RATIOS, {}).get(span.start)
    if link == "":
        return SPELLER.fraction(span.fields["low"], span.fields["high"], Features(), request)
    if link is not None:
        return f"{_cardinal(span.fields['low'], request)} {link} {_cardinal(span.fields['high'], request)}"
    if span.start in request.memo.get(_LABELLED, ()):
        low, high = (_invariable(_cardinal(span.fields[end], request)) for end in ("low", "high"))
        return f"{low} {request.data['range_word']} {high}"
    counted = context.after and context.after[0].endswith(("s", "x")) and context.after[0] not in _NOT_COUNTED
    gender = MASCULINE if span.start in request.memo.get(_SCORES, ()) and not counted else _gender(context)
    low, high = (_cardinal(span.fields[end], request, gender) for end in ("low", "high"))
    return _with_de(f"{low} {request.data['range_word']} {high}", span, request)


def ordinal_fits(text: str, number: Number, mark: str, request: Request) -> bool:
    """`er`, `re` and `ère` mark 1 only, `nd` and `nde` mark 2 only, and `e` and `ème` mark any other number."""
    kind = next(key for key, spellings in ORDINAL_MARKS.items() if mark in spellings)
    value = number.integer.lstrip("0")
    if kind.startswith(("masculine", "feminine")):
        return value == "1"
    if kind.startswith("second"):
        return value == "2"
    return value not in ("", "1")


def _ordinal_words(digits: str, marker: str, request: Request) -> str:
    """ "1er" is "premier", "1re" and "1ère" "première", "2e" "deuxième", "2es" "deuxièmes", "2nd" "second"."""
    marks = request.data["ordinal_marks"]
    kind = next(key for key, spellings in marks.items() if marker in spellings)
    plural = kind.endswith("plural")
    if kind.startswith("second"):
        return "second" + ("e" if "feminine" in kind else "") + ("s" if plural else "")
    words = SPELLER.ordinal(digits, Features(gender=FEMININE if kind.startswith("feminine") else MASCULINE), request)
    return words + ("s" if plural else "")


def speak_ordinal(span: Span, context: SpanContext) -> str:
    return _ordinal_words(span.fields["digits"], span.fields["marker"], context.request)


def speak_date(span: Span, context: SpanContext) -> str:
    """ "10 novembre 2026" and "10/11/2026" read "dix novembre deux mille vingt-six", and the first of a month
    reads "premier". The day of `_DAY_ALONE` takes its month from the date after it, as `3` in `3-5 janvier`."""
    request, fields = context.request, span.fields
    month = request.data["months"][fields["month"] - 1]
    words = []
    if fields["day"] is not None:
        words.append("premier" if fields["day"] == 1 else _cardinal(str(fields["day"]), request))
    if span.start in request.memo.get(_DAY_ALONE, ()):
        return words[0]
    words.append(month)
    if fields["year"] is not None:
        words.append(SPELLER.year(str(fields["year"]), Features(), request))
    return " ".join(words)


def _hour_words(hour: int, request: Request) -> str:
    return f"{_cardinal(str(hour), request, FEMININE)} {'heure' if hour < 2 else 'heures'}"


def _day_part(hour: int, request: Request) -> str:
    parts = request.data["day_part_words"]
    return parts["morning"] if hour < 12 else parts["afternoon"] if hour < 18 else parts["evening"]


_WRITTEN_MIN = "fr_written_min"
"""The key of `Request.memo` that holds the starts of the time spans that a written `min` or `mn` follows."""


def speak_time(span: Span, context: SpanContext) -> str:
    """ "14 h 30" is "quatorze heures trente", and "7 h 05" "sept heures cinq". Hour 12 reads "midi" and hour 0 or 24
    reads "minuit" when a time word or "est" comes before it, as in `à 12 h`, on the 12-hour clock, after a written
    `am` or `pm` (which Tunisia and Algeria write, CLDR `fr_TN`) and in the phrase style, so `12 h` stays "douze
    heures" after "pendant". A written `min`, as in `12 h 10 min`, keeps "douze heures", because a duration says no
    "midi". The phrase style, which `register="colloquial"` also selects, says "et quart", "et
    demie" and "moins le quart". The 12-hour clock adds "du matin", "de l'après-midi" or "du soir" (Académie
    française, "L'heure")."""
    request, params, fields = context.request, context.request.params, span.fields
    hour, minute, second = fields["hour"], fields["minute"], fields["second"]
    if fields["period"] is not None:
        hour = hour % 12 + (12 if fields["period"] == "pm" else 0)
    twelve = params.clock == "12h" or fields["period"] is not None
    phrase = params.minute_style == "phrase" or params.register == "colloquial"
    quarter = phrase and second is None and minute in (15, 30, 45)
    # "est" names the hour, as in "il est midi", but it also comes before a ratio, so it is no time word for the
    # colon form (design.md#design-4-2).
    cue = bool(context.before) and context.before[-1].lower() in (*request.data["time_words"], "est")
    # A written `min` makes a duration, which says no "midi" or "minuit", as in `Après 12 h 10 min de vol`.
    named_ok = (cue or twelve or quarter) and span.start not in request.memo.get(_WRITTEN_MIN, ())

    def noon_or_midnight(h: int) -> str | None:
        if named_ok and h == 12:
            return "midi"
        return "minuit" if named_ok and h in (0, 24) else None

    def face(h: int) -> str:
        return noon_or_midnight(h) or _hour_words(twelve_hour(h % 24) if twelve else h, request)

    if quarter:
        later = hour + 1 if minute == 45 else hour
        named = noon_or_midnight(later) is not None
        words = face(later) + " " + (" ".join(request.data["minute_phrases"][str(minute)].split()))
        if minute == 30 and named:
            words = face(later) + " et demi"
    else:
        words = face(hour)
        named = noon_or_midnight(hour) is not None
        if second is not None:
            unit = "minute" if minute < 2 else "minutes"
            words += f" {_cardinal(str(minute), request, FEMININE)} {unit}"
        elif minute:
            words += " " + _cardinal(str(minute), request, FEMININE)
    if second is not None:
        words += f" et {_cardinal(str(second), request, FEMININE)} {'seconde' if second < 2 else 'secondes'}"
    if twelve and not named:
        words += " " + _day_part(hour, request)
    return words


def _money_range(fields: FrozenMap, request: Request) -> str:
    """ "10-20 €" is "dix à vingt euros": the currency after the second amount belongs to both. With a fraction in either
    amount, as in "1,50-2 €", each amount reads whole: "un euro cinquante à deux euros"."""
    low, high = fields["amount"]
    word = request.data["range_word"]
    whole = [_money(FrozenMap({**fields, "amount": amount}), request) for amount in (low, high)]
    if low["fraction"] or high["fraction"]:
        return f"{whole[0]} {word} {whole[1]}"
    gender = MASCULINE if fields["scale"] else GrammaticalGender(_currency_record(fields, request)["gender"])
    return f"{_amount(low, request, gender)} {word} {whole[1]}"


def _scaled_money(fields: FrozenMap, amount: FrozenMap, currency: FrozenMap, request: Request) -> str:
    """ "2 M€" is "deux millions d'euros", "1,5 Md$" "un virgule cinq milliard de dollars", "5 k€" "cinq mille euros"
    and "1,5 k€" "mille cinq cents euros". "Mille" takes no "de" and no "un", and a million and a milliard take
    the currency of "many": "un million d'euros"."""
    noun = request.data["scales"][fields["scale"]]
    fraction = amount["fraction"].rstrip("0")
    gender = GrammaticalGender(currency["gender"])
    if noun == "mille":
        total = Decimal(f"{amount['integer'] or '0'}.{fraction or '0'}") * 1000
        if total == total.to_integral_value():
            digits = str(int(total))
            return f"{_cardinal(digits, request, gender)} {_name(currency, request, digits)}"
        return f"{_amount(FrozenMap({**amount, 'fraction': fraction}), request)} mille {currency['other']}"
    amount = FrozenMap({**amount, "fraction": fraction})
    plural = "" if plural_category(request, written_amount(amount)) == "one" else "s"
    return f"{_amount(amount, request)} {noun}{plural} {currency['many']}"


def _currency_record(fields: FrozenMap, request: Request) -> FrozenMap:
    """The currency of the fields, by its `colloquial` entry, if it has one, in the colloquial register."""
    currency = request.data["currencies"][fields["currency"]]
    if request.params.register == "colloquial" and "colloquial" in currency:
        return currency["colloquial"]
    return currency


def speak_money(span: Span, context: SpanContext) -> str:
    """One amount as `_money` reads it, or two as `_money_range` does."""
    if isinstance(span.fields["amount"], tuple):
        return _money_range(span.fields, context.request)
    return _money(span.fields, context.request)


def _money(fields: FrozenMap, request: Request) -> str:
    """ "3,50 €" is "trois euros cinquante", "0,50 €" "cinquante centimes", "0,01 €" "un centime", "12,5 €"
    "douze euros cinquante" and "1 000 000 €" "un million d'euros". A currency with a `colloquial` entry says
    "piastres" in the colloquial register."""
    amount = FrozenMap({**fields["amount"], "sign": ""})
    currency = _currency_record(fields, request)
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if len(fraction) == 1:
        fraction += "0"

    def gender(record: FrozenMap) -> GrammaticalGender:
        return GrammaticalGender(record["gender"])

    if fields["scale"]:
        words = _scaled_money(fields, amount, currency, request)
    elif len(fraction) == 2:
        minor_digits = str(int(fraction))
        major = f"{_cardinal(integer, request, gender(currency))} {_name(currency, request, integer)}"
        minor_record = currency["minor"]
        minor = _cardinal(minor_digits, request, gender(minor_record))
        if int(fraction) == 0:
            words = major
        elif int(integer) == 0:
            words = f"{minor} {_name(minor_record, request, minor_digits)}"
        else:
            words = f"{major} {minor}"
    else:
        words = f"{_amount(amount, request, gender(currency))} {_name(currency, request, written_amount(amount))}"
    return signed(words, fields["amount"]["sign"], request)


def _unit_record(symbol: str, request: Request) -> FrozenMap:
    """The names of a unit: those of `everyday_units`, if it holds the unit, unless `unit_names` is `full`."""
    data = request.data
    everyday = data["everyday_units"] if request.params.unit_names == "everyday" else {}
    return everyday[symbol] if symbol in everyday else data["units"][symbol]


def _metres(amount: FrozenMap, request: Request) -> str:
    """ "1,80 m" and "1m80" are "un mètre quatre-vingts", "2,05 m" is "deux mètres cinq" and "0,50 m" "cinquante
    centimètres", as a price in euros and cents reads."""
    units, integer, cents = request.data["units"], amount["integer"].lstrip("0"), str(int(amount["fraction"]))
    metres = f"{_cardinal(integer, request)} {_name(units['m'], request, integer)}" if integer else ""
    if cents == "0":
        words = metres or f"{_cardinal('0', request)} {units['m']['one']}"
    elif metres:
        words = f"{metres} {_cardinal(cents, request)}"
    else:
        words = f"{_cardinal(cents, request)} {_name(units['cm'], request, cents)}"
    return signed(words, amount["sign"], request)


def speak_measure(span: Span, context: SpanContext) -> str:
    """ "70 kg" is "soixante-dix kilos", "80 km/h" "quatre-vingts kilomètres à l'heure" and "21 °C" "vingt-et-un degrés", by
    `_unit_record`. Metres with two decimals read as `_metres` gives them, unless `unit_names` is `full`; the form
    `1m80`, which `Metres` marks, always does."""
    request = context.request
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    if span.fields["unit"] == "m" and len(amounts) == 1 and len(amounts[0]["fraction"]) == 2 and (
            request.params.unit_names == "everyday" or span.start in request.memo.get(_METRES, ())):
        return _metres(amounts[0], request)
    unit = _unit_record(span.fields["unit"], request)
    link = request.data["range_word" if span.fields["relation"] == "range" else "dimension_word"]
    joined = f" {link} ".join(_amount(a, request, GrammaticalGender(unit["gender"])) for a in amounts)
    return f"{joined} {_name(unit, request, written_amount(amounts[-1]))}"


def speak_percent(span: Span, context: SpanContext) -> str:
    """ "50 %" is "cinquante pour cent", and "5 ‰" or "5 %o" is "cinq pour mille" (`sign_position` is `permille`)."""
    request = context.request
    word = request.data["percent"]["permille_word" if span.fields["sign_position"] == "permille" else "word"]
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    return f" {request.data['range_word']} ".join(_amount(amount, request) for amount in amounts) + f" {word}"


def _pair(pair: str, request: Request) -> str:
    """ "12" is "douze", "06" is "zéro six" and "00" is "zéro zéro"."""
    return f"zéro {spell_digits(pair[1], request)}" if pair[0] == "0" else _cardinal(pair, request)


def _phone_group(group: str, request: Request) -> str:
    """A group of two digits, or four, or any even number, reads in pairs; a group of one or three digits reads digit by
    digit; a longer group of an odd length reads its first digit and then pairs. The `phone_reading` of a variety
    set to `digits` reads every digit."""
    if request.data["phone_reading"] == "digits" or len(group) in (1, 3):
        return spell_digits(group, request)
    head = group[:1] if len(group) % 2 else ""
    pairs = [_pair(group[i:i + 2], request) for i in range(len(head), len(group), 2)]
    return " ".join([*([spell_digits(head, request)] if head else []), *pairs])


def speak_telephone(span: Span, context: SpanContext) -> str:
    """
    "06 12 34 56 78" is "zéro six douze trente-quatre cinquante-six soixante-dix-huit", and "+33 6 12 34 56 78" is "plus
    trente-trois six douze trente-quatre cinquante-six soixante-dix-huit". A short code of three digits reads as one
    number, "112" as "cent douze", as it does after an article ("le 112"), unless the variety reads every digit."""
    request, fields = context.request, span.fields
    groups = fields["groups"]
    if (not fields["country_code"] and len(groups) == 1 and len(groups[0]) == 3
            and groups[0] in request.data["short_codes"] and request.data["phone_reading"] != "digits"):
        return _cardinal(groups[0], request)
    words = [_phone_group(group, request) for group in groups]
    if fields["country_code"]:
        words.insert(0, f"{request.data['sign_words']['+']} {_phone_group(fields['country_code'], request)}")
    return " ".join(words)


def speak_year(span: Span, context: SpanContext) -> str:
    """The short end of a year range, `45` in `1939-45`, reads without the part that the first year says: "mille neuf
    cent
    trente-neuf à quarante-cinq", "deux mille dix à douze"."""
    request = context.request
    digits = span.fields["digits"]
    words = SPELLER.year(digits, Features(), request)
    if span.end - span.start == 2:
        head = SPELLER.year(digits[:2] + "00", Features(), request) + " "
        if words.startswith(head):
            return words[len(head):]
    return words


def _round_million(digits: str) -> bool:
    """Whether the words of `digits` end in a noun of `scale_nouns`: a million or more, with six zeros at the end."""
    return len(digits) > 6 and not digits[-6:].strip("0")


def _count(span: Span, text: str, request: Request, round_million: bool) -> Span:
    """The span, through the text before the noun that `_counted` finds after it, when the number is a round
    million, whose words end in a noun of `scale_nouns`, or when the text writes such a noun after it. The span
    then holds the spaces before the noun, so that "de" elides onto it. The text between goes into `Request.memo`
    under `_COUNTED`."""
    if span.fields["suffix"]:
        return span
    found = _counted(text, span.end, request.data)
    if found is None or not (round_million or found[0].strip(GROUP_SPACES)):
        return span
    request.memo.setdefault(_COUNTED, {})[span.start] = found
    return replace(span, end=span.end + len(found[0]))


@dataclass(frozen=True)
class FrenchCardinal(Cardinal):
    """The shared cardinal recognizer. The start of a span that a label of `ordinal_nouns` governs, with no lead or
    prefix between them, goes into `Request.memo` under `_LABELLED`, and so does a number that `_named` finds, a year
    before an era abbreviation (`_era`), and a number that a link of `label_links` joins to such a number, as in "les
    années 70 et 80" and "les numéros 80 à 90", unless it counts the word after it (`_counts`), as in "page 80 et
    21 pages". A round million or milliard that a noun
    follows reaches to the noun, as `_count` gives it, unless a noun of `number_abbreviations` labels it, as in
    "n° 1 000 000", which names a number and counts nothing."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        labelled_end = None
        for span in sorted(super().find(text, tokens, request), key=lambda found: found.start):
            if span.fields["lead"] or span.fields["prefix"]:
                yield span
                continue
            if (_labelled(text, span.start, data, data["ordinal_nouns"]) or _named(text, span, data)
                    or _era(text, span.end, data)
                    or labelled_end is not None and text[labelled_end:span.start] in data["label_links"]
                    and not _counts(text, span.end, data)):
                request.memo.setdefault(_LABELLED, set()).add(span.start)
                labelled_end = span.end
                yield span
                continue
            if _labelled(text, span.start, request.data, tuple(request.data["number_abbreviations"].values())):
                yield span
                continue
            digits = span.fields["digits"]
            one = not span.fields["sign"] and (digits == "1" and _before_noun(text, span.end, data)
                                               or digits[0] == "1" and len(digits) > 6 and len(digits) % 3 == 1)
            yield _reach_de(_count(span, text, request, _round_million(digits)), text, one, request)


@dataclass(frozen=True)
class FrenchDecimal(DecimalRecognizer):
    """The shared decimal recognizer. A decimal before a written noun of `scale_nouns` and a noun reaches to the
    noun, as `_count` gives it: "1,5 million habitants"."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            yield _count(span, text, request, False)


def speak_french_decimal(span: Span, context: SpanContext) -> str:
    return _with_de(speak_decimal(span, context), span, context.request)


@dataclass(frozen=True)
class FrenchRange(Range):
    """The shared range recognizer. A labelled range goes into `Request.memo` as in `FrenchCardinal`, and so does a
    range of years before an era abbreviation (`_era`), as in "80-200 av. J.-C.". A range whose high end is a round
    million reaches to the noun after it, as `_count` gives it."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            if span.fields["prefix"]:
                yield span
            elif (_labelled(text, span.start, request.data, request.data["ordinal_nouns"])
                    or _era(text, span.end, request.data)):
                request.memo.setdefault(_LABELLED, set()).add(span.start)
                yield span
            else:
                yield _count(span, text, request, _round_million(span.fields["high"]))


@dataclass(frozen=True)
class FrenchMoney(Money):
    """The shared money recognizer, with a scale word between the number and a symbol after it, as in `2 M€`, `5 k€`
    and `3 Mio CHF`, and with a sign before a number whose symbol follows it: `-5 €` is "moins cinq euros"."""

    scale_before_symbol: bool = True

    def _amounts(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        yield from super()._amounts(text, tokens, request)
        symbols = currency_symbols(request)
        scales = sorted(request.data["scales"], key=len, reverse=True)
        gaps = number_gaps(request.data)
        for number in numbers_in(text, request):
            if number.sign:
                found = self._after(text, number, symbols, scales, gaps, request)
                if found is not None:
                    yield found

    def _after(self, text: str, number: Number, symbols: Sequence[tuple[str, str]], scales: Sequence[str],
               gaps: Sequence[str], request: Request) -> Span | None:
        for scale, after in dict.fromkeys((_scale(text, number.end, scales, gaps), ("", number.end))):
            for gap in gaps:
                for symbol, code in symbols:
                    end = after + len(gap) + len(symbol)
                    if text.startswith(gap + symbol, after) \
                            and (bounds := _affixes(text, number.start, end, request.data, ())) is not None:
                        start, stop, prefix, suffix = bounds
                        return Span(start, stop, Form.MONEY,
                                    FrozenMap({"amount": number.amount(), "currency": code, "written_symbol": symbol,
                                               "scale": scale, "prefix": prefix, "suffix": suffix}),
                                    recognizer=self.name)
        return None


@dataclass(frozen=True)
class FrenchPercent(Percent):
    """The shared percent recognizer. A per mille sign, `‰` or its ASCII form `%o`, gives the span the
    `sign_position` of `permille`, which `speak_percent` reads as "pour mille"."""

    def _percents(self, text: str, request: Request) -> Iterator[Span]:
        for span in super()._percents(text, request):
            yield _permille(span, text)


@dataclass(frozen=True)
class FrenchPercentRange(PercentRange):
    """The shared recognizer of `10-20 %`, with the per mille sign of `FrenchPercent`, as in `5-10 ‰`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            yield _permille(span, text)


def _permille(span: Span, text: str) -> Span:
    """The percent span with the `sign_position` of `permille` when the text writes a per mille sign in it."""
    written = text[span.start:span.end]
    if "‰" in written or "%o" in written:
        return replace(span, fields=FrozenMap({**span.fields, "sign_position": "permille"}))
    return span


@dataclass(frozen=True)
class Roman:
    """A Roman numeral, `I`, `V` and `X` only, that is a sign of an ordinal or of a number in a name.

    An ordinal marker follows it with no space: `XXe` and `XIXème` (siècle), `Ier`, `Ire`, `IIe`. The marker is the
    evidence, so `Ve` reads "cinquième" and `Ier` "premier". A bare numeral reads as a number after a name of
    `roman_names`, the first names of sovereigns and popes, as in `Louis XIV` ("Louis quatorze") and `Charles V`, and
    after a heading word of `roman_headings`, as in `Acte II` ("Acte deux"). Any other numeral stays as written,
    such as `Malcolm X`, `Voir XIV` and `Le XI`, and so does a letter code such as `CD` or `MIX`."""

    name: str = "roman"
    form: Form = Form.ROMAN

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        marks = sorted(((m, kind) for kind, spellings in data["ordinal_marks"].items()
                        if not kind.startswith("second") for m in spellings), key=lambda p: len(p[0]), reverse=True)
        headings = frozenset(w.lower() for w in data["roman_headings"])
        names = frozenset(data["roman_names"])
        for run in _ROMAN_RUN.finditer(text):
            start, end = run.span()
            if start and is_word_char(text[start - 1]):
                continue
            value = roman.value(run.group())
            if value is None or value > 39:
                continue
            marker = next((m for m, kind in marks
                           if text.startswith(m, end)
                           and (end + len(m) == len(text) or not is_word_char(text[end + len(m)]))
                           and (value == 1) == kind.startswith(("masculine", "feminine"))), None)
            if marker is not None:
                yield Span(start, end + len(marker), Form.ROMAN,
                           FrozenMap({"value": value, "role": f"ordinal {marker}"}),
                           recognizer=self.name)
            elif (end == len(text) or not is_word_char(text[end])) \
                    and self._named(text, start, run.group(), value, headings, names):
                yield Span(start, end, Form.ROMAN, FrozenMap({"value": value, "role": "cardinal"}),
                           recognizer=self.name)

    @staticmethod
    def _named(text: str, start: int, numeral: str, value: int, headings: frozenset[str],
               names: frozenset[str]) -> bool:
        """Whether a heading word, or a capitalised name, stands before the numeral with one space between."""
        gap = start
        while gap > 0 and text[gap - 1] in GROUP_SPACES:
            gap -= 1
        if gap == start or gap == 0:
            return False
        first = gap
        while first > 0 and (text[first - 1].isalpha() or text[first - 1] in "-'\u2019"):
            first -= 1
        word = text[first:gap]
        if not word:
            return False
        if word.lower() in headings:
            return True
        return word in names and (len(numeral) >= 2 or numeral in ("V", "X"))


def speak_french_abbreviation(span: Span, context: SpanContext) -> str:
    """An abbreviation of the tables, the reading that `WindPoint` finds, or a rate: `€/mois` is "euros par mois". The
    slash marks a division, which reads "par" (Office québécois de la langue française, Banque de dépannage linguistique, "Signe décimal et division dans
    les unités de mesure": "Les divisions sont indiquées symboliquement par la barre oblique et littéralement par la
    préposition par (ou à)")."""
    key, data = span.fields["key"], context.request.data
    if key.startswith(_POINT_OF_WIND):
        point = key[len(_POINT_OF_WIND):]
        article = next((article for article in ("de l'", "d'") if point.startswith(article)), "")
        return article + data["compass_points"][point.removeprefix(article).replace("-", "")]
    if key.startswith("/"):
        word = key[1:]
        named = data["rate_words"].get(word) or _unit_record(word, context.request)["one"]
        return f" par {named}"
    if (day := data["weekdays"].get(key.lower())) is not None:
        return day.capitalize() if key[0].isupper() else day
    return speak_abbreviation(span, context)


def speak_roman(span: Span, context: SpanContext) -> str:
    """`XXe` is "vingtième", `Ier` "premier", `Louis XIV` "quatorze" and `Acte II` "deux".

    The `role` of a span is "cardinal", or "ordinal" and the marker that the text writes."""
    request, fields = context.request, span.fields
    if fields["role"].startswith("ordinal "):
        return _ordinal_words(str(fields["value"]), fields["role"].removeprefix("ordinal "), request)
    return _cardinal(str(fields["value"]), request)


@dataclass(frozen=True)
class FrenchTime(TimeClock):
    """`14h30`, `14 h 30`, `14 h 30`, `21 h`, `7h` and `14:30`.

    The `clock_marks` table gives the colon form, which needs a time word before it, as in `à 14:30`, as in the
    shared recognizer. The letter `h` is evidence enough: `21 h` is "vingt-et-une heures" as a time and as a
    duration. A time that cannot be one, such as `25 h 99`, `12 h 60` or `24 h 30`, stays as written with a
    warning. An hour above 24 with no minutes, as in `100 h`, is a duration for the measure reader. The symbol `min` or
    `mn` after the minutes of an hour, as in `9 h 20 min`, says nothing, because French says "neuf heures vingt" for the
    time and for the duration alike (OQLF, "Écriture des heures": "8 heures 20", "1 heure 40"). Seconds after it, as in
    `4 h 2 min 16 s`, make three measures, `2 h 1 min` keeps "une minute", and `24 h 30 min` is a duration,
    which makes two. Hour 12 or 0 with `min` written reads "douze heures" or "zéro heure", not "midi" or
    "minuit". Minutes that a digit continues are no minutes,
    so `4h 305` reads the hour alone and then the number."""

    def _times(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        yield from super()._times(text, tokens, request)
        pattern = re.compile(request.data["patterns"]["clock_hour"])
        folded = fold_digits(text)
        for match in _HOUR_MINUTES.finditer(folded):
            start, end = match.span()
            hour, minute = int(match.group(1)), int(match.group(2))
            if (_clock_edge(text, start, end) and is_bounded(text, start, end) and one_digit_set(text[start:end])
                    and (hour < 24 or hour == 24 and minute == 0) and minute <= 59 and not _THEN_SECONDS.match(folded, end)):
                # A written `min` says no "midi" or "minuit"; `2 h 1 min` leaves "une minute" to the measure reader.
                request.memo.setdefault(_WRITTEN_MIN, set()).add(start)
                if minute != 1:
                    yield Span(start, end, Form.TIME,
                               FrozenMap({"hour": hour, "minute": minute, "second": None, "period": None}),
                               recognizer=self.name)
        for match in pattern.finditer(folded):
            start = match.start()
            ends = [match.end()]
            if match.group(2) is not None:
                ends.append(start + match.group().lower().index("h") + 1)
            end = next((end for end in ends if _clock_edge(text, start, end)
                        and not (end < len(text) and text[end].isalnum())), None)
            if end is None or (start and text[start - 1].isalnum()) or not one_digit_set(text[start:end]):
                continue
            hour = int(match.group(1))
            minute = None if end < match.end() or match.group(2) is None else int(match.group(2))
            rest = text[end:].lstrip(GROUP_SPACES)
            if next((w for w in ("min", "mn", "s") if rest.startswith(w) and is_bounded(rest, 0, len(w))), None):
                continue
            valid = hour <= 24 and (minute is None or (minute <= 59 and (hour < 24 or minute == 0)))
            if not valid and minute is None:
                continue
            yield Span(start, end, Form.TIME,
                       FrozenMap({"hour": hour, "minute": minute or 0, "second": None, "period": None}),
                       recognizer=self.name, keep=not valid)


_HOUR_MINUTES = re.compile("([0-9][0-9]?)" + _SPACE + "?[hH]" + _SPACE + "?([0-9][0-9]?)" + _SPACE + "?(?:min|mn)")
_THEN_SECONDS = re.compile(_SPACE + "?[0-9][0-9]?" + _SPACE + "?s")
_ZERO_HOUR = re.compile("0[0-9]:[0-5][0-9]")
_BOOK_BEFORE = re.compile("([A-Za-zÀ-ÿ]+),? $")
_TWO_CLOCKS = re.compile("([01]?[0-9]|2[0-3]):([0-5][0-9])( ?[-–] ?| à | et )([01]?[0-9]|2[0-3]):([0-5][0-9])")


@dataclass(frozen=True)
class BareClock:
    """`09:20`, `9:20-10:45` and `de 9:20 à 10:45`: a colon time that its own shape gives away, a zero before the hour, or
    two times, the earlier one first, that a range mark, "à" after "de", or "et" after "entre" joins. A ratio and a
    verse, `16:9` and `3:16`, write neither, and two times that both start with `1:` can be two scales, as in
    `de 1:20 à 1:50`, so they stay as written. Near a word of `duration_words`, as in `Il a fini en 05:12`, the two
    numbers are minutes and seconds, so they stay as written too, and so do the two numbers after a word of
    `ratio_words`, as in `Le ratio est de 09:20`, the verses of `Jean 3:16-4:10`, and `00:30` and
    a time in brackets, as in `Le clip (03:45)`, which can be minutes and seconds too."""

    name: str = "bare_clock"
    form: Form = Form.TIME

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        stops = frozenset(request.data["duration_words"])
        ratios = frozenset(request.data["ratio_words"])

        def free(start: int, end: int) -> bool:
            near = [word.lower() for word in clause_window(text, words, start, end, -1, limit=3, breaks=breaks)]
            return (is_bounded(text, start, end) and stops.isdisjoint(near[-2:]) and ratios.isdisjoint(near)
                    and not ((word := _BOOK_BEFORE.search(text, max(start - 18, 0), start))
                             and word.group(1) in request.data["verse_books"])
                    and not (start and text[start - 1] in ".,:/-–+−")
                    and not re.match("[-–:.,/][0-9]", text[end:end + 2]))

        for match in _TWO_CLOCKS.finditer(text):
            first, second = (tuple(map(int, match.group(*pair))) for pair in ((1, 2), (4, 5)))
            link = match.group(3).strip()
            before = _word_before(text, match.start())[0].lower()
            linked = before == {"à": "de", "et": "entre"}.get(link, before)
            if first < second and not first[0] == second[0] == 1 and linked and free(*match.span()):
                dash = link not in ("à", "et")
                stop = match.start(4) if dash else match.end(2)
                yield Span(match.start(), stop, Form.TIME, _clock(first),
                           trail=f" {request.data['range_word']} " if dash else "", recognizer=self.name)
                yield Span(match.start(4), match.end(), Form.TIME, _clock(second), recognizer=self.name)
        for match in _ZERO_HOUR.finditer(text):
            if free(*match.span()) and match.group()[1] != "0" and text[max(match.start() - 1, 0)] != "(":
                yield Span(*match.span(), Form.TIME, _clock(tuple(map(int, match.group().split(":")))),
                           recognizer=self.name)


def _clock(time: tuple[int, int]) -> FrozenMap:
    """The fields of an hour and minutes."""
    return FrozenMap({"hour": time[0], "minute": time[1], "second": None, "period": None})


_METRES = "fr_metres"
"""The key of `Request.memo` that holds the starts of the spans of `Metres`, which read as metres and centimetres under
every `unit_names`."""
_SECOND_SYMBOL = re.compile(_SPACE + "?s")
_METRES_AND_CENTIMETRES = re.compile("([0-9][0-9]?)" + _SPACE + "?m" + _SPACE + "?([0-9][0-9])")


@dataclass(frozen=True)
class Metres:
    """`1m80` and `1 m 80`: metres and centimetres, as `_metres` reads them. The seconds of `2 m 30 s` are none."""

    name: str = "metres"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        folded = fold_digits(text)
        for match in _METRES_AND_CENTIMETRES.finditer(folded):
            start, end = match.span()
            if (is_bounded(text, start, end) and one_digit_set(text[start:end])
                    and not (start and text[start - 1] in ".,:/-–") and not re.match("[-–:.,/ ][0-9]", text[end:end + 2])
                    and not re.match(" ?(?:c?m|sec|%|€|[$])", text[end:end + 4])
                    and not ((second := _SECOND_SYMBOL.match(text, end)) and is_bounded(text, start, second.end()))):
                request.memo.setdefault(_METRES, set()).add(start)
                yield Span(start, end, Form.MEASURE,
                           FrozenMap({"amount": FrozenMap({"integer": match.group(1), "fraction": match.group(2),
                                                           "sign": "", "prefix": "", "suffix": "", "script": "Latn"}),
                                      "relation": "", "unit": "m"}), recognizer=self.name)


@dataclass(frozen=True)
class FrenchMeasure(Measure):
    """The shared measures. `sec` after a year is the adjective, as in `un riesling 2019 sec`, and `pi` before
    "radians" is the number."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            unit = span.fields["unit"]
            if not (unit == "sec" and re.search("(?:19|20)[0-9][0-9] $", text[max(span.end - 8, 0):span.end - 3])
                    or unit == "pi" and text.startswith(" rad", span.end)):
                yield span


_FRACTION_UNITS = "fr_fraction_units"
"""The key of `Request.memo` that maps the start of a span of `FractionMeasure` to the symbol of its unit."""
_SMALL_FRACTION = re.compile("(1/2|1/3|2/3|1/4|3/4)" + _SPACE + "?")
_BEFORE_A_HALF = frozenset({"la", "les", "cette", "ces", "chaque", "toutes", "bon", "bonne", "petit", "petite", "gros", "grosse",
                            "grand", "grande", "dernier", "dernière", "premier", "première", "prochain", "prochaine",
                            "autre", "même", "dernières", "premières"})
"""The words before `1/2 h` that leave no place for "une"."""
_BEFORE_NO_FRACTION = frozenset({*"/.,:–±", *SIGNS})


@dataclass(frozen=True)
class FractionMeasure:
    """`1/2 l`, `1/4 h` and `3/4 kg`: a half, a third or a quarter of a unit, as recipes and durations write them. No
    digit or sign stands before the fraction, so `2 1/2 h` and `−1/2 l` stay as written. So do `la dernière 1/2 h`, where
    an adjective parts the article from the half, and `2/3 min` and `3/4 cm`, which people write for "two or three"."""

    name: str = "fraction_measure"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        symbols = sorted(request.data["units"], key=len, reverse=True)
        for match in _SMALL_FRACTION.finditer(text):
            start, end = match.span()
            before = text[max(start - 2, 0):start].rstrip(GROUP_SPACES)[-1:]
            symbol = next((symbol for symbol in symbols if text.startswith(symbol, end)
                           and is_bounded(text, end, end + len(symbol))), None)
            if symbol is None or before.isdigit() or (start and (is_word_char(text[start - 1])
                                                                 or text[start - 1] in _BEFORE_NO_FRACTION)) \
                    or text[end + len(symbol):end + len(symbol) + 1] in tuple("/'\u2019"):
                continue
            lead = _word_before(text, start)[0].lower()
            if match.group(1) == "1/2" and lead in _BEFORE_A_HALF or match.group(1) == "1/4" and lead in _BEFORE_A_HALF \
                    or match.group(1) == "2/3" and symbol not in ("l", "L", "kg") \
                    or match.group(1) == "3/4" and symbol in ("min", "mn", "s", "sec", "cm", "mm", "m", "km"):
                continue
            request.memo.setdefault(_FRACTION_UNITS, {})[start] = symbol
            numerator, denominator = match.group(1).split("/")
            yield _reach_de(Span(start, end + len(symbol), Form.FRACTION, FrozenMap({
                "numerator": numerator, "denominator": denominator, "whole": "", "sign": ""}), recognizer=self.name),
                text, numerator == "1", request)


_PART = re.compile("([1-9][0-9]?)/([1-9][0-9]{0,2}(?:[" + GROUP_SPACES + ".]?000){1,2}|[1-9][0-9]{1,3})"
                   "(ièmes?|i?èmes?|emes?|es?|ᵉˢ?)?")
_SECONDS_AFTER = re.compile(_SPACE + "s")
_MAP_SCALE = re.compile("1" + _SPACE + "?:" + _SPACE + "?([1-9][0-9]{0,2}(?:[" + GROUP_SPACES + ".]?000){1,2}|[1-9][0-9]{2,3})")


@dataclass(frozen=True)
class SmallPart:
    """`une carte au 1/25 000`, `1/100e de seconde` and `1/1000 s`: a part whose name the digits give, "au
    vingt-cinq-millième", "un centième de seconde", "un millième de seconde". The evidence is the mark of an ordinal
    after the number, the unit `s`, or, for a round thousand, an article of `_MASCULINE_ARTICLES` before it or a word
    of `map_words` near it. `l'échelle 1:25 000` and `1:500` read as the slash does. `le n° 1/5000`, a number out of a total,
    `les 1/16e de finale` and the two centuries of `du 17/18e siècle` stay as written (Wiktionnaire, "centième": "on ne t'a vu qu'un centième de seconde")."""

    name: str = "small_part"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        maps = frozenset(request.data["map_words"])
        for pattern in (_PART, _MAP_SCALE):
            for match in pattern.finditer(text):
                start, end = match.span()
                top, bottom = match.group(1, 2) if pattern is _PART else ("1", match.group(1))
                bottom = "".join(filter(str.isdigit, bottom))
                if not is_bounded(text, start, end) or start and text[start - 1] in _BEFORE_NO_FRACTION \
                        or int(top) >= int(bottom) or re.match("[-–:.,/][0-9]", text[end:end + 2]):
                    continue
                if text.startswith(" de finale", end) or pattern is _PART and match.group(3) and int(bottom) - int(top) == 1 and bottom != "10":
                    continue
                before = [word.lower() for word in clause_window(text, words, start, end, -1, limit=4, breaks=breaks)]
                mapped = any(re.split("['’]", word)[-1] in maps for word in before)
                seconds = _SECONDS_AFTER.match(text, end)
                if seconds is not None and (not is_bounded(text, start, seconds.end())
                                            or text[seconds.end():seconds.end() + 1] in tuple("/'’")):
                    seconds = None
                if pattern is _MAP_SCALE:
                    if not mapped:
                        continue
                elif seconds is not None:
                    request.memo.setdefault(_FRACTION_UNITS, {})[start] = "s"
                    end = seconds.end()
                elif match.group(3) is None and not (bottom.endswith("000") and (
                        mapped or _word_before(text, start)[0].lower() in _MASCULINE_ARTICLES)):
                    continue
                yield _reach_de(Span(start, end, Form.FRACTION, FrozenMap({
                    "numerator": top, "denominator": bottom, "whole": "", "sign": ""}), recognizer=self.name),
                    text, top == "1", request)


_RATIOS = "fr_ratios"
"""The key of `Request.memo` that holds the word between the two numbers of each ratio of `Ratio`, by its start, or ""
for the shape of a screen, which reads as a fraction."""
_SHAPE_LEADS = frozenset({"en", "est", "de", "au", "un"})
_RATIO = re.compile("([1-9][0-9]?)([:/])([1-9][0-9]{0,2})")


@dataclass(frozen=True)
class Ratio:
    """`un écran 16:9` and `un ratio de 2:1`. A shape of `screen_shapes` near a word of `shape_words` reads as a
    fraction, "seize neuvièmes" and "quatre tiers", because French writes it as one, `16/9` and `16/9e`, with a
    slash too when its first number is the greater. Two numbers near a word of `proportion_words` read "deux pour
    un". "rapport" is also a report, so it reads no numbers that can be a clock time. A clock time after a word of
    `time_words`, as in `La vidéo commence à 16:10`, and a date after a word of `date_leads`, as in `les photos du 16/9`, are no shape. Any other ratio, as in `Jean 3:16`, stays as written."""

    name: str = "ratio"
    form: Form = Form.RANGE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in _RATIO.finditer(text):
            start, end = match.span()
            low, mark, high = match.groups()
            lead = _word_before(text, start)[0]
            clock = int(low) < 24 and re.fullmatch("[1-5][0-9]", high) is not None
            if not is_bounded(text, start, end) or start and text[start - 1] in _BEFORE_NO_FRACTION \
                    or re.match("[-–:.,/][0-9]|[%°]", text[end:end + 2]) or lead in data["verse_books"] \
                    or mark == ":" and clock and lead.lower() not in _SHAPE_LEADS \
                    and lead.lower() not in data["shape_words"] and lead.lower() not in data["proportion_words"] \
                    or mark == "/" and lead.lower() in data["date_leads"] and is_valid(None, int(high), int(low)):
                continue
            near = [word.lower() for word in (*clause_window(text, words, start, end, -1, limit=4, breaks=breaks),
                                              *clause_window(text, words, start, end, 1, limit=2, breaks=breaks))]
            shape = f"{low}:{high}" in data["screen_shapes"] and (mark == ":" or int(low) > int(high))
            if shape and any(word in data["shape_words"] for word in near) \
                    and not (clock and mark == ":" and (lead.lower() == "de" and _TO_A_CLOCK.match(text, end))):
                link = ""
            elif mark == ":" and any(word in data["proportion_words"] or word in data["report_words"]
                                     and not clock for word in near):
                link = data["proportion_link"]
            else:
                continue
            span = _reach_de(Span(start, end, Form.RANGE, FrozenMap({"low": low, "high": high}), recognizer=self.name),
                             text, low == "1", request)
            request.memo.setdefault(_RATIOS, {})[span.start] = link
            yield span


_TO_A_CLOCK = re.compile(_SPACE + "à" + _SPACE)
_COLON_DURATION = re.compile("([0-9][0-9]?):([0-5][0-9]):([0-5][0-9])")


@dataclass(frozen=True)
class ColonDuration:
    """`Il a fini en 1:23:45` and `Le film dure 1:23:45`: hours, minutes and seconds near a word of `span_words`, "une
    heure vingt-trois minutes et quarante-cinq secondes" (TLFi, "heure": "trois heures vingt-quatre minutes et trente
    secondes"). A part that is zero says nothing, and hours and minutes alone read as `1 h 30`. After a word of
    `time_words`, as in `à 1:23:45`, it is a clock time, and with no evidence it stays as written."""

    name: str = "colon_duration"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in _COLON_DURATION.finditer(text):
            start, end = match.span()
            before = [word.lower() for word in clause_window(text, words, start, end, -1, limit=4, breaks=breaks)]
            if not is_bounded(text, start, end) or start and text[start - 1] in ".,:/-–+−" \
                    or re.match("[-–:.,/][0-9]", text[end:end + 2]) or not before \
                    or before[-1] in request.data["time_words"] or before[-1] != "en" \
                    and not any(word in request.data["span_words"] for word in before if word != "en"):
                continue
            hour, minute, second = map(int, match.groups())
            if hour and minute and not second:
                yield _reach_de(Span(start, end, Form.TIME, _clock((hour, minute)), recognizer=self.name), text,
                                hour == 1, request)
                continue
            parts = [(match.start(index), unit, value)
                     for index, unit, value in ((1, "h", hour), (2, "min", minute), (3, "s", second)) if value]
            for index, (at, unit, value) in enumerate(parts):
                final = index == len(parts) - 1
                span = Span(at if index else start, end if final else parts[index + 1][0], Form.MEASURE,
                            FrozenMap({"amount": FrozenMap({"integer": str(value), "fraction": "", "sign": "",
                                                            "prefix": "", "suffix": "", "script": "Latn"}),
                                       "relation": "", "unit": unit}),
                            trail="" if final else " et " if index == len(parts) - 2 else " ", recognizer=self.name)
                yield span if index else _reach_de(span, text, value == 1, request)


_POINT_OF_WIND = "vent "
"""What opens the key of an abbreviation that `WindPoint` finds: "vent NE", "vent d'E" for `de E` and
"vent de l'E" for `du E`."""
_POINT = re.compile("[NSEOW](?:-?[NSEOW]){0,2}")


@dataclass(frozen=True)
class WindPoint:
    """`Vent NE 20 km/h`, `rafales de S-O` and `direction NNO`: a point of `compass_points` in capitals near a word of
    `wind_words`, or right after a word of `heading_words`. One letter needs the word right beside it, or "de", "du" or
    "à" between them. "de" elides, as in "vent d'ouest". With no such word, as in `Le NO de la ville` and `2 NE`, and
    before a capitalised word, the letters stay as written, and so do the words "se" and "ne" of a text in capitals, as in
    `LE VENT SE LÈVE`."""

    name: str = "wind_point"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        winds, points = frozenset(data["wind_words"]), data["compass_points"]
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in _POINT.finditer(text):
            start, end = match.span()
            key = match.group().replace("-", "")
            elided = text[max(start - 2, 0):start].lower() in ("d'", "d’")
            if key not in points or not is_bounded(text, start, end) or start and text[start - 1] in "-'’&" and not elided \
                    or re.match("['’&-]|[.]?[A-Z]| [A-ZÀ-Ý][a-zà-ÿ]", text[end:end + 3]) \
                    or key in ("SE", "NE") and re.match(" [A-ZÀ-Ý]{2}| [YA] | [A-ZÀ-Ý]['’]", text[end:end + 3]) \
                    or key == "NE" and re.search(" (?:pas|plus|jamais|PAS|PLUS|JAMAIS)(?:[ .,!]|$)", text[end:end + 32]) \
                    or len(key) == 1 and (re.match(" (?:[0-9]|un|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|vingt)", text[end:end + 7])
                                          and re.search("(?:direction|cap) $", text[max(start - 10, 0):start].lower())
                                          or text.endswith("Rafale ", 0, start)):
                continue
            before = [word.lower() for word in clause_window(text, words, start, end, -1, limit=5, breaks=breaks)]
            after = [word.lower() for word in clause_window(text, words, start, end, 1, limit=1, breaks=breaks)]
            if len(key) == 1:
                while before and before[-1] in ("de", "du", "d", "d'", "d’", "à", "au", "secteur", *map(str.lower, points)):
                    before.pop()
                before = before[-1:]
            if winds.isdisjoint((*before, *after)) and not (before and before[-1] in data["heading_words"]):
                continue
            point = match.group()
            if points[key][0] in "eo" and re.search("(?:^|[^A-Za-zÀ-ÿ'’-])de $", text[max(start - 4, 0):start]):
                start, point = start - 3, "d'" + point
            elif points[key][0] in "eo" and re.search("(?:^|[^A-Za-zÀ-ÿ'’-])du $", text[max(start - 4, 0):start]):
                start, point = start - 3, "de l'" + point
            yield Span(start, end, Form.ABBREVIATION, FrozenMap({"key": _POINT_OF_WIND + point}), recognizer=self.name)


_SCORE = re.compile("(1?[0-9]?[0-9])[-–](1?[0-9]?[0-9])")
_SCORES = "fr_scores"
"""The key of `Request.memo` that holds the starts of the scores that `Score` finds."""


@dataclass(frozen=True)
class Score:
    """`Le score est de 3-1` and `gagné 6-4, 6-3`: two numbers up to 199 that a range mark joins, with a word of
    `score_words` in the four words before them, or a score and a comma. It reads as a range, "trois à un", which also
    is what French says: "s'impose sur le score de trois à un"."""

    name: str = "score"
    form: Form = Form.RANGE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        scored = None
        for match in _SCORE.finditer(text):
            start, end = match.span()
            before = clause_window(text, words, start, end, -1, limit=4, breaks=breaks)
            follows = scored is not None and text[scored:start] in (", ", " et ")
            named = any(part in data["score_words"] for word in before
                        for part in word.lower().replace("\u2019", "'").split("'"))
            if (not is_bounded(text, start, end) or start and text[start - 1] in ".,:/-–#$£€"
                    or before and before[-1].lower() in ("du", "le")
                    or _labelled(text, start, data, data["ordinal_nouns"])
                    or re.match(" ?[%°€$£]|[-–:.,/][0-9]", text[end:end + 2]) or not (follows or named)):
                continue
            scored = end
            request.memo.setdefault(_SCORES, set()).add(start)
            yield Span(start, end, Form.RANGE, FrozenMap({"low": match.group(1), "high": match.group(2)}),
                       recognizer=self.name)


_ELIDED = "fr_elided_de"
"""The key of `Request.memo` that maps the start of a span that `_reach_de` moved to the "de " that it took in."""


def _reach_de(span: Span, text: str, one: bool, request: Request) -> Span:
    """The span from the "de" before it, when its words can start with "un" or "une" (`one`). `eliding` then elides:
    "On fait généralement l'élision devant un lorsqu'il est employé comme déterminant numéral", as in "à partir d'une
    heure" and "près d'un mètre soixante-dix" (Office québécois de la langue française, Banque de dépannage linguistique,
    "Élision avec un")."""
    start = span.start - 3
    if not one or span.lead or start < 0 or text[start:span.start] not in ("de ", "De ") \
            or start and (is_word_char(text[start - 1]) or text[start - 1] in "-'\u2019"):
        return span
    request.memo.setdefault(_ELIDED, {})[start] = text[start:span.start]
    for key in (_METRES, _LABELLED):
        if span.start in request.memo.get(key, ()):
            request.memo[key].add(start)
    for key in (_COUNTED, _FRACTION_UNITS):
        if (kept := request.memo.get(key, {}).get(span.start)) is not None:
            request.memo[key][start] = kept
    return replace(span, start=start)


def eliding(speak: Callable[[Span, SpanContext], str]) -> Callable[[Span, SpanContext], str]:
    """`speak`, with the "de" that `_reach_de` took into the span before its words, elided before "un" and "une"."""
    def spoken(span: Span, context: SpanContext) -> str:
        words = speak(span, context)
        de = context.request.memo.get(_ELIDED, {}).get(span.start)
        if de is None:
            return words
        return (de[0] + "'" if words.split(" ", 1)[0] in ("un", "une") else de) + words
    return spoken


def _is_one(span: Span) -> bool:
    """Whether the words of a time or of a single unsigned amount can start with "un" or "une"."""
    if span.form is Form.TIME:
        return span.fields["hour"] in (1, 13)
    amount = span.fields["amount"]
    amount = amount[0] if isinstance(amount, tuple) else amount
    return amount["integer"].lstrip("0") == "1" and not amount["sign"] and not span.fields.get("prefix")


@dataclass(frozen=True)
class Eliding:
    """The spans of a recognizer of times, measures or money, from the "de" before them where `_reach_de` gives it."""

    inner: object

    @property
    def name(self) -> str:
        return self.inner.name

    @property
    def form(self) -> Form:
        return self.inner.form

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in self.inner.find(text, tokens, request):
            yield span if span.keep else _reach_de(span, text, _is_one(span), request)


_DAY_LEAD = re.compile("([A-Za-zàèé]+)[.]?" + _SPACE + "$")
_DAY_MONTH = re.compile("([0-3]?[0-9])/(0[1-9]|1[0-2])")
_AT_AN_HOUR = re.compile(_SPACE + "(?:(?:à|de|dès)" + _SPACE + "(?:[0-2]?[0-9]" + _SPACE + "?h|midi|minuit)|(?:au" + _SPACE
                         + ")?(?:matin|soir|midi|après-midi))")
_COUNTED = frozenset({"min", "mn", "h", "s", "sec", "j", "jours", "minutes", "heures", "cm", "mm", "m", "km", "g", "kg", "ml", "cl",
                      "avenue", "rue", "boulevard", "bd", "place", "quai", "impasse", "chemin", "allée", "route"})
"""What a pair of numbers counts or numbers, as in `10/12 min` and `au 10/12 avenue Foch`."""
_FROM_A_DAY = re.compile("[0-9]/[01][0-9]" + _SPACE + "au" + _SPACE + "$")
_TO_A_DAY = re.compile(_SPACE + "au" + _SPACE + "[0-3]?[0-9]/[01]?[0-9]")
_OF_A_WHOLE = re.compile(_SPACE + "d(?:(?:e|es|u)" + _SPACE + "|['\u2019])")
_AN_HOUR = "[0-2]?[0-9](?:" + _SPACE + "?(?:heures|heure|h)(?:" + _SPACE + "?[0-5][0-9])?|:[0-5][0-9])"
_HOUR_NUMERAL = ("(?:une|deux|trois|quatre|cinq|six|sept|huit|neuf|dix(?:-(?:sept|huit|neuf))?|onze|douze|treize|quatorze|quinze"
                 "|seize|vingt(?:[- ]et[- ]une|-(?:une|deux|trois))?)")
_AN_HOUR_IN_WORDS = _HOUR_NUMERAL + _SPACE + "heures?|midi|minuit"
_FROM_HOUR_TO_HOUR = re.compile(_SPACE + "(?:de" + _SPACE + "(?:" + _AN_HOUR + "|[0-2]?[0-9]|" + _AN_HOUR_IN_WORDS + "|" + _HOUR_NUMERAL
                                + ")|d['\u2019]une" + _SPACE + "heure)" + _SPACE + "\u00e0" + _SPACE + "(?:" + _AN_HOUR + "|"
                                + _AN_HOUR_IN_WORDS + ")")


def _is_part_of_a_whole(text: str, end: int) -> bool:
    """Whether the words after the fraction text[:end] name its whole: `de la somme`, `d'un litre` and `de 120`, but not
    the hours of `de 9h à 10h` or `de 9h à une heure`. One hour alone, as in `le 1/12 de 9h`, can be the whole."""
    hours = _FROM_HOUR_TO_HOUR.match(text, end)
    return _OF_A_WHOLE.match(text, end) is not None and (hours is None or text[hours.end():hours.end() + 1].isalpha())


@dataclass(frozen=True)
class DayMonth:
    """`le 29/12` and `du 24/12 au 02/01`: a day and a month in two digits each, right after a word of `date_leads` or a
    day of the week. A singular "le" and two digits on both sides write no fraction, which French counts with "les":
    `les 10/11`; and `le 2/3` and `16/9` write one digit after the slash, so they stay as they were. A day of one digit
    before the month 10, 11 or 12, as in `le 3/12`, needs "le" or a day of the week, because `au 1/10` is a scale or a
    dilution, and no "de" after it, because `le 1/10 de la somme` and `le 1/12 de 120` are fractions; a range of hours after
    "de" makes it a date, `le 3/12 de 9h à 10h`. A month with a zero, as in `du 3/04 au 5/06`, is enough, for no fraction
    writes one, and so is the second day of `du 6/12 au 22/04`. A mark out of ten, as in `le 9/10 en dictée` and `du
    10/10`, needs a day of the week before it or an hour after it to be a date, and a pair before a plural noun or a
    unit, as in `10/12 minutes`, is none. A pair of equal numbers, as in `le 12/12`, writes a mark as often as a
    date, so it stays as written unless a day of the week stands before it, an hour or a day part follows it, or a
    second pair follows `au`, as in `du 01/01 au 05/01`. A screen shape near a word of `shape_words`, as in `un écran
    au 16/10`, is no date. With `date_order="MDY"` the order is open, so nothing reads."""

    name: str = "day_month"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.date_order != "DMY":
            return
        data = request.data
        leads = (*data["date_leads"], *data["weekdays"].values(), *data["weekdays"])
        for match in _DAY_MONTH.finditer(text):
            start, end = match.span()
            day, month = int(match.group(1)), int(match.group(2))
            before = _DAY_LEAD.search(text, max(start - 12, 0), start)
            lead = before.group(1).lower() if before is not None else ""
            if f"{day}:{month}" in data["screen_shapes"] and day > month:
                # A screen shape near a word of `shape_words`, as in `un écran au 16/10`, is no date.
                words = context_words(tokens, request.memo)
                breaks = clause_breaks(text)
                near = [word.lower() for word in (*clause_window(text, words, start, end, -1, limit=4, breaks=breaks),
                                                  *clause_window(text, words, start, end, 1, limit=2, breaks=breaks))]
                if any(word in data["shape_words"] for word in near):
                    continue
            if len(match.group(1)) == 1 and match.group(2)[0] == "1" and (
                    lead in data["date_leads"] and lead != "le" and _TO_A_DAY.match(text, end) is None
                    and (lead != "au" or _FROM_A_DAY.search(text, max(start - 10, 0), start) is None)
                    or lead in _NOUN_DAYS or _is_part_of_a_whole(text, end)):
                continue
            word = _word_after(text, end).lower()
            named = lead in data["weekdays"] or lead in data["weekdays"].values()
            if (day == month and not named and _AT_AN_HOUR.match(text, end) is None
                    and _TO_A_DAY.match(text, end) is None
                    and _FROM_A_DAY.search(text, max(start - 10, 0), start) is None
                    or month == 10 and day <= 10 and match.group(1)[0] != "0" and not named and _AT_AN_HOUR.match(text, end) is None
                    or day <= month and word == "en"
                    or word in _COUNTED or word in STREET_TYPES.values()
                    or word.endswith("s") and word not in data["function_words"] and _noun_gender(word, data) is not None):
                continue
            if (is_bounded(text, start, end) and not text.startswith("/", end) and before is not None and before.group(1).lower() in leads
                    and not re.match("[-–.,:][0-9]", text[end:end + 2])
                    and is_valid(None, month, day)):
                yield Span(start, end, Form.DATE,
                           FrozenMap({"year": None, "month": month, "day": day, "month_written": "digits", "era": ""}),
                           recognizer=self.name)


_THEN_DATE = re.compile("[.]?,? (?:le )?[0-9][0-9]?(?:er)? " + _MONTH + "|[.]?,? (?:le )?[0-3]?[0-9]/(?:0[1-9]|1[0-2])")
_TO_THIS_DAY = re.compile("([A-Za-z]{3})[.] au $")
_TO_ANOTHER_DAY = re.compile(" au ([A-Za-z]{3})[.]")
_THEN_HOUR = re.compile("[.] (?:à |de )?[0-9][0-9]? ?h")
_WEEKDAY = re.compile("[LMJVSDlmjvsd][a-z][a-z]")
_NOUN_DAYS = frozenset({"mer", "jeu"})
"""The abbreviated days that are also a common noun, at the end of a sentence as often as not: `Les règles du jeu.`"""
_NEEDS_STOP = frozenset({*_NOUN_DAYS, "mar"})
"""The abbreviated days that need their full stop before a date: `au bord de la mer le 14 juillet`, `Viña del Mar`."""
_NOUN_LEADS = frozenset({"la", "une", "de", "en", "un", "ce", "cette", "mon", "ton", "son", "ma", "ta", "sa", "notre", "votre",
                         "leur", "par", "sur", "sous", "quel", "quelle", "nouveau", "premier", "haute", "pleine",
                         "bon", "super", "petit", "beau", "grand", "vieux", "et", "face", "vue", "bord", "l'univers"})
"""The words before "mer" and "jeu" that show the noun."""


@dataclass(frozen=True)
class Weekday:
    """`mar. 29 déc.`, `Lun. 4 janvier` and `lun.-ven.`: a day of the `weekdays` table with evidence that it is a day: a
    date after it, or, with its full stop, an hour after it, a word of `weekday_words` before it, as in `du lun. au
    ven.`, or a range mark between it and another such day. `Sam` with a capital and no full stop is a name. "Jeu" and "mer" are
    also nouns, so a word of `weekday_words` before them is no evidence, except in `du lun. au jeu.`, a date after
    them needs their full stop, and an hour after them needs "à" or no word before them, because `Un bon jeu. 2 h
    suffisent` holds two sentences."""

    name: str = "weekday"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._days(text, request), text, request)

    def _days(self, text: str, request: Request) -> Iterator[Span]:
        data = request.data
        marks = data["range_marks"]
        days = [match for match in _WEEKDAY.finditer(text)
                if match.group().lower() in data["weekdays"] and is_bounded(text, *match.span())]
        starts = {day.start() for day in days if text.startswith(".", day.end())}
        ends = {day.end() + 1 for day in days if text.startswith(".", day.end())}
        for day in days:
            start, end = day.span()
            stop = end + text.startswith(".", end)
            joined = start in starts and any(
                text.startswith(mark, stop) and stop + len(mark) in starts
                or text.endswith(mark, 0, start) and start - len(mark) in ends for mark in marks)
            lower, lead = day.group().lower(), _word_before(text, start)[0].lower()
            if not joined and (start and text[start - 1] in "-–'’" or lower in _NOUN_DAYS and lead in _NOUN_LEADS
                               or day.group() in ("Sam", "Mar") and lead):
                continue
            hour = _THEN_HOUR.match(text, end)
            date = _THEN_DATE.match(text, end)
            dated = (date is not None and (stop > end or day.group() != "Sam" and lower not in _NEEDS_STOP)
                     and not (date.end() < len(text) and is_word_char(text[date.end()]))
                     and not (lower in _NOUN_DAYS and re.match("[.] [0-9]/", text[end:end + 4])))
            paired = lower in _NOUN_DAYS and (
                (other := _TO_THIS_DAY.search(text, max(start - 8, 0), start)) and other.group(1).lower() in data["weekdays"]
                or (other := _TO_ANOTHER_DAY.match(text, stop)) and other.group(1).lower() in data["weekdays"])
            named = stop > end and lead in data["weekday_words"] and (lower not in _NOUN_DAYS or paired)
            if joined or dated or named or hour and (lower not in _NOUN_DAYS or " à " in hour.group() or not lead):
                following = next_visible(text, stop)
                ends_sentence = stop > end and (following in ("", ".") or following.isupper())
                yield Span(start, stop, Form.ABBREVIATION, FrozenMap({"key": day.group()}),
                           trail="." if ends_sentence else "", recognizer=self.name)


@dataclass(frozen=True)
class Abbreviation:
    """A title before a capitalised name, a saint before a capitalised name or after a hyphen, `n°` before a number,
    and the abbreviations of the table. A title that an initial follows, as in `M. J. Dupont`, stays as written.
    A slash between a currency symbol and a word of `rate_words`, as in `5 €/mois`, reads "par" and the word."""

    name: str = "abbreviation"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        yield from self._rates(text, request)
        final = frozenset(data["sentence_final"])
        particles = tuple(data["name_particles"])
        for table in ("titles", "number_abbreviations", "abbreviations"):
            for key in sorted((k for k, v in data[table].items() if v is not None), key=len, reverse=True):
                position = text.find(key)
                while position != -1:
                    end = position + len(key)
                    following = next_visible(text, end)
                    trail = ""
                    if position and is_word_char(text[position - 1]):
                        ok = False
                    elif table == "titles":
                        ok = (self._name_follows(text, end, particles) or self._title_follows(text, end, data)) \
                            and self._title_fits(text, position, key, data)
                    elif table == "number_abbreviations":
                        ok = following.isdigit()
                        trail = " " if text[end:end + 1].isdigit() else ""
                    else:
                        ok = is_bounded(text, position, end)
                        if key in final and (following in ("", ".") or following.isupper()):
                            trail = "."
                    if ok:
                        yield Span(position, end, Form.ABBREVIATION, FrozenMap({"key": key}), trail=trail,
                                   recognizer=self.name)
                    position = text.find(key, end)

    @staticmethod
    def _title_fits(text: str, position: int, key: str, data: FrozenMap) -> bool:
        """Whether a title that is also another word reads as the title. `Me` is also the pronoun "me" (Wiktionnaire,
        "me": "Pronom de la première personne du singulier en tant que complément d'objet direct", "Ça me paraît
        logique", "Ne me le dis pas"), so it stays as written after a subject pronoun or "ne", as in
        "Tu Me Manques", after a capitalised word inside a sentence, which writes a title in capitals, before a word
        of `function_words`, `no_de_words` or `no_noun_words`, as in "Me Voici", unless the word is a particle of
        `name_particles` before a capitalised name, as in "Me Le Gall" and "Me d'Ornano", and in a name of `title_exceptions`,
        which the Wiktionnaire gives: "Me Too", "Variante orthographique de MeToo". `bd` is also the feminine noun
        "bd", a bande dessinée (Wiktionnaire, "BD", f: "Bande dessinée", "Les aventures de Tintin sont une BD"), and
        "bd", boulevard, is masculine (Wiktionnaire,
        "bd": "Boulevard", m), so it stays as written after a feminine or plural determiner: "la bd Astérix"."""
        before, begin = _word_before(text, position)
        lower = before.lower()
        if key in data["street_titles"]:
            return data["determiners"].get(lower) not in ("feminine", "plural")
        if key not in data["pronoun_titles"]:
            return True
        if lower in data["inverted_pronouns"] or lower == "ne":
            return False
        if before[:1].isupper():
            head, _ = _word_before(text, begin)
            stop = begin
            while stop and text[stop - 1] in GROUP_SPACES:
                stop -= 1
            if head or (stop and text[stop - 1] not in ".!?:«\"(\u2026"):
                return False
        if any(text.startswith(name, position) and is_bounded(text, position, position + len(name))
               for name in data["title_exceptions"]):
            return False
        following = text[position + len(key):].lstrip(GROUP_SPACES)
        stop = 0
        while stop < len(following) and following[stop].isalpha():
            stop += 1
        word = following[:stop].lower()
        elided = following[stop:stop + 1] in tuple(data["elision_marks"])
        if (word + "'" if elided else word) in data["name_particles"]:
            if following[stop + elided:].lstrip(GROUP_SPACES)[:1].isupper():
                return True
        return word not in _stops(tuple(data["function_words"]), tuple(data["no_de_words"]),
                                  tuple(data["no_noun_words"]))

    def _rates(self, text: str, request: Request) -> Iterator[Span]:
        """The slash and the word after an amount and a currency symbol, "5 €/mois", "20 $/h", with a space on both
        sides of the slash or on neither, and after such a rate, "5 €/an/personne". The word is a word of
        `rate_words` or a unit symbol of `units`, as in "3 €/kg", and ends at a word boundary."""
        data = request.data
        symbols = tuple(symbol for symbol, _ in currency_symbols(request))
        words = sorted((*data["rate_words"], *data["units"]), key=len, reverse=True)
        rate_end = None
        position = text.find("/")
        while position != -1:
            spaced = position and text[position - 1] == " " and text[position + 1:position + 2] == " "
            begin = position - 1 if spaced else position
            after = position + (2 if spaced else 1)
            amount = text[:begin].endswith(symbols) and next(
                (symbol for symbol in symbols if text[:begin].endswith(symbol)), "")
            anchored = rate_end == begin
            if amount:
                head = text[:begin - len(amount)].rstrip(GROUP_SPACES)
                anchored = anchored or bool(head) and head[-1].isdecimal()
            if anchored:
                for word in words:
                    end = after + len(word)
                    if text.startswith(word, after) and is_bounded(text, after, end):
                        yield Span(begin, end, Form.ABBREVIATION, FrozenMap({"key": "/" + word}),
                                   recognizer=self.name)
                        rate_end = end
                        break
            position = text.find("/", position + 1)

    @staticmethod
    def _title_follows(text: str, end: int, data: FrozenMap) -> bool:
        """Whether "et" and another title follow text[:end], which share one name, as in `M. et Mme Dupont`."""
        link = next((link for link in (" et ", "\u00a0et ") if text.startswith(link, end)), "")
        at = end + len(link)
        return bool(link) and any(text.startswith(title, at) and is_bounded(text, at, at + len(title))
                                  for title in ("M.", "Mme", "Mmes", "Mlle", "Mlles", "Dr") if title in data["titles"])

    @staticmethod
    def _name_follows(text: str, end: int, particles: tuple[str, ...]) -> bool:
        """Whether a capitalised word, or a particle and more text, or a hyphen and a capital, follows text[:end]."""
        if end < len(text) and text[end].isalpha():
            return False
        if text.startswith("-", end) and text[end + 1:end + 2].isupper():
            return True
        index = end
        while index < len(text) and text[index] in GROUP_SPACES:
            index += 1
        if index >= len(text):
            return False
        stop = index
        # an elided particle may be written with the typographic apostrophe
        # ("d’Ornano"), as the elision_marks of the language list it
        while stop < len(text) and (text[stop].isalpha() or text[stop] in "'\u2019"):
            stop += 1
        word = text[index:stop].replace("\u2019", "'")
        elided = word[:word.find("'") + 1] if "'" in word else word
        if word.lower() in particles or elided.lower() in particles:
            return stop < len(text)
        return text[index].isupper() and not (len(word) == 1 and text.startswith(".", stop))


_DAY_ALONE = "fr_day_alone"
"""The key of `Request.memo` that holds the starts of the first days of `DateNamed` that a range mark joins to a date."""
_NO_DAY_RANGE = frozenset({"le", "les", "au", "aux", "salle", "chambre", "lot", "quai", "porte", "n\u00b0", "numéro"})
"""The words before `24-26 décembre` that leave its reading open: two days, a period, or the number of a room and a day."""
_DAY_OPENS = re.compile("([0-9][0-9]?)[-–]$")


@dataclass(frozen=True)
class DateNamed:
    """`10 novembre 2026`, `1er nov.`, `10 novembre`, `novembre 2026`: a date with the name or the abbreviation of a
    month, whose full stop also ends a sentence. In `3-5 janvier` the first day is a span too, which reads alone.
    After "du" the second day takes "au": "Le festival se tiendra du 6 au 29 mars" (Office québécois de la langue
    française, Vitrine linguistique, "Répétition du déterminant défini avec des dates coordonnées"). `les 24-25 novembre` can
    mean two days or a period, so it stays as written."""

    name: str = "date_named"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        patterns, symbols = request.data["patterns"], request.data["symbols"]
        folded = fold_digits(text)
        for key in ("date_day_month", "date_month_year"):
            for match in re.finditer(patterns[key], folded):
                start, end = match.span()
                if (not is_bounded(text, start, end) or (start and text[start - 1] in symbols)
                        or not one_digit_set(text[start:end])):
                    continue
                if key == "date_day_month":
                    day, ordinal, month_name, year = match.groups()
                    if ordinal and day != "1":
                        continue
                else:
                    day, month_name, year = None, match.group(1), match.group(2)
                month = _month_number(month_name, request.data)
                if month is None:
                    continue
                trail = ""
                if year is None and month_name.endswith(".") and (
                        next_visible(text, end) == "" or next_visible(text, end).isupper()):
                    trail = "."
                year_value = int(year) if year is not None else None
                opens = _DAY_OPENS.search(folded, max(start - 3, 0), start) if day is not None else None
                lead = _word_before(text, opens.start())[0].lower() if opens is not None else ""
                if opens is not None and lead not in _NO_DAY_RANGE and lead not in request.data["weekdays"].values() and 0 < int(opens.group(1)) < int(day) \
                        and is_bounded(text, opens.start(), start - 1) and is_valid(year_value, month, int(day)) \
                        and not (opens.start() and text[opens.start() - 1] in ".,:/-–"):
                    link = "au" if lead == "du" else request.data["range_word"]
                    request.memo.setdefault(_DAY_ALONE, set()).add(opens.start())
                    yield Span(opens.start(), start, Form.DATE,
                               FrozenMap({"year": None, "month": month, "day": int(opens.group(1)),
                                          "month_written": "name", "era": ""}),
                               trail=f" {link} ", recognizer=self.name)
                if day is not None and not is_valid(year_value, month, int(day)):
                    continue
                yield Span(start, end, Form.DATE,
                           FrozenMap({"year": year_value, "month": month, "day": int(day) if day else None,
                                      "month_written": "name", "era": ""}), trail=trail, recognizer=self.name)


def _month_number(name: str, data: FrozenMap) -> int | None:
    """The number of a month by its name or by its abbreviation, with or without the full stop that the table leaves
    out. "Sept" needs its full stop."""
    lower = name.lower()
    names = [month.lower() for month in data["months"]]
    if lower in names:
        return names.index(lower) + 1
    table = data["month_abbreviations"]
    return table.get(lower) or table.get(lower.removesuffix("."))


LANGUAGE = LanguageSpec(
    code="fr",
    varieties=VARIETIES,
    data=DATA,
    recognizers=(
        SHARED["lexicon"],
        Telephone(declines=True, spaces=GROUP_SPACES, plans=PLANS),
        SHARED["color"],
        SHARED["idiom"],
        DateNamed(),
        SHARED["date_numeric"],
        DayMonth(),
        Ratio(),
        ColonDuration(),
        Eliding(FrenchTime()),
        Eliding(BareClock()),
        Telephone(spaces=GROUP_SPACES, plans=PLANS),
        Eliding(SHARED["money_range"]),
        Eliding(FrenchMoney()),
        SHARED["kept_money"],
        Eliding(FrenchPercentRange()),
        FrenchPercent(),
        Eliding(Metres()),
        Eliding(FrenchMeasure()),
        Year(),
        SHARED["expression"],
        SmallPart(),
        FractionMeasure(),
        SHARED["fraction"],
        Score(),
        FrenchRange(),
        Roman(),
        Weekday(),
        WindPoint(),
        OrdinalMark(accept=ordinal_fits, tables=("ordinal_spellings",)),
        Abbreviation(),
        FrenchDecimal(),
        FrenchCardinal(),
    ),
    verbalizers={
        Form.LEXICON: speak_lexicon,
        Form.COLOR: speak_color,
        Form.IDIOM: speak_idiom,
        Form.DATE: speak_date,
        Form.TIME: eliding(speak_time),
        Form.TELEPHONE: speak_telephone,
        Form.MONEY: eliding(speak_money),
        Form.PERCENT: eliding(speak_percent),
        Form.MEASURE: eliding(speak_measure),
        Form.YEAR: speak_year,
        Form.EXPRESSION: speak_expression,
        Form.FRACTION: eliding(speak_fraction),
        Form.RANGE: eliding(speak_range),
        Form.ROMAN: speak_roman,
        Form.ORDINAL: speak_ordinal,
        Form.ABBREVIATION: speak_french_abbreviation,
        Form.DECIMAL: speak_french_decimal,
        Form.CARDINAL: eliding(speak_cardinal),
    },
    writers=("numtag",),
    spellers={
        Form.CARDINAL: SPELLER,
        Form.ORDINAL: SPELLER,
        Form.DECIMAL: SPELLER,
        Form.FRACTION: SPELLER,
        Form.YEAR: SPELLER,
    },
    genders=frozenset({MASCULINE, FEMININE}),
    default_gender=MASCULINE,
    context_words=True,
    options={
        "date_order": frozenset({"DMY", "MDY"}),
        "clock": frozenset({"24h", "12h"}),
        "minute_style": frozenset({"number", "phrase"}),
        "decimal_mark": frozenset({",", "."}),
        "scale": frozenset({"long"}),
        "register": frozenset({"formal", "colloquial"}),
        "default_gender": frozenset({"masculine", "feminine"}),
        "phone_regions": frozenset(PLANS),
        "unit_names": frozenset({"everyday", "full"}),
    },
    not_applicable=frozenset(READING_OPTIONS) - {"unit_names"},
)
