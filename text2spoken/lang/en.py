"""English: en-GB, the default variety, and en-US.

The module reads cardinals, ordinals, decimals, fractions, ranges, dates, clock times, money, units,
Roman numerals, e-mail and web addresses, runs of capital letters, addresses and symbols. Number words
come from CLDR RBNF, and unit, currency and symbol names come from CLDR 49. American English writes no
"and" in the whole part of a number, and British English writes "one hundred and one", so each variety
names its rule set.

The rules and their sources are in docs/languages/en.md.
"""
from __future__ import annotations

import json
import re
import unicodedata
from bisect import bisect_right
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cache
from importlib.resources import files

from text2spoken.core.color import speak_color
from text2spoken.core.currencies import currency_name, currency_table
from text2spoken.core.dates import is_valid
from text2spoken.core.electronic import speak_electronic
from text2spoken.core.language import LanguageSpec, Request, Variety, plural_category
from text2spoken.core.letters import speak_letters
from text2spoken.core.numbers import Number, written_amount
from text2spoken.core.recognizers import (PHONE_PLANS, SHARED, VULGAR_FRACTIONS, Abbreviation, DateNumeric, Measure, Money,
                                          MoneyRange, OrdinalMark, Telephone, Year, amount_words, join_ranges, number_gaps,
                                          proper_fraction,
                                          _period_after, signed, speak_abbreviation, speak_cardinal, speak_decimal,
                                          speak_expression, speak_fraction as core_speak_fraction, speak_idiom,
                                          speak_lexicon, speak_ordinal,
                                          speak_percent, speak_range, speak_telephone, unit_after)
from text2spoken.core.spans import Features, Span, SpanContext, clause_breaks, clause_window, context_words
from text2spoken.core.spellers import NumtagSpeller, RbnfSpeller, bounded_integer, spell_digits
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.times import twelve_hour
from text2spoken.core.tokens import Token, fold_digits, is_bounded, is_word_char, next_visible, one_digit_set
from text2spoken.core.units import unit_reading, unit_table
from text2spoken.lang._en_data import (_CODAS, COLORS, COMPASS_POINTS, FUNCTION_WORDS, LETTER_ONSETS, REGNAL_NAMES,
                                       SAINT_NAMES, SAINT_PLACES, SENTENCE_OPENERS, STATE_CODES, STATE_NAMES,
                                       STREET_NAMES, STREET_SUFFIXES, STREET_TYPES, VERSE_BOOKS)
from text2spoken.params import FrozenMap, Form, READING_OPTIONS, freeze

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
MONTH_ABBREVIATIONS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "Jun": 6, "Jul": 7, "Aug": 8, "Sep": 9, "Sept": 9,
                       "Oct": 10, "Nov": 11, "Dec": 12}
_FULL_MONTHS = "|".join(MONTHS + [month.lower() for month in MONTHS])
_SHORT_MONTHS = "|".join(sorted(MONTH_ABBREVIATIONS, key=len, reverse=True))
_MONTH = f"({_FULL_MONTHS}|(?:{_SHORT_MONTHS})[.]?)"
"""A month. The full stop of an abbreviation, as in `Jan. 5`, belongs to it; `_trim_stop` gives back a full stop that
ends the sentence."""
_ORDINAL_MARK = "(?:st|nd|rd|th)"



@cache
def _names(file: str) -> frozenset[str]:
    """The `names` field of a person-name list of `text2spoken/data/en/`, read on first use, because importing a
    language file reads no file (contract clause 12)."""
    return frozenset(json.loads((files("text2spoken") / "data" / "en" / file).read_text(encoding="utf-8"))["names"])




# USPS Publication 28, Appendix B, "Geographic Directional".
DIRECTIONALS = {"n": "North", "e": "East", "s": "South", "w": "West", "ne": "Northeast", "se": "Southeast",
                "nw": "Northwest", "sw": "Southwest"}

# USPS Publication 28, Appendix C2: the approved abbreviation of each secondary unit designator that takes a range.
SECONDARY_UNITS = {"apt": "Apartment", "bldg": "Building", "dept": "Department", "fl": "Floor", "hngr": "Hanger",
                   "rm": "Room", "spc": "Space", "ste": "Suite", "trlr": "Trailer"}


def _unit(one: str, other: str, **patterns: str) -> dict:
    return {"names": {"one": "{0} " + one, "other": "{0} " + other}, **patterns}


EVERYDAY_UNITS = {
    "mi": _unit("mile", "miles"), "ft": _unit("foot", "feet"), "yd": _unit("yard", "yards"),
    "sq ft": _unit("square foot", "square feet"), "sq mi": _unit("square mile", "square miles"),
    **dict.fromkeys(("lb", "lbs"), _unit("pound", "pounds")), "oz": _unit("ounce", "ounces"),
    "fl oz": _unit("fluid ounce", "fluid ounces"), "tsp": _unit("teaspoon", "teaspoons"),
    **dict.fromkeys(("tbsp", "Tbsp"), _unit("tablespoon", "tablespoons")),
    **dict.fromkeys(("h", "hr", "hrs"), _unit("hour", "hours", per="{0} per hour")),
    **dict.fromkeys(("min", "mins"), _unit("minute", "minutes", per="{0} per minute")),
    **dict.fromkeys(("sec", "secs"), _unit("second", "seconds", per="{0} per second")),
    "°": _unit("degree", "degrees"), "¢": _unit("cent", "cents"),
}
"""The units of recipes, distances and timers, with their CLDR 49 en names. They stand here and not in
`unit_symbols`, because a symbol of that list blocks a year in any case (`Year`), and `SEC`, `MI` and `MIN` are names
in `In 2010 SEC rules changed`."""


DATA = freeze({
    "number_marks": {"Latn": [{"decimal": ".", "group": ","}, {"decimal": ",", "group": "."}]},
    "defaults": {"date_order": "DMY", "clock": "12h", "minute_style": "number", "decimal_mark": ".",
                 "scale": "short"},
    "sign_words": {"-": "minus", "+": "plus"},
    "decimal_word": "point",
    "decimal_break": ",",
    "digit_words": ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"],
    "leads": {"#": "number", "-": ""},
    "fraction_names": {"2": ["half", "halves"], "4": ["quarter", "quarters"]},
    "mixed_word": "and",
    "idioms": {"24/7": "twenty-four seven", "50/50": "fifty-fifty"},
    "range_word": "to",
    "range_marks": ["-", "–"],
    "clock_marks": [{"mark": ":", "seconds": True, "needs": "evidence"},
                    {"mark": ".", "seconds": False, "needs": "day_period"}],
    "dimension_marks": ["x", "×"],
    "dimension_word": "by",
    "operators": {"+": "plus", "−": "minus", "×": "times", "÷": "divided by", "=": "equals"},
    "time_words": ["at", "from", "until", "till", "since", "before", "after", "around"],
    "time_leads": ["it's", "it’s", "it s", "it is", "it was", "time is", "it's now", "it’s now", "it s now", "it is now"],  # the default tokenizer splits "it’s"
    "year_words": ["in", "since", "until", "till", "during", "circa", "year", "early", "mid", "late", "spring", "summer",
                   "autumn", "fall", "winter", "q1", "q2", "q3", "q4"],
    "year_links": ["and", "or", "to"],
    "year_openers": {"from": "to", "between": "and"},
    "date_leads": ["on", "due", "until", "through", "since", "mon", "tue", "wed", "thu", "fri", "sat", "sun"],
    "rate_words": ["month", "mo", "year", "yr", "week", "wk", "day", "night", "hour", "hr", "person", "gal", "gallon",
                   "lb", "kg", "oz", "mile", "minute", "min", "unit", "seat", "user"],
    "rate_names": {"mo": "month", "yr": "year", "wk": "week", "hr": "hour", "gal": "gallon", "lb": "pound",
                   "kg": "kilogram", "oz": "ounce", "min": "minute"},
    "function_words": FUNCTION_WORDS,
    "day_periods": {"am": ["am", "a.m.", "AM", "A.M."], "pm": ["pm", "p.m.", "PM", "P.M."]},
    "spoken_periods": {"am": "AM", "pm": "PM"},
    "minute_phrases": {"0": "{hour} o'clock", "15": "quarter past {hour}", "30": "half past {hour}",
                       "45": "quarter to {next_hour}"},
    "months": MONTHS,
    "month_abbreviations": MONTH_ABBREVIATIONS,
    "weekdays": {"Mon": "Monday", "Tue": "Tuesday", "Tues": "Tuesday", "Wed": "Wednesday", "Weds": "Wednesday",
                 "Thu": "Thursday", "Thur": "Thursday", "Thurs": "Thursday", "Fri": "Friday", "Sat": "Saturday",
                 "Sun": "Sunday"},
    "duration_words": ["lap", "took", "take", "takes", "lasts", "lasted", "timer", "stopwatch", "track", "song", "video",
                       "duration", "length", "runtime", "pace", "split", "left", "remaining", "long", "clip",
                       "trailer", "episode", "plank"],
    "words_after_duration": ["left", "remaining", "long"],
    "ratio_words": ["ratio", "ratios", "proportion", "proportions", "odds", "scale", "dilution", "score", "scores",
                    "verse", "verses", "chapter", "psalm", "psalms"],
    "ratio_nouns": ["ratio", "ratios", "proportion", "proportions", "odds", "scale", "dilution", "dilutions"],
    "mix_words": ["mix", "mixed", "mixing", "dilute", "diluted", "mixture", "concentration"],
    "verse_words": ["verse", "verses", "chapter", "chapters", "psalm", "psalms", "gospel", "bible"],
    "verse_books": VERSE_BOOKS,
    "screen_words": ["screen", "screens", "monitor", "monitors", "display", "displays", "tv", "tvs", "television",
                     "televisions", "widescreen", "projector", "format", "formats", "aspect", "video", "videos",
                     "image", "images", "photo", "photos", "picture", "pictures", "wallpaper", "wallpapers", "crop"],
    "screen_shapes": ["16:9", "9:16", "4:3", "3:4", "21:9", "32:9", "18:9", "16:10", "5:4", "4:5", "3:2", "2:3"],
    "shape_word": "by",
    "span_words": ["in", "for", "within", "under"],
    "record_words": ["record", "best", "pb", "marathon", "total"],
    "possessives": ["my", "your", "his", "her", "its", "our", "their", "whose", "winning", "finishing"],
    "street_leads": ["on", "at", "down", "along", "off", "up", "near", "to", "from", "of", "onto", "via", "toward",
                     "towards", "past", "across", "between"],
    "street_types": STREET_TYPES,
    "state_names": STATE_NAMES,
    "street_names": STREET_NAMES,
    "saint_places": SAINT_PLACES,
    "saint_names": SAINT_NAMES,
    "sentence_openers": SENTENCE_OPENERS,
    "wind_words": ["wind", "winds", "gust", "gusts", "breeze", "breezes", "swell", "swells"],
    "heading_words": ["heading", "headed", "bearing", "due"],
    "compass_points": COMPASS_POINTS,
    "angle_words": ["angle", "angles", "arc", "arcs", "latitude", "longitude", "declination", "inclination", "azimuth",
                    "bearing", "parallax", "degree", "degrees", "north", "south", "east", "west"],
    "score_words": ["score", "scores", "scoring", "win", "wins", "won", "winning", "lose", "loses", "lost", "beat",
                    "beats", "lead", "leads", "led", "leading", "trail", "trails", "trailed", "trailing", "draw",
                    "drew", "tied", "victory", "defeat", "match", "game"],
    "score_zero": "nil",
    "label_nouns": ["bus", "route"],
    "label_reading": "digits",
    "label_verbs": ["arrives", "closes", "departs", "goes", "leaves", "opens", "runs", "stops"],
    "count_nouns": ["people", "men", "women", "children", "seconds", "minutes", "hours", "days", "weeks", "months", "years",
                    "times", "nights", "percent", "dollars", "pounds", "euros", "miles", "feet", "meters", "metres"],
    "scale_nouns": ["full", "empty", "scale", "size", "model", "inch", "mile", "acre", "cup", "share"],
    "weekday_words": ["on", "next", "last", "this", "every", "until", "by", "since"],
    "numeric_date_reading": {"full": "the {day} of {month} {year}", "no_year": "the {day} of {month}"},
    "currencies": {
        "USD": {"one": "dollar", "other": "dollars", "minor": {"one": "cent", "other": "cents"}},
        "GBP": {"one": "pound", "other": "pounds", "minor": {"one": "penny", "other": "pence"}},
        "EUR": {"minor": {"one": "cent", "other": "cents"}},
        "JPY": {"one": "yen", "other": "yen", "minor": {"one": "sen", "other": "sen"}},
        "CAD": {"symbols": ["C$"], "minor": {"one": "cent", "other": "cents"}},
    },
    "currency_symbols": ["USD", "EUR", "GBP", "JPY", "CHF"],
    "scales": {"thousand": "thousand", "million": "million", "billion": "billion", "trillion": "trillion",
               "k": "thousand", "m": "million", "bn": "billion", "tn": "trillion",
               "K": "thousand", "M": "million", "B": "billion", "T": "trillion"},
    "percent": {"signs": ["%"], "position": "after", "word": "per cent"},
    "unjoined_symbols": ["CD", "ML"],
    "unit_symbols": ["kg", "g", "mg", "km", "m", "cm", "mm", "mph", "ml", "MHz", "GHz", "MB"],
    "decimal_unit_symbols": ["L"],
    "extra_units": EVERYDAY_UNITS,
    "fraction_units": ["mi", "ft", "lb", "lbs", "oz", "fl oz", "tsp", "tbsp", "Tbsp", "h", "hr", "hrs", "min",
                       "mins", "sec", "secs", "yd", "sq ft", "sq mi"],
    "phone_words": ["phone", "telephone", "tel", "call", "dial", "ring", "text", "mobile", "cell", "fax"],
    "short_codes": ["000", "101", "111", "112", "211", "311", "411", "511", "611", "711", "811", "911", "988", "999"],
    "list_links": ["and", "or"],
    "phone_shapes": ["[(][2-9][0-9]{2}[)] [2-9][0-9]{2}[- ][0-9]{4}", "[2-9][0-9]{2}-[2-9][0-9]{2}-[0-9]{4}"],
    "phone_unit_shapes": ["(?:[(]0[0-9]*[)]|0[0-9]*)(?: [0-9]+)+"],
    "phone_kept_shapes": ["[1-9][0-9]{0,2}(?: [0-9]{3})+"],
    "no_phone_shapes": ["(?:1[0-9]{3}|20[0-9]{2})-(?:1[0-9]{3}|20[0-9]{2})"],
    "color_words": ["color", "colour", "colors", "colours"],
    "colors": COLORS,
    "titles": {"Dr.": "Doctor", "Mr.": "Mister", "Mrs.": "Missus", "Ms.": "Ms", "Prof.": "Professor",
               "Capt.": "Captain", "Col.": "Colonel", "Gen.": "General", "Gov.": "Governor", "Lt.": "Lieutenant",
               "Rev.": "Reverend", "Sen.": "Senator", "Sgt.": "Sergeant", "Mt.": "Mount",
               "Dr": "Doctor", "Mr": "Mister", "Mrs": "Missus"},
    "abbreviations": {"etc.": "et cetera", "e.g.": "for example", "i.e.": "that is", "vs.": "versus",
                      "Prof.": "Professor", "Mr.": "Mister", "Mrs.": "Missus", "approx.": "approximately",
                      "Dept. of": "Department of", "w/": "with", "w/o": "without"},
    "name_suffixes": {"Jr.": "Junior", "Jr": "Junior", "Sr.": "Senior"},
    "sentence_final": ["etc.", "Prof.", "Mr.", "Mrs.", "approx."],
    "address_position": "last",
    "address_suffixes": STREET_SUFFIXES,
    "address_directions": DIRECTIONALS,
    "address_units": SECONDARY_UNITS,
    "address_saints": {"st": "Saint"},
    "address_states": STATE_CODES,
    "number_abbreviations": {"Hwy.": "Highway", "Hwy": "Highway", "No.": "number", "Nos.": "numbers", "p.": "page", "pp.": "pages", "vol.": "volume",
                             "Vol.": "Volume", "fig.": "figure", "Fig.": "Figure", "Sec.": "Section"},
    "symbols": {"%": "percent", "$": "money", "£": "money", "€": "money", "¥": "money", "°": "measure",
                "×": "measure"},
    "ordinal_marks": ["st", "nd", "rd", "th"],
    "electronic_symbols": {"@": "at", ".": "dot", "-": "dash", "_": "underscore", "/": "slash", ":": "colon",
                           "~": "tilde", "#": "hash", "?": "question mark", "=": "equals", "&": "ampersand",
                           "+": "plus"},
    "letter_names": dict(zip("abcdefghijklmnopqrstuvwxyz", (
        "a", "bee", "see", "dee", "e", "ef", "gee", "aitch", "i", "jay", "kay", "el", "em", "en", "o", "pee", "cue",
        "ar", "ess", "tee", "u", "vee", "double-u", "ex", "wye", "zed"))),
    "electronic_vowels": ["a", "e", "i", "o", "u"],
    "electronic_schemes": {"http": "drop", "https": "drop", "ftp": "read"},
    "electronic_tlds": ["com", "org", "net", "edu", "gov", "uk"],
    "letter_vowels": ["a", "e", "i", "o", "u", "y", "aw", "ew", "ow"],
    "letter_onsets": LETTER_ONSETS,
    "letter_codas": [*_CODAS, *(coda + "s" for coda in _CODAS if not coda.endswith(("s", "z", "x", "sh", "ch")))],
    "regnal_titles": ["King", "Queen", "Pope", "Prince", "Princess", "Saint", "Emperor", "Empress", "Tsar", "Tsarina",
                      "king", "queen", "pope", "prince", "princess", "saint", "emperor", "empress", "tsar", "tsarina"],
    "apposition_marks": [",", "(", "[", '"', "“", "‘", "'", "«", ")", "]", "”", "’", "»"],
    "regnal_names": REGNAL_NAMES,
    "roman_words": ["CC", "CD", "CDI", "CDL", "CI", "CL", "CM", "CML", "CV", "DC", "DIV", "DL", "MC", "MCI", "MD",
                    "MDC", "MI", "MIX", "ML", "MM", "MV", "MX", "XL"],
    "roman_nouns": ["chapter", "volume", "book", "act", "grade", "episode", "section", "part", "phase", "class",
                    "level", "stage", "type", "war", "world war", "super bowl"],
    "roman_letter_nouns": ["chapter", "volume", "book", "act", "episode", "war", "world war", "super bowl"],
    "letter_words": ["I", "A", "DO", "NO", "TO", "IN", "ON", "AT", "OF", "IT", "IS", "BE", "WE", "ME", "MY", "SO", "UP",
                     "OR", "AN", "AS", "BY", "GO", "HE", "IF", "AM"],
    "letter_runs": {"CIA": "letters", "IRS": "letters", "USA": "letters", "IBS": "letters", "IDS": "letters"},
    "patterns": {
        "expression": "[-−+]?[0-9]+(?: ?[+−×÷=] ?[-−+]*[0-9]+)+",
        "date_month_day": _MONTH + " ([0-9][0-9]?)" + _ORDINAL_MARK + "?(?:,? ([0-9][0-9][0-9][0-9]))?",
        "date_day_month": "([0-9][0-9]?)" + _ORDINAL_MARK + "? (?:of )?" + _MONTH + "(?:,? ([0-9][0-9][0-9][0-9]))?",
        "date_month_year": _MONTH + " ([0-9][0-9][0-9][0-9])",
        "days_month_first": f"{_MONTH} ([0-9][0-9]?){_ORDINAL_MARK}?([-–])([0-9][0-9]?){_ORDINAL_MARK}?"
                            "(?:,? ([0-9][0-9][0-9][0-9]))?",
        "days_day_first": f"([0-9][0-9]?){_ORDINAL_MARK}?([-–])([0-9][0-9]?){_ORDINAL_MARK}? {_MONTH}"
                          "(?:,? ([0-9][0-9][0-9][0-9]))?",
        "decade": "(?:(1[0-9]|20)([0-9]0)|['’]([1-9]0)|([2-9]0))s",
    },
})

VARIETIES = (
    Variety("en-GB", freeze({"colors": {code: name.replace("gray", "grey") for code, name in COLORS.items()
                                        if "gray" in name},
                             "currencies": {"USD": {"symbols": ["$"]}, "JPY": {"symbols": ["¥"]}}})),
    Variety("en-US", freeze({
        "defaults": {"date_order": "MDY"},
        "currencies": {"USD": {"symbols": ["US$"]}},
        "letter_names": {"z": "zee"},
        "numeric_date_reading": {"full": "{month} {day} {year}", "no_year": "{month} {day}"},
        "percent": {"word": "percent"},
        "titles": {"Dr": None, "Mr": None, "Mrs": None},
        "score_zero": "nothing",
        "label_nouns": ["room", "rooms", "flight", "bus", "route", "highway", "hwy", "interstate", "apartment", "suite", "gate",
                        "channel", "building"],
        "label_reading": "pairs",
    })),
)


def ordinal_suffix(number: int) -> str:
    """The written suffix of an English ordinal: "th" when the tens digit is 1, else by the last digit."""
    if number // 10 % 10 == 1:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")


class EnglishSpeller:
    """numtag integers in the tag of the request, RBNF years, decimals read digit by digit after "point"."""

    def __init__(self):
        self.numtag = NumtagSpeller({})
        self.rbnf = {
            "en-GB": RbnfSpeller(cardinal={Features(): "spellout-cardinal-verbose"},
                                 ordinal={Features(): "spellout-ordinal-verbose"}),
            "en-US": RbnfSpeller(cardinal={Features(): "spellout-cardinal"}, ordinal={Features(): "spellout-ordinal"}),
        }

    def _speller(self, request: Request):
        """numtag has no Indian English writer, so `en-IN` keeps the lakh and crore of CLDR `en_IN`."""
        return self.rbnf[request.variety.tag] if request.tag.startswith("en-IN") else self.numtag

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self._speller(request).cardinal(digits, features, request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return self._speller(request).ordinal(digits, features, request)

    def year(self, digits: str, features: Features, request: Request) -> str:
        """`spellout-numbering-year`, except that a year it reads with "thousand" reads as the cardinal of the
        variety: "two thousand (and) one" for 2001 (Wikipedia, "English numerals", Dates)."""
        words = self.rbnf[request.variety.tag].year(digits, features, request)
        return self.cardinal(digits, features, request) if "thousand" in words else words

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        whole = self.cardinal(integer or "0", features, request)
        return f"{whole} {request.data['decimal_word']} {spell_digits(fraction, request)}"

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        """One-half, two-thirds, three-quarters, one one-hundredth (Wikipedia, "English numerals")."""
        top = self.cardinal(numerator, features, request)
        plural = bounded_integer(numerator) != 1
        value = bounded_integer(denominator)
        names = None if value is None else request.data["fraction_names"].get(str(value))
        if names is not None:
            bottom = names[plural]
        else:
            ordinal = self.ordinal(denominator, features, request)
            if value >= 100 and str(value).strip("0") == "1" and " " not in ordinal:
                ordinal = f"one {ordinal}"  # numtag reads 100th "hundredth"; the fraction keeps "one one-hundredth"
            bottom = ordinal.replace(" ", "-") + ("s" if plural else "")
        simple = " " not in top and "-" not in top and "-" not in bottom
        return f"{top}-{bottom}" if simple else f"{top} {bottom}"


SPELLER = EnglishSpeller()


def _cardinal(digits: str, request: Request) -> str:
    return SPELLER.cardinal(digits, Features(), request)


def speak_fraction(span: Span, context: SpanContext) -> str:
    """A fraction; a mixed number reads its whole part, "and", and the fraction, with "a" for the numerator 1 of a
    half and a quarter: "one and a half", "six and a quarter", "seven and five eighths" (Wikipedia, "English
    numerals", Fractions and decimals: "Fractions together with an integer are read as follows")."""
    fields, request = span.fields, context.request
    if not fields["whole"]:
        return core_speak_fraction(span, context)
    numerator, denominator = fields["numerator"], fields["denominator"]
    names = request.data["fraction_names"].get(denominator)
    part = (f"a {names[0]}" if numerator == "1" and names is not None
            else SPELLER.fraction(numerator, denominator, Features(), request))
    return f"{SPELLER.cardinal(fields['whole'], Features(), request)} {request.data['mixed_word']} {part}"


def speak_date(span: Span, context: SpanContext) -> str:
    """A day-first reading says "the", the ordinal day, "of" and the month (Wikipedia, "Date and time notation in
    the United Kingdom": "When saying the date, it is usually pronounced using "the", then the ordinal number of the
    day first, then the preposition "of", then the month"). When the text writes "the" right before the date, with
    whitespace alone between them, the reading says no second one: `the 3rd of May` reads "the third of May". The
    date recognizers mark such a date in `Request.memo` (`mark_article`). A day of a range that takes
    its month from the other day, as `7` in `January 5-7`, reads alone (`_DAY_ALONE`)."""
    request = context.request
    fields = span.fields
    month = request.data["months"][fields["month"] - 1]
    year = SPELLER.year(str(fields["year"]), Features(), request) if fields["year"] is not None else None
    if fields["day"] is None:
        return f"{month} {year}"
    day = SPELLER.ordinal(str(fields["day"]), Features(), request)
    if span.start in request.memo.get(_DAY_ALONE, ()):
        if fields["written_order"] == "MDY":
            return day if year is None else f"{day} {year}"
        return day if span.start in request.memo.get(_ARTICLE, ()) else f"the {day}"
    if fields["month_written"] == "name":
        template = "{month} {day} {year}" if fields["written_order"] == "MDY" else "the {day} of {month} {year}"
    else:
        template = request.data["numeric_date_reading"]["full"]
    if span.start in request.memo.get(_ARTICLE, ()):
        template = template.removeprefix("the ")
    if year is None:
        template = template.replace(" {year}", "")
    return template.format(month=month, day=day, year=year)


def speak_time(span: Span, context: SpanContext) -> str:
    """The 12-hour reading says the day period that the text writes, or that hours 0 and 13 to 23 imply
    (Wikipedia, "12-hour clock"), before the seconds: "two oh five PM and thirty seconds". Minutes 1 to 9 read "oh one"
    to "oh nine". The first time of `2-4 PM` reads its
    hour alone, because the period after the second one belongs to both."""
    request = context.request
    params = request.params
    fields = span.fields
    hour, minute, second = fields["hour"], fields["minute"], fields["second"]
    period = fields["period"]
    if period is None and params.clock == "12h" and (hour == 0 or hour >= 13):
        period = "pm" if hour >= 13 else "am"
    twelve = fields["period"] is not None or params.clock == "12h"
    face = twelve_hour(hour) if twelve else hour
    next_face = twelve_hour(hour + 1) if twelve else (hour + 1) % 24
    phrase = request.data["minute_phrases"].get(str(minute))
    if params.minute_style == "phrase" and phrase is not None and second is None:
        words = phrase.format(hour=_cardinal(str(face), request), next_hour=_cardinal(str(next_face), request))
    elif minute == 0 and second is None:
        if span.start in request.memo.get(_OPENS_RANGE, ()):
            words = _cardinal(str(face), request)
        elif not twelve:
            words = f"{_cardinal(str(face), request)} hundred"
        elif period is not None:
            words = _cardinal(str(face), request)
        else:
            words = request.data["minute_phrases"]["0"].format(hour=_cardinal(str(face), request))
    else:
        minutes = f"oh {_cardinal(str(minute), request)}" if minute < 10 else _cardinal(str(minute), request)
        words = f"{_cardinal(str(face), request)} {minutes}"
    if period is not None:
        words += " " + request.data["spoken_periods"][period]
    if second is not None:
        unit = "second" if plural_category(request, str(second)) == "one" else "seconds"
        words += f" and {_cardinal(str(second), request)} {unit}"
    return words


def _before_noun(context: SpanContext) -> bool:
    """Whether the amount stands between an article or another determiner and a noun, as `12 oz` in `a 12 oz can` and `$20` in
    `a $20 bill`: a word in lowercase letters follows it that is in none of `function_words`, `_NO_NOUNS` and
    `_VERBS_AND_ADVERBS_AFTER`. Its unit is then singular
    (Wikipedia, "Compound modifier": "When a numeral and a noun are used in a compound modifier that precedes a noun,
    the noun in the modifier takes the singular form")."""
    follower = context.after[0] if context.after else ""
    lead = context.before[-1].lower() if context.before else ""
    if not follower.isalpha() or not follower.islower() or follower in _NO_NOUNS \
            or follower in _VERBS_AND_ADVERBS_AFTER \
            or follower in context.request.data["function_words"]:
        return False
    return lead in ("a", "an") or lead in _DETERMINERS and not follower.endswith(("ed", "ing"))


_DETERMINERS = frozenset({"the", "this", "that", "my", "your", "his", "her", "its", "our", "their", "each", "every"})
_NO_NOUNS = frozenset({"of", "between", "per", "away", "more", "less", "worth", "left", "each", "plus", "along", "around", "over",
                       "under", "above", "below", "into", "across", "through", "up", "down", "apart", "paid", "spent",
                       "lost", "not", "may", "will", "would", "could", "should", "out", "off", "if", "because", "than"})
"""Words after an amount that are no noun, as in `the 5 km between them` and `the $20 he paid`."""

_VERBS_AND_ADVERBS_AFTER = frozenset({"came", "comes", "went", "goes", "includes", "covers", "gets", "helps", "buys",
                                      "made", "makes", "contains", "back", "yesterday", "daily", "home", "altogether",
                                      "stir"})
"""Verbs and adverbs after an amount that are no noun either, so the unit keeps its plural, as in `Every $10 helps`
and `I gave her $20 yesterday`."""


def _irregular_cents(fields: FrozenMap, currency: FrozenMap) -> bool:
    """Whether the amount names cents whose plural takes no "s", as the pence of `£9.99`: "a nine pound and ninety-nine
    penny book" is no English, so both names keep their plural."""
    amount, minor = fields["amount"], currency.get("minor")
    return (minor is not None and minor["other"] != minor["one"] + "s" and not isinstance(amount, tuple)
            and len(amount["fraction"]) == 2 and bool(amount["fraction"].strip("0")))


def speak_money(span: Span, context: SpanContext) -> str:
    """A scale word comes between the amount and the plural currency name: "two million dollars". Two decimals
    read as the minor unit when the currency names one: "five dollars and fifty cents". The two amounts of a range,
    as in `$10-20`, take "to" between them and one currency name, and with cents each amount reads whole. Between "a" and a noun the names are singular, as in "a twenty dollar bill"
    (`_before_noun`)."""
    request = context.request
    fields = span.fields
    currency = currency_table(request)[fields["currency"]]
    if _before_noun(context) and not _irregular_cents(fields, currency):
        currency = FrozenMap({**currency, "other": currency["one"],
                              **({"minor": {"one": currency["minor"]["one"], "other": currency["minor"]["one"]}}
                                 if "minor" in currency else {})})
    if isinstance(fields["amount"], tuple):
        link = f" {request.data['range_word']} "
        if fields["scale"] or not any(len(amount["fraction"]) == 2 for amount in fields["amount"]):
            scale = request.data["scales"][fields["scale"]] + " " if fields["scale"] else ""
            return f"{link.join(amount_words(a, request) for a in fields['amount'])} {scale}{currency['other']}"
        return link.join(speak_money(replace(span, fields=FrozenMap({**fields, "amount": amount})), context)
                         for amount in fields["amount"])
    amount = FrozenMap({**fields["amount"], "sign": ""})
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if fields["scale"]:
        amount = FrozenMap({**amount, "fraction": (fraction or "").rstrip("0")})
        words = f"{amount_words(amount, request)} {request.data['scales'][fields['scale']]} {currency['other']}"
    elif len(fraction) == 2 and "minor" in currency:
        major = f"{_cardinal(integer, request)} {currency_name(currency, plural_category(request, integer))}"
        minor_digits = str(int(fraction))
        minor = f"{_cardinal(minor_digits, request)} {currency['minor'][plural_category(request, minor_digits)]}"
        if int(fraction) == 0:
            words = major
        else:
            words = minor if bounded_integer(integer) == 0 else f"{major} and {minor}"
    else:
        category = plural_category(request, written_amount(amount))
        words = f"{amount_words(amount, request)} {currency_name(currency, category)}"
    return signed(words, fields["amount"]["sign"], request)


def speak_measure(span: Span, context: SpanContext) -> str:
    """The number and the CLDR name of the unit in the plural category of the number. Between "a" and a noun the unit
    is singular, as in "a twelve ounce can" (`_before_noun`). A height in feet and inches,
    `6'2"`, reads "six foot two" (Wiktionary, "foot": "in some contexts, foot itself may be used ("he is six foot
    two")"), and `5 ft 10 in` names both units."""
    request = context.request
    relation = span.fields["relation"]
    if relation in ("height", "feet_and_inches"):
        feet, inches = (_cardinal(amount["integer"], request) for amount in span.fields["amount"])
        if relation == "height":
            return f"{feet} foot {inches}"
        category = plural_category(request, span.fields["amount"][0]["integer"])
        unit = "inch" if inches == "one" else "inches"
        return unit_reading(request, "ft", category)[0].replace("{0}", feet) + f" {inches} {unit}"
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    compound = _before_noun(context) or span.start in request.memo.get(_COMPOUNDS, ())
    category = "one" if compound else plural_category(request, written_amount(amounts[-1]))
    pattern, _ = unit_reading(request, span.fields["unit"], category)
    link = request.data["range_word" if relation == "range" else "dimension_word"]
    return pattern.replace("{0}", f" {link} ".join(amount_words(a, request) for a in amounts))


def speak_short(span: Span, context: SpanContext) -> str:
    """The reading of a day of the week or of a suffix of a name, from its own table, and the reading that `Street` and
    `WindPoint` find; any other abbreviation reads as the core reads it."""
    data = context.request.data
    key = span.fields["key"]
    if key.startswith(_STREET):
        return data["street_types"][key[len(_STREET):]][0]
    if key.startswith(_DIRECTION):
        return data["address_directions"][key[len(_DIRECTION):].rstrip(".").lower()]
    if key.startswith(_POINT_OF_WIND):
        return data["compass_points"][key[len(_POINT_OF_WIND):]]
    if key.startswith(_SAINT_KEY):
        return data["address_saints"]["st"]
    if key.startswith("/"):
        word = key[1:]
        return f" per {data['rate_names'].get(word, word)}"
    for table in ("weekdays", "name_suffixes"):
        if key in data[table]:
            return data[table][key]
    return speak_abbreviation(span, context)


def _label_words(digits: str, request: Request) -> str:
    """A number of three or four digits that names a room, a flight or a road. The style `pairs` is American: "One-oh-one"
    for 101, "One-ten" for 110 and "Three-ninety-four" for 394, and "forty-one oh five" for four digits. The style
    `digits` is British: "One-one-oh" for 110 and "One-five-two" for 152 on a bus (Wikipedia, "English numerals")."""
    def pair(two: str) -> str:
        return _cardinal(two, request) if two[0] != "0" else f"oh {_cardinal(two[1], request)}"

    if request.data["label_reading"] == "pairs" or len(digits) == 4:
        return f"{_cardinal(digits[:-2], request)} {pair(digits[-2:])}"
    return " ".join("oh" if digit == "0" else _cardinal(digit, request) for digit in digits)


def speak_label(span: Span, context: SpanContext) -> str:
    """A cardinal, and a label number that `LabelNumber` finds by its digits or its pairs."""
    if span.start in context.request.memo.get(_LABELS, ()):
        return _label_words(span.fields["digits"], context.request)
    return speak_cardinal(span, context)


def speak_score(span: Span, context: SpanContext) -> str:
    """A range, a ratio that `Ratio` finds, "sixteen by nine" or "two to one", and a score that `Score` finds as its two numbers with no word between them: "two-two" for 2–2 and
    "one-nil" (British) or "one-nothing" (American) for 1–0 (Wikipedia, "English numerals"). A score of three digits
    takes "to", as in the "two to two" of the same page, so that "one hundred ten to ninety-eight" keeps two numbers, and so does a round
    ten before one digit: `30-7` is "thirty to seven", because "thirty seven" is one number."""
    request = context.request
    ratio = request.memo.get(_RATIOS, {}).get(span.start)
    if ratio is not None:
        return f"{_cardinal(span.fields['low'], request)} {ratio} {_cardinal(span.fields['high'], request)}"
    if span.start not in request.memo.get(_SCORES, ()):
        return speak_range(span, context)
    low, high = span.fields["low"], span.fields["high"]
    joined = max(len(low), len(high)) > 2 or len(low) == 2 and low[1] == "0" and low != "10" and len(high) == 1 and high != "0"
    link = f" {request.data['range_word']} " if joined else " "
    return link.join(request.data["score_zero"] if span.fields[end] == "0" else _cardinal(span.fields[end], request)
                     for end in ("low", "high"))


def speak_roman(span: Span, context: SpanContext) -> str:
    """A numeral after a name reads "the" and the ordinal, with a capital: `Henry VIII` reads "Henry the Eighth".
    After a noun of `roman_nouns` it reads the cardinal, with a capital on each word after a capitalised noun and
    with none after a noun in lowercase: `World War II` reads "World War Two" and `chapter IV` "chapter four"."""
    request = context.request
    digits = str(span.fields["value"])
    if span.fields["role"] == "ordinal":
        return "the " + _title_case(SPELLER.ordinal(digits, Features(), request))
    words = SPELLER.cardinal(digits, Features(), request)
    before = context.before[-1] if context.before else ""
    return _title_case(words) if before[:1].isupper() else words


def _title_case(words: str) -> str:
    """Each word and each part of a hyphenated word with a capital, except "and": "One Hundred and Fifty-Seven"."""
    return " ".join(word if word == "and" else "-".join(part[:1].upper() + part[1:] for part in word.split("-"))
                    for word in words.split(" "))


def speak_year(span: Span, context: SpanContext) -> str:
    """The short end of a year range, `45` in `1939-45`, holds the whole year and reads without the century when
    the year reading starts with it: "nineteen thirty-nine to forty-five", "twenty ten to twelve". A decade reads
    as its first year, and its suffix `s` makes the last word plural, with ie for a final y: "nineteen eighties",
    "nineteen hundreds", "eighties"."""
    request = context.request
    digits = span.fields["digits"]
    if span.fields["suffix"] == "s":
        words = SPELLER.year(digits, Features(), request) if len(digits) == 4 else _cardinal(digits, request)
        return words[:-1] + "ie" if words.endswith("y") else words
    words = SPELLER.year(digits, Features(), request)
    century = _cardinal(digits[:2], request) + " "
    if span.end - span.start == 2 and words.startswith(century):
        return words[len(century):]
    return words


@dataclass(frozen=True)
class VulgarFraction:
    name: str = "vulgar_fraction"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        """A vulgar fraction reads as the fraction it decomposes to, `½` as `1/2`, and `⅟` with the digits after it
        as `1/` and those digits, `⅟4` as `1/4`. Digits before it, attached or after one space, are the whole part of
        a mixed number, as `2½` and `2 ½`. A percent sign after it, attached or after a number gap, reads the percent word, as in `2½%` and `3½ %`. A unit
        or a word character after it keeps it as written, as the Fraction recognizer keeps `3/4 kg`, and so does a
        currency sign before its whole part, as in `£1½`."""
        units = unit_table(request)
        percent = request.data["percent"]
        for start, char in enumerate(text):
            if char == "⅟":
                end = start + 1
                while end < len(text) and text[end].isdigit():
                    end += 1
                if end == start + 1:
                    continue
                numerator, denominator = "1", fold_digits(text[start + 1:end])
            elif char in VULGAR_FRACTIONS:
                end = start + 1
                numerator, denominator = VULGAR_FRACTIONS[char]
            else:
                continue
            joined = end < len(text) and (is_word_char(text[end]) or text[end] in VULGAR_FRACTIONS)
            begin = start - 1 if start and text[start - 1] == " " else start
            digits = begin
            while digits and text[digits - 1].isdigit():
                digits -= 1
            if digits < begin and digits and unicodedata.category(text[digits - 1]) == "Sc":
                yield Span(digits - 1, end, Form.FRACTION,
                           FrozenMap({"whole": "", "numerator": numerator, "denominator": denominator, "sign": ""}),
                           recognizer=self.name, keep=True)
                continue
            if digits == begin or (digits and (is_word_char(text[digits - 1]) or text[digits - 1] in ",.:/-")):
                digits = begin = start
            if digits == start and start and (is_word_char(text[start - 1]) or text[start - 1] in "-+−"):
                continue
            trail = ""
            if not joined:
                for mark in (gap + sign for gap in number_gaps(request.data) for sign in percent["signs"]):
                    if text.startswith(mark, end) and is_bounded(text, digits, end + len(mark)):
                        end += len(mark)
                        trail = " " + percent["word"]
                        break
            yield Span(digits, end, Form.FRACTION,
                       FrozenMap({"whole": fold_digits(text[digits:begin].strip()), "numerator": numerator,
                                  "denominator": denominator, "sign": ""}),
                       recognizer=self.name, trail=trail,
                       keep=joined or (not trail and unit_after(text, end, units, number_gaps(request.data))))


def ordinal_suffix_fits(text: str, number: Number, mark: str, request: Request) -> bool:
    """`1st`, `22nd`, `113th`, `1,000th`: the mark is the suffix of the last two digits."""
    return ordinal_suffix(int(number.integer[-2:])) == mark


_DECADE_LEADS = frozenset({"the", "my", "your", "his", "her", "our", "their", "early", "mid", "late", "low", "high"})
"""The words right before a decade of two digits: `the 80s`, `in her 60s`, `the late 90s`, `highs in the mid 70s`."""
_DECADE_LINKS = frozenset({" and ", " or ", " to ", ", ", ", and ", ", or "})
"""What stands between two such decades: `the 50s and 60s`."""
_SECONDS_NOUNS = frozenset({"timer", "mark", "limit", "delay", "timeout", "countdown", "interval", "window",
                            "clip", "video", "ad", "break", "pause", "exposure", "cooldown", "rule", "plank", "hold",
                            "rest", "sprint"})
"""The words after a number of seconds, as in `the 30s timer` and `the 30s intervals`, in the singular."""
_WORD_BEFORE = re.compile("([A-Za-z]+)[- ]$")
_WORD_AFTER = re.compile("[- ]([a-z]+)")


@dataclass(frozen=True)
class Decade:
    """`1980s`, `1900s`, `2000s`, `'80s`: a decade, a year from 1000 to 2099 that ends in 0, or an apostrophe and its
    last two digits, with a plural `s`. Two digits alone, as in `the 80s` and `in her 60s`, need a word of
    `_DECADE_LEADS` before them, or another decade and "and", because `60s` is also sixty seconds."""
    name: str = "decade"
    form: Form = Form.YEAR

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._decades(text, request), text, request)

    def _decades(self, text: str, request: Request) -> Iterator[Span]:
        """A decade right after a currency sign, as in `$1980s`, and `1000s`, which is a count as often as a time, stay
        as written."""
        previous = None
        for match in re.finditer(request.data["patterns"]["decade"], fold_digits(text)):
            start, end = match.span()
            if match.group(4) and not self._is_decade(text, start, end, previous):
                continue
            if is_bounded(text, start, end) and one_digit_set(text[start:end]):
                previous = end
                digits = match.group(4) or match.group(3) or match.group(1) + match.group(2)
                if start and unicodedata.category(text[start - 1]) == "Sc":
                    start -= 1
                    keep = True
                else:
                    keep = digits == "1000"
                yield Span(start, end, Form.YEAR, FrozenMap({"digits": digits, "suffix": "s"}),
                           recognizer=self.name, keep=keep)

    @staticmethod
    def _is_decade(text: str, start: int, end: int, previous: int | None) -> bool:
        """Whether the two digits and `s` of text[start:end] are a decade and no seconds. *previous* is the end of the
        decade before them."""
        after = _WORD_AFTER.match(text, end)
        if after is not None and after.group(1).removesuffix("s") in _SECONDS_NOUNS:
            return False
        before = _WORD_BEFORE.search(text, max(start - 8, 0), start)
        return (before is not None and before.group(1).lower() in _DECADE_LEADS
                or previous is not None and text[previous:start] in _DECADE_LINKS)


@dataclass(frozen=True)
class Roman:
    """A Roman numeral after a noun of `roman_nouns`, a regnal title and a name, a name of `regnal_names`, or a given
    name and a surname.

    After a noun of `roman_nouns`, which names a series, as in `chapter IV`, `World War II` and `Super Bowl LVII`, the
    numeral reads as a cardinal, but a numeral of `roman_words` reads there only after a noun of `roman_letter_nouns`
    and when no word in lowercase follows it, so `Chapter XL.` reads and `type MX record` and `Class CL.` stay as
    written. After a regnal title and a capitalised name that only spaces, or a mark of `apposition_marks` before a name
    of `regnal_names`, part, as in `King Charles III`, where a single quote counts only when it opens a quote, after a
    name of `regnal_names`, as in `Henry VIII`, and, for II to IV, after exactly two words, a given name and a surname
    of the name files, as in `Hank Williams III`, it reads "the" and the ordinal, and the value is at most 30. Every
    other numeral stays as written, as in `Apollo XIII` and `Rocky II`. The word before the numeral reads it only when
    spaces alone part them. A numeral of one letter reads only after a regnal title and a name, and after a noun of
    `roman_nouns` that holds two words, as `World War I` does. So the pronoun in `the book I read` stays a pronoun, and
    `Malcolm X` stays as written. A word of `function_words` in any case, as the `The` that starts a sentence, reads no
    numeral."""
    name: str = "roman"
    form: Form = Form.ROMAN

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        from text2spoken.core.roman import value as roman_value, word_follows

        data = request.data
        titles = frozenset(data["regnal_titles"])
        regnal_names = frozenset(data["regnal_names"])
        apposition_marks = frozenset(data["apposition_marks"])
        given_names = _names("given_names.json")
        surnames = _names("surnames.json")
        nouns = frozenset(data["roman_nouns"])
        number_nouns = frozenset(data["roman_letter_nouns"])
        function_words = frozenset(data["function_words"])
        numeral_words = frozenset(data["roman_words"])
        letter_words = frozenset(data["letter_words"])
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in re.finditer("[IVXLCDM]+", text):
            start, end = match.span()
            numeral = match.group()
            value = roman_value(numeral)
            if value is None or not is_bounded(text, start, end) or not text.endswith(" ", 0, start):
                continue
            index = bisect_right(words, start, key=lambda word: word.end)
            before = clause_window(text, words, start, end, -1, limit=3, breaks=breaks)
            if not before or index < 1 or not text[words[index - 1].end:start].isspace() \
                    or before[-1].lower() in function_words or before[-1].lower() in titles:
                continue
            last = before[-1]
            gap = text[words[index - 2].end:words[index - 1].start] if len(before) >= 2 else ""
            mark = gap.strip()
            # A single quote is also the apostrophe of a possessive, as in `the princess' Charles I danced with`, so
            # it parts the title from the name only when it opens a quote and touches the name.
            apposition = mark in apposition_marks and last in regnal_names \
                and (mark not in ("'", "’") or gap.endswith(mark))
            regnal = len(before) >= 2 and before[-2] in titles and last[0].isupper() and (gap.isspace() or apposition)
            pair = " ".join(before[-2:]).lower()
            two_words = len(before) >= 2 and pair in nouns
            noun = pair if two_words else last.lower()
            if regnal:
                role = "ordinal" if value <= 30 else None
            elif len(numeral) == 1 and not (two_words and numeral in "IVX") or last.upper() in letter_words:
                role = None
            elif noun in nouns:
                role = None if numeral in numeral_words and (noun not in number_nouns or word_follows(text, end)) \
                    else "cardinal"
            elif not last[0].isupper() or value > 30:
                role = None
            elif last in regnal_names:
                role = "ordinal"
            elif 2 <= value <= 4 and len(before) >= 2 and before[-2] in given_names and last.upper() in surnames \
                    and (len(before) == 2 or not before[0][0].isupper() or before[0].lower() in function_words):
                role = "ordinal"
            else:
                role = None
            if role is not None:
                yield Span(start, end, Form.ROMAN, FrozenMap({"value": value, "role": role}),
                           recognizer=self.name)


_DAY_ALONE = "en_day_alone"
"""The key of `Request.memo` that holds the starts of the days of a `DayRange` that read with no month."""

_OPENS_RANGE = "en_clock_opens_range"
"""The key of `Request.memo` that holds the starts of the first times of a `ClockRange`."""

_RATIOS = "en_ratios"
"""The key of `Request.memo` that holds the word between the two numbers of each ratio of `Ratio`, by its start."""

_LABELS = "en_labels"
"""The key of `Request.memo` that holds the starts of the numbers that `LabelNumber` finds."""

_COMPOUNDS = "en_compounds"
"""The key of `Request.memo` that holds the starts of the two measures of `a 7 lb 3 oz baby` and `a 3 ft by 5 ft rug`."""

_SCORES = "en_scores"
"""The key of `Request.memo` that holds the starts of the scores that `Score` finds."""
_STREET, _DIRECTION, _POINT_OF_WIND, _SAINT_KEY = "street ", "direction ", "wind ", "saint "
"""What opens the key of an abbreviation that `Street` and `WindPoint` find, because `St.` is a street or a saint and
`Dr.` a drive or a doctor: "street St" and "saint St."."""


def _trim_stop(text: str, end: int) -> int:
    """The end of a date with no full stop that ends the sentence: the stop of `5 Jan.` stays in the text at its end
    and before a capital, and belongs to the abbreviation before a word in lowercase, as in `5 Jan. at noon`."""
    if text[end - 1] == "." and not re.match(" [a-z]", text[end:end + 2]):
        return end - 1
    return end


def _word_ahead(text: str, start: int) -> str:
    """The word right before text[start:], in lowercase, or ""."""
    match = _WORD_BEFORE.search(text, max(start - 16, 0), start)
    return match.group(1).lower() if match is not None else ""


def _counts(text: str, end: int, request: Request) -> bool:
    """Whether the number that ends at *end* counts what follows it: a percent sign, a unit or a word in lowercase that
    is not in `function_words`, as in `10-15 students`."""
    word = re.match(" ([a-z]+)", text[end:end + 24])
    return (re.match(" ?[%°]", text[end:end + 2]) is not None
            or word is not None and word.group(1) not in request.data["function_words"]
            or bool(unit_after(text, end, unit_table(request), number_gaps(request.data))))


def _counts_in_month(text: str, start: int, end: int, request: Request) -> bool:
    """Whether the number after the month of text[start:end] is a count and no day: `In Dec. 12 people were killed`, for
    a day takes "on", and `Jan 3 years ago`."""
    word = re.match(" ([a-z]+)", text[end:end + 24])
    return (re.match(" [a-z]+ ago", text[end:end + 24]) is not None
            or _counts(text, end, request) and (word is None or _word_ahead(text, start) == "in"
                                             or word.group(1) in request.data["count_nouns"]
                                             or word.group(1) in unit_table(request)))


def _month_number(name: str, data: FrozenMap) -> int | None:
    """The month that a full name with a capital or an abbreviation names."""
    if name in data["months"]:
        return data["months"].index(name) + 1
    return data["month_abbreviations"].get(name.rstrip("."))


_ARTICLE = "en_date_article"
"""The key of `Request.memo` that holds the starts of the date spans that the word "the" stands right before."""


def mark_article(span: Span, text: str, request: Request) -> Span:
    """The date span, marked in `Request.memo` under `_ARTICLE` when the word "the" stands before it with whitespace
    alone between the two. Punctuation between them, as in `the. 3rd of May` or `"the" 3rd of May`, means that the
    word is no article of the date. The span keeps its bounds, so a lexicon entry for "the" and a hint at the offset
    of the date find the date as they do with no article."""
    gap = span.start
    while gap and text[gap - 1].isspace():
        gap -= 1
    article = gap - 3
    if gap < span.start and article >= 0 and text[article:gap].lower() == "the" \
            and not (article and is_word_char(text[article - 1])):
        request.memo.setdefault(_ARTICLE, set()).add(span.start)
    return span


@dataclass(frozen=True)
class EnglishDateNumeric(DateNumeric):
    """The shared numeric date, with the article before it marked (`mark_article`)."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return (mark_article(span, text, request) for span in super().find(text, tokens, request))


@dataclass(frozen=True)
class DateNamed:
    """`March 12, 2024`, `12th of March 2024`, `March 2024` and `Jan. 5`: a date with a month name, or with an
    abbreviation of `month_abbreviations`, which CLDR 49 en and en-GB write."""
    name: str = "date_named"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        patterns = request.data["patterns"]
        symbols = request.data["symbols"]
        folded = fold_digits(text)
        for key, order in (("date_month_day", "MDY"), ("date_day_month", "DMY"), ("date_month_year", "MY")):
            for match in re.finditer(patterns[key], folded):
                start, end = match.start(), _trim_stop(text, match.end())
                if (not is_bounded(text, start, end) or (start and text[start - 1] in symbols)
                        or not one_digit_set(text[start:end])):
                    continue
                if order == "MY":
                    month_name, day, year = match.group(1), None, match.group(2)
                elif order == "MDY":
                    month_name, day, year = match.group(1), match.group(2), match.group(3)
                else:
                    day, month_name, year = match.group(1), match.group(2), match.group(3)
                written_day = match.group()[match.start(1 if order == "DMY" else 2) - start:]
                if day is not None and written_day[len(day):len(day) + 2] in ("st", "nd", "rd", "th") \
                        and written_day[len(day):len(day) + 2] != ordinal_suffix(int(day)):
                    continue
                month = _month_number(month_name, request.data)
                if month is None:
                    if day is None or year is None:
                        continue
                    month = _month_number(month_name.capitalize(), request.data)
                year_value = int(year) if year is not None else None
                if day is not None and not is_valid(year_value, month, int(day)):
                    continue
                if order == "MDY" and year is None and month_name not in request.data["months"] \
                        and month_name.rstrip(".") in request.data["month_abbreviations"] \
                        and _counts_in_month(text, start, end, request):
                    continue
                yield mark_article(Span(start, end, Form.DATE,
                                        FrozenMap({"year": year_value, "month": month,
                                                   "day": int(day) if day else None,
                                                   "written_order": "DMY" if order == "DMY" else "MDY",
                                                   "month_written": "name", "era": ""}),
                                        recognizer=self.name), text, request)


@dataclass(frozen=True)
class DayRange:
    """`January 5-7`, `Jan 5–7, 2027` and `5-7 January 2027`: two days of one month that a range mark joins, the lower
    one first. Two numbers that count what follows them, as in `In June 10-15 students visited` and `March 10-15%`, and
    the hours of `March 5-7 PM` are no days. Each day is a date span, and the one with no month beside it reads alone (`_DAY_ALONE`)."""
    name: str = "day_range"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for key, order in (("days_month_first", "MDY"), ("days_day_first", "DMY")):
            names, first, mark, last = (1, 2, 3, 4) if order == "MDY" else (4, 1, 2, 3)
            for match in re.finditer(data["patterns"][key], fold_digits(text)):
                start, end = match.start(), _trim_stop(text, match.end())
                month = _month_number(match.group(names), data)
                low, high = int(match.group(first)), int(match.group(last))
                year = int(match.group(5)) if match.group(5) else None
                if (month is None or not is_bounded(text, start, end) or not one_digit_set(text[start:end])
                        or (start and text[start - 1] in data["symbols"]) or not 0 < low < high
                        or not is_valid(year, month, high)):
                    continue
                if order == "MDY" and year is None and (
                        _counts_in_month(text, start, end, request)
                        or _word_ahead(text, start) != "the" and re.match(" [a-z]+s\\b", text[end:end + 24])
                        and _counts(text, end, request)
                        or _period_after(text, end, data["day_periods"]) is not None):
                    continue
                alone = start if order == "DMY" else match.start(last)
                request.memo.setdefault(_DAY_ALONE, set()).add(alone)
                shared = {"month": month, "written_order": order, "month_written": "name", "era": ""}
                yield mark_article(Span(start, match.start(last), Form.DATE,
                                        FrozenMap({**shared, "year": None, "day": low}),
                                        trail=f" {data['range_word']} ", recognizer=self.name), text, request)
                yield Span(match.start(last), end, Form.DATE, FrozenMap({**shared, "year": year, "day": high}),
                           recognizer=self.name)


_CLOCK_RANGE = re.compile("(1[0-2]|[1-9])(?::([0-5][0-9]))?[-–](1[0-2]|[1-9])(?::([0-5][0-9]))?")


@dataclass(frozen=True)
class ClockRange:
    """`2-4 PM` and `10:30-11:30 AM`: two times that a range mark joins, with one day period after the second time that
    belongs to both. The first time reads with no "o'clock" (`_OPENS_RANGE`). `9am-5`, which writes the period after
    the first time only, stays as written, and so does `March 5-7 PM`, whose numbers are days or hours."""
    name: str = "clock_range"
    form: Form = Form.TIME

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        months = frozenset((*request.data["months"], *request.data["month_abbreviations"]))
        for match in _CLOCK_RANGE.finditer(text):
            start, end = match.span()
            written = _period_after(text, end, request.data["day_periods"])
            if written is None or start and (is_word_char(text[start - 1]) or text[start - 1] in ".,:/-–$£€#") \
                    or _word_ahead(text, start).capitalize() in months:
                continue
            period, stop = written
            following = next_visible(text, stop)
            ends = text[stop - 1] == "." and (following == "" or following.isupper())
            request.memo.setdefault(_OPENS_RANGE, set()).add(start)
            yield Span(start, match.start(3), Form.TIME, _time_fields(match.group(1), match.group(2), None),
                       trail=f" {request.data['range_word']} ", recognizer=self.name)
            yield Span(match.start(3), stop, Form.TIME, _time_fields(match.group(3), match.group(4), period),
                       trail="." if ends else "", recognizer=self.name)


def _time_fields(hour: str, minute: str | None, period: str | None) -> FrozenMap:
    return FrozenMap({"hour": int(hour), "minute": int(minute or 0), "second": None, "period": period})


_DAY_THEN_DATE = re.compile(f"(?:{_FULL_MONTHS}|{_SHORT_MONTHS})[.]? [0-9][0-9]?"
                            f"|[0-9][0-9]?{_ORDINAL_MARK}? (?:{_FULL_MONTHS}|{_SHORT_MONTHS})|[0-9][0-9]?/[0-9][0-9]?")
_DAY_THEN_CLOCK = re.compile("[0-9][0-9]?(?:[:.][0-9][0-9])?")
_AFTER_DAY = re.compile("[.]?,? ")


@dataclass(frozen=True)
class Weekday:
    """`Tue, Dec 29`, `Fri 9am`, `on Mon` and `Mon-Fri`: a day of the `weekdays` table with evidence that it is a day.

    `Sat` and `Sun` are words too, and so are the names `Mon` and `Fri`. A date after the day is evidence, and so is
    a clock time with a day period, right after it or after "at"; `Sat at` and `Wed at` also start a sentence with a
    verb, so for them and `Sun` "at" is none. A word of `weekday_words` before the day is evidence unless a word with
    a capital follows, as in `on Mon Repos`, or the day is `Sun`, which is a star, a newspaper and a company. Two
    days that a range mark joins read the range word."""
    name: str = "weekday"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._days(text, tokens, request), text, request)

    def _days(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        marks = data["range_marks"]
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        days = [match for match in re.finditer("[MTWFS][a-z]+", text)
                if match.group() in data["weekdays"] and is_bounded(text, *match.span())]
        starts = {day.start() for day in days}
        ends = {day.end() for day in days}
        for day in days:
            start, end = day.span()
            dated = self._dated(text, end, day.group() in ("Sat", "Sun", "Wed"), data)
            joined = any(text.startswith(mark, end) and end + len(mark) in starts
                         or text.endswith(mark, 0, start) and start - len(mark) in ends for mark in marks)
            before = clause_window(text, words, start, end, -1, limit=1, breaks=breaks)
            named = (bool(before) and before[0].lower() in data["weekday_words"] and day.group() != "Sun"
                     and text[start - 1] == " " and not re.match("[.]? [A-Z]", text[end:end + 3]))
            if not (dated or joined or named) or day.group() == "Sun" and before and before[0].lower() == "the":
                continue
            if text[end:end + 1] == "." and (dated or re.match("[.],? [a-z0-9]", text[end:end + 4])):
                end += 1
            yield Span(start, end, Form.ABBREVIATION, FrozenMap({"key": day.group()}), recognizer=self.name)

    @staticmethod
    def _dated(text: str, end: int, verb: bool, data: FrozenMap) -> bool:
        gap = _AFTER_DAY.match(text, end)
        if gap is None:
            return False
        date = _DAY_THEN_DATE.match(text, gap.end())
        if date is not None and is_bounded(text, gap.end(), date.end()):
            return True
        at = gap.end() + (3 if text.startswith("at ", gap.end()) and not verb else 0)
        clock = _DAY_THEN_CLOCK.match(text, at)
        return clock is not None and _period_after(text, clock.end(), data["day_periods"]) is not None


@dataclass(frozen=True)
class NameSuffix:
    """`Robert Downey Jr.` and `John Smith, Sr.`: a suffix of the `name_suffixes` table after a word with a capital and
    a lowercase letter. `Sr.` before such a word stays as written, because it also abbreviates Sister and Señor. The
    full stop of the suffix also ends the sentence at the end of the text and before a word of `function_words` with a
    capital, as in `He met John Jr. The two spoke.`; before any other word, as in `King Jr. Day`, it does not."""
    name: str = "name_suffix"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for match in re.finditer("[JS]r[.]?", text):
            key, start, end = match.group(), match.start(), match.end()
            gap = next((mark for mark in (", ", " ") if text.endswith(mark, 0, start)), "")
            if not gap or key not in data["name_suffixes"] or not is_bounded(text, start, end):
                continue
            stop = begin = start - len(gap)
            while begin and (text[begin - 1].isalpha() or text[begin - 1] in "'’-"):
                begin -= 1
            name = text[begin:stop]
            if not name[:1].isupper() or name.isupper():
                continue
            follower = re.match(" [A-Z][a-z]*", text[end:])
            word = follower.group().strip() if follower else ""
            if key == "Sr." and len(word) > 1 and word.lower() not in data["function_words"]:
                continue
            ends = key.endswith(".") and (not text[end:].strip() or word.lower() in data["function_words"])
            yield Span(start, end, Form.ABBREVIATION, FrozenMap({"key": key}), trail="." if ends else "",
                       recognizer=self.name)


_RATE = re.compile("[$£€][0-9][0-9,]{0,15}(?:[.][0-9]{1,4})?(?:[-–][0-9][0-9,]{0,15}(?:[.][0-9]{1,4})?)?(?:[kKMBT]|bn|m)?"
                   "(/)([a-z]+)")


@dataclass(frozen=True)
class YearSpan:
    """`From 1939 to 1945` and `between 1914 and 1918`: two years after a word of `year_openers`, the lower one first and
    from 1100 to 2099, with its link between them. A lowercase word after them that is not in `function_words`
    names a count, as in `from 1500 to 2000 people`, and so does a unit or a sign."""
    name: str = "year_span"
    form: Form = Form.YEAR

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in _TWO_YEARS.finditer(text):
            opener, low, link, high = match.groups()
            start, end = match.span()
            after = clause_window(text, words, start, end, 1, limit=1, breaks=breaks)
            if (data["year_openers"].get(opener.lower()) == link and 1100 <= int(low) < int(high) <= 2099
                    and is_bounded(text, start, end) and not re.match(" ?[%°$£€×*/+-]|[.,:–][0-9]", text[end:end + 2])
                    and not (after and (after[0].islower() and after[0] not in data["function_words"]
                                        or after[0] in unit_table(request)))):
                for group in (2, 4):
                    yield Span(*match.span(group), Form.YEAR, FrozenMap({"digits": match.group(group)}),
                               recognizer=self.name)


_TWO_YEARS = re.compile("([Ff]rom|[Bb]etween) ([0-9]{4}) (to|and) ([0-9]{4})")
_DAY_AND_MONTH = re.compile("([0-9][0-9]?)/([0-9][0-9]?)")


@dataclass(frozen=True)
class DayMonth:
    """`on 12/25`, `due 1/15` and, in `en-GB`, `on 25/12`: a day and a month right after a word of `date_leads`, in the
    order of `date_order`. One of the two numbers has two digits, so `on 1/2` stays a fraction, and so does a pair
    before "of", a plural count or a word of `scale_nouns`, as in `on 9/10 days`, `on 1/10 scale models` and `on 1/10 the power`."""
    name: str = "day_month"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        order = request.params.date_order
        if order not in ("MDY", "DMY"):
            return
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in _DAY_AND_MONTH.finditer(text):
            start, end = match.span()
            month, day = map(int, match.groups() if order == "MDY" else match.groups()[::-1])
            before = clause_window(text, words, start, end, -1, limit=1, breaks=breaks)
            after = clause_window(text, words, start, end, 1, limit=1, breaks=breaks)
            if (before and before[0].lower() in request.data["date_leads"] and max(map(len, match.groups())) == 2
                    and is_bounded(text, start, end) and text[start - 1] == " " and is_valid(None, month, day)
                    and not re.match("[-–/%°]|[.,:][0-9]", text[end:end + 2])
                    and not (after and (after[0] == "of" or after[0].islower() and after[0].endswith("s")
                                        and after[0] not in request.data["function_words"]
                                        or after[0] in request.data["scale_nouns"]
                                        or match.group(1) == "1" and after[0] in ("the", "its", "his", "her", "their", "our")
                                        or after[0] in request.data["count_nouns"]))):
                yield Span(start, end, Form.DATE,
                           FrozenMap({"year": None, "month": month, "day": day, "written_order": order,
                                      "month_written": "digits", "era": ""}), recognizer=self.name)


@dataclass(frozen=True)
class EnglishAbbreviation(Abbreviation):
    """The shared abbreviations; `w/` and `w/o` read only before a space, so `w/e` and `w/out` stay as written, and so do the generation
    and the revision of `Gen. Z`, `3rd Gen. Camaro` and `Rev. B`. A slash
    between an amount of money and a word of `rate_words`, as in `$19.99/month`, reads "per" and the word."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        yield from super().find(text, tokens, request)
        words = request.data["rate_words"]
        for match in _RATE.finditer(text):
            slash = match.start(1)
            if match.group(2) in words and is_bounded(text, slash + 1, match.end()) \
                    and text[match.end():match.end() + 1] != "/":
                stop = match.end() + (match.group(2) in request.data["rate_names"]
                                      and re.match("[.] [a-z]", text[match.end():match.end() + 3]) is not None)
                yield Span(slash, stop, Form.ABBREVIATION, FrozenMap({"key": "/" + match.group(2)}),
                           recognizer=self.name)

    def refuses(self, text: str, position: int, table: str, data) -> bool:
        if table == "titles" and re.match("Lt[.] (?:Blue|Brown|Gray|Green|Grey|Pink|Red|Yellow)", text[position:position + 10]):
            return True
        if table == "titles" and text.startswith(("Gen. ", "Rev. "), position):
            after = text[position + 5:position + 8]
            letter = after[:1].isupper() and not after[1:2].isalpha() and after[1:2] != "." and not after[2:].isupper()
            return letter or re.search("[0-9](?:st|nd|rd|th) $|(?:first|second|third|[a-z]th) $",
                                       text[max(position - 7, 0):position]) is not None
        written = re.match("w/o?", text[position:position + 3])
        return written is not None and text[position + written.end():position + written.end() + 1] != " "


@dataclass(frozen=True)
class EnglishMoney(Money):
    """The shared amounts. The capital letters `K`, `M`, `B` and `T` scale an amount only when they touch the number,
    as in `$2.3B`, because `$20 T-shirt` and `$5 B&B` write a word of their own after the space."""

    def _sides(self, text: str, number: Number, symbol: str, scales: Sequence[str],
               request: Request) -> Iterator[tuple[tuple[int, int, str, str], str, str]]:
        if text[number.end:number.end + 1].isspace():
            scales = [scale for scale in scales if not scale.isupper()]
        return super()._sides(text, number, symbol, scales, request)


_DURATION = re.compile("([0-9][0-9]?[0-9]?) ?(?:hrs|hr|h)[.]?( ?)([0-9][0-9]?) ?(?:mins|min|m)"
                       "(?:( ?)([0-9][0-9]?) ?(?:secs|sec|s))?")
_MINUTES_AND_SECONDS = re.compile("([0-9][0-9]?[0-9]?) ?(?:mins|min|m)( ?)([0-9][0-9]?) ?(?:secs|sec|s)")
_SECONDS = re.compile("([0-9][0-9]?[0-9]?)(?:[.]([0-9][0-9]?[0-9]?))? s")
_HOUR_AND_MINUTES = re.compile("([0-9][0-9]?[0-9]?)h()([0-5][0-9])")
_LETTERS_AFTER = re.compile("(?:,| and| or|, and) [0-9]+ [a-fijkn-rt-z]")
_LETTERS_BEFORE = re.compile("[0-9] [a-fijkn-rt-z](?:,| and| or|, and) $")
"""Counts of letters beside `4 s`, as in `4 s and 4 i`. The letters of the units g, h, l, m and s are none."""


@dataclass(frozen=True)
class Duration:
    """`1h 30m`, `2h30`, `1 h 20 min`, `1h 15m 30s` and `9 min 20 s`: hours, minutes and seconds in one duration, each part a
    measure, and `9.58 s` and `45 s`, seconds after a space; `45s` can be a plural. `at 9h20` is a clock
    time of another language, and the `4 s and 4 i` of a word are letters, so they stay as written. `m` is minutes there, because an hour comes before it or a second after it; `30m` alone reads as metres
    (`Measure`)."""
    name: str = "duration"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        folded = fold_digits(text)
        for match in _SECONDS.finditer(folded):
            start, end = match.span()
            if is_bounded(text, start, end) and one_digit_set(text[start:end]) \
                    and not (start and text[start - 1] in ".,:/-–$£€'’") \
                    and not ((letters := _LETTERS_AFTER.match(text, end)) and is_bounded(text, start, letters.end())) \
                    and _LETTERS_BEFORE.search(text, max(start - 9, 0), start) is None \
                    and not (end - start == 3 and re.search("(?:has|have|had|[a-z][A-Z][a-z]+) $", text[max(start - 14, 0):start])):
                yield Span(start, end, Form.MEASURE,
                           FrozenMap({"amount": FrozenMap({**_whole(match.group(1)), "fraction": match.group(2) or ""}),
                                      "relation": "", "unit": "sec"}), recognizer=self.name)
        for pattern, units in ((_DURATION, ("h", "min", "sec")), (_MINUTES_AND_SECONDS, ("min", "sec")),
                               (_HOUR_AND_MINUTES, ("h", "min"))):
            for match in pattern.finditer(folded):
                start, end = match.span()
                if not is_bounded(text, start, end) or not one_digit_set(text[start:end]) \
                        or start and text[start - 1] in ".,:/-–$£€" \
                        or units[0] == "h" and _word_ahead(text, start) in ("at", "until", "till", "since", "from", "to") \
                        or units[0] == "min" and int(match.group(1)) >= 60:  # the metres of `400 m 90 s`
                    continue
                numbers = [index for index in range(1, pattern.groups + 1, 2) if match.group(index)]
                for unit, index in zip(units, numbers):
                    last = index == numbers[-1]
                    dotted = re.match("[.] [a-z]", text[end:end + 3]) is not None
                    stop = end + dotted if last else match.start(index + 2)
                    yield Span(match.start(index), stop, Form.MEASURE,
                               FrozenMap({"amount": _whole(match.group(index)), "relation": "", "unit": unit}),
                               trail="" if last else " ", recognizer=self.name)


_COLON_DURATION = re.compile("([0-9][0-9]?):([0-5][0-9]):([0-5][0-9])")
_PLANNED = frozenset({"scheduled", "set", "planned", "slated", "due"})
"""The words that show a clock time after "for", as in `scheduled for 10:15:30`."""


@dataclass(frozen=True)
class ColonDuration:
    """`It took 1:23:45` and `finished in 1:23:45`: hours, minutes and seconds that a word of the sentence shows to be a
    duration, each part a measure, "one hour twenty-three minutes forty-five seconds". A part that is zero says
    nothing. The evidence is a word of `span_words` right before the number, because a clock time never follows "in" or
    "for"; a word of `duration_words` or `record_words` near it; "time of"; or a word of `possessives` with "time", as in
    `His time was 2:05:09`. After a word of `time_words`, as in `The track starts at 1:23:45`, it is a clock time, and
    with no evidence, as in `The time was 1:23:45`, it stays as written. A word of `words_after_duration` is none before
    the number, as in `The train left 10:15:30`."""
    name: str = "colon_duration"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        long_words = frozenset((*data["duration_words"], *data["record_words"]))
        for match in _COLON_DURATION.finditer(text):
            start, end = match.span()
            if not _alone(text, start, end):
                continue
            before = [word.lower() for word in clause_window(text, words, start, end, -1, limit=4, breaks=breaks)]
            before = [word for word in before if word not in data["words_after_duration"]]
            after = [word.lower() for word in clause_window(text, words, start, end, 1, limit=2, breaks=breaks)]
            last = before[-1] if before else ""
            zone = re.match(" ?(?:[A-Z]{2,4}|[ap][.]?m)", text[end:end + 5])
            if last in data["time_words"] or zone or not _PLANNED.isdisjoint(before) or not (
                    last in data["span_words"] or before[-2:] == ["time", "of"]
                    or "time" in before and any(word in data["possessives"] for word in before)
                    or any(word in long_words for word in (*before, *after))):
                continue
            parts = [(match.start(index), unit, match.group(index))
                     for index, unit in ((1, "h"), (2, "min"), (3, "sec")) if match.group(index).strip("0")]
            for index, (_, unit, digits) in enumerate(parts):
                final = index == len(parts) - 1
                yield Span(parts[index][0] if index else start, end if final else parts[index + 1][0], Form.MEASURE,
                           FrozenMap({"amount": _whole(digits), "relation": "", "unit": unit}),
                           trail="" if final else " ", recognizer=self.name)


def _alone(text: str, start: int, end: int) -> bool:
    """Whether text[start:end] is a whole number form: no word character, mark of a number or sign touches it."""
    return (is_bounded(text, start, end) and not (start and text[start - 1] in ".,:/-–−+#$£€'’")
            and not re.match("[-–:.,/][0-9]|[%°]", text[end:end + 2]))


def _whole(digits: str) -> FrozenMap:
    """The amount record of an integer."""
    return FrozenMap({"integer": digits.lstrip("0") or "0", "fraction": "", "sign": "", "prefix": "", "suffix": "",
                      "script": "Latn"})


_HEIGHT = re.compile("([1-9])['’′] ?([0-9]|1[01])(?:[\"”″]|''|’’)")
_FEET_AND_INCHES = re.compile("([1-9][0-9]?) ?ft[.]? ([0-9]|1[01]) ?in")
_AFTER_INCHES = re.compile("[.]? (?:tall|long|wide|high|deep|thick|by|x|and|or|but|with|for|so|now)")
"""The words after `5 ft 10 in` that show the inch. Before any other word, "in" is also the preposition."""


def _in_has_two_readings(text: str, end: int, request: Request) -> bool:
    """Whether `in` before text[end:] is open between the inch and the preposition after `5 ft 10 in`, so the units
    stay as written and the numbers read alone: a dotted `in.` before a word in lowercase, as in
    `He is 5 ft. 10 in. tall.`, and `high` or `long` before another word that is no function word, as in
    `in high school` and `in high heels`. At the end of the sentence, and before any other word, `in` is the inch."""
    rest = text[end:end + 24]
    if re.match(r"\. [a-z]", rest):
        return True
    follower = re.match(r" (?:high|long) ([a-z]+)", rest)
    return follower is not None and follower.group(1) not in request.data["function_words"]


@dataclass(frozen=True)
class Height:
    """`6'2"` and `5 ft 10 in`: feet and inches. The marks need the second one, because `6'2` alone is also a time or an
    angle. Near a word of `angle_words`, as in `The angle is 6′2″`, the marks are minutes and seconds of arc, so they
    stay as written. `in` is the inch only here, where feet come before it, and
    the preposition before a word that `_AFTER_INCHES` lacks, as in `He was 5 ft 2 in 2019` and `She is 5 ft 2 in heels`.
    Where `in` is open between the inch and the preposition (`_in_has_two_readings`), as in `in high school` and
    `5 ft. 10 in. tall.`, the units stay as written and the numbers read alone."""
    name: str = "height"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        angles = frozenset(request.data["angle_words"])
        for pattern, relation in ((_HEIGHT, "height"), (_FEET_AND_INCHES, "feet_and_inches")):
            for match in pattern.finditer(text):
                start, end = match.span()
                near = (*clause_window(text, words, start, end, -1, limit=4, breaks=breaks),
                        *clause_window(text, words, start, end, 1, limit=2, breaks=breaks))
                if relation == "feet_and_inches" and text[end:end + 1] == " " \
                        and _AFTER_INCHES.match(text, end) is None:
                    continue
                angle = relation == "height" and any(word.lower() in angles for word in near)
                if not (is_bounded(text, start, end) and not (start and text[start - 1] in ".,:/-–")):
                    continue
                span = Span(start, end, Form.MEASURE,
                            FrozenMap({"amount": (_whole(match.group(1)), _whole(match.group(2))),
                                       "relation": relation, "unit": "ft"}), recognizer=self.name, keep=angle)
                if relation == "feet_and_inches" and _in_has_two_readings(text, end, request):
                    feet_start = text.index("ft", start, end)
                    if text[feet_start - 1] == " " and text[end - 3] == " ":
                        # The units stay as written, so that no other recognizer reads them, and the numbers read
                        # alone. A unit that touches its number, as in `6ft`, keeps the whole span: no recognizer
                        # reads that number alone.
                        feet_end = feet_start + 2 + (text[feet_start + 2:feet_start + 3] == ".")
                        inch_end = end + (text[end:end + 1] == ".")
                        yield replace(span, start=feet_start, end=feet_end, keep=True)
                        yield replace(span, start=end - 2, end=inch_end, keep=True)
                        continue
                yield span


_TWO_MEASURES = re.compile("([Aa]n?|[Tt]he|[Tt]his|[Hh]er|[Hh]is) ([0-9]+) ?(?:ft|lbs|lb)[.]?(?: by| x)? ([0-9]+) ?(?:ft|oz)[.]? ([a-z]+)")


@dataclass(frozen=True)
class EnglishMeasure(Measure):
    """The shared measures. The full stop of an abbreviated unit before a word in lowercase belongs to the unit, as in
    `2 tbsp. of oil` and `4 hrs. ago`; any other full stop ends the sentence and stays. `ft` before a word with a
    capital stays as written, because it also names "featuring" in a music credit, as in `Maroon 5 ft. Cardi B`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        everyday = request.data["extra_units"]
        for match in _TWO_MEASURES.finditer(text):
            if match.group(4) not in request.data["function_words"] and match.group(4) not in _NO_NOUNS:
                request.memo.setdefault(_COMPOUNDS, set()).update((match.start(2), match.start(3)))
        for span in super().find(text, tokens, request):
            unit, rest = span.fields["unit"], text[span.end:span.end + 9]
            if unit == "ft" and re.match("[.]? (?:[A-Z]|[a-z]+[.][a-z])", rest) \
                    or unit == "min" and re.match(",? (?:and |/ ?)?[0-9]+ max", text[span.end:span.end + 16]):
                continue
            dotted = unit in everyday and unit.isascii() and re.match("[.] (?:[a-z]|[0-9]+ (?:oz|min|sec))", rest)
            yield replace(span, end=span.end + 1) if dotted else span


_FRACTION_AND_GAP = re.compile("(?:([0-9][0-9]?[0-9]?)[ -])?([0-9][0-9]?)/([0-9][0-9]?)[ -]?")
_VULGAR_AND_GAP = re.compile("(?:([0-9][0-9]?[0-9]?) ?)?([¼½¾⅓⅔⅛⅜⅝⅞]) ?")


@dataclass(frozen=True)
class FractionMeasure:
    """`2 1/2 lbs`, `¾ tsp` and `1½ mi`: a fraction before a unit of `fraction_units`, the units that recipes and
    distances write so. The unit is plural after a mixed number, "two and a half pounds", and singular after a
    fraction alone, "three-quarters teaspoon", as `1/2 cup` reads "one-half cup", and between "a" and a noun, as in
    `a 1 1/2 mi hike`. A whole part with a leading zero, as
    in `01 1/2 lbs`, stays as written, as in the shared recognizer."""
    name: str = "fraction_measure"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        units = sorted(request.data["fraction_units"], key=len, reverse=True)
        for pattern in (_FRACTION_AND_GAP, _VULGAR_AND_GAP):
            for match in pattern.finditer(text):
                whole = match.group(1) or ""
                top, bottom = VULGAR_FRACTIONS[match.group(2)] if pattern is _VULGAR_AND_GAP else match.group(2, 3)
                start = match.start()
                if (start and (is_word_char(text[start - 1]) or text[start - 1] in "$£€¥.,:/-–+−")
                        or not proper_fraction(int(top), int(bottom))):
                    continue
                unit = next((unit for unit in units if text.startswith(unit, match.end())
                             and is_bounded(text, match.end(), match.end() + len(unit))), None)
                if unit is None:
                    continue
                end = match.end() + len(unit)
                end += bool(re.match("[.] [a-z]", text[end:end + 3]))
                compound = _word_ahead(text, start) in ("a", "an") and re.match(" [a-z]", text[end:end + 2]) \
                    and _counts(text, end, request)
                name = request.data["extra_units"][unit]["names"]["other" if whole and not compound else "one"]
                yield Span(start, end, Form.FRACTION,
                           FrozenMap({"whole": whole, "numerator": top, "denominator": bottom, "sign": ""}),
                           recognizer=self.name, trail=name.replace("{0}", ""), keep=whole.startswith("0"))


_ZERO_HOUR = re.compile("0[1-9]:[0-5][0-9]")
_SET_FOR = re.compile("(?:scheduled|set|planned|slated|due) for $")
_TWO_CLOCKS = re.compile("([01]?[0-9]|2[0-3]):([0-5][0-9])[-–]([01]?[0-9]|2[0-3]):([0-5][0-9])")


@dataclass(frozen=True)
class BareClock:
    """`09:20` and `9:20-10:45`: a colon time that its own shape gives away, a zero before the hour, or two times that a
    range mark joins, the earlier one first. A ratio and a verse, `16:9` and `3:16`, write neither. Near a word of
    `duration_words`, as in `The lap took 05:12`, the two numbers are minutes and seconds, so they stay as written, and
    so do the two numbers near a word of `ratio_words`, as in `The ratio is 09:20`, the verses of `John 3:16-4:10`,
    and a number that can be minutes and seconds after "for", as in `Microwave for 02:00`, or in brackets."""
    name: str = "bare_clock"
    form: Form = Form.TIME

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        stops = frozenset((*request.data["duration_words"], *request.data["ratio_words"]))
        books = frozenset(request.data["verse_books"])

        def free(start: int, end: int) -> bool:
            near = (*clause_window(text, words, start, end, -1, limit=3, breaks=breaks),
                    *clause_window(text, words, start, end, 1, limit=1, breaks=breaks))
            return (is_bounded(text, start, end) and not any(word.lower() in stops for word in near)
                    and _word_ahead(text, start).capitalize() not in books
                    and not (start and text[start - 1] in ".,:/-–+−")
                    and not re.match("[-–:.,/][0-9]", text[end:end + 2]))

        for match in _TWO_CLOCKS.finditer(text):
            first, second = (tuple(map(int, match.group(*pair))) for pair in ((1, 2), (3, 4)))
            if first < second and free(*match.span()):
                yield Span(match.start(), match.start(3), Form.TIME, _time_fields(*match.group(1, 2), None),
                           trail=f" {request.data['range_word']} ", recognizer=self.name)
                yield Span(match.start(3), match.end(), Form.TIME, _time_fields(*match.group(3, 4), None),
                           recognizer=self.name)
        for match in _ZERO_HOUR.finditer(text):
            lead = _word_ahead(text, match.start())
            if free(*match.span()) and lead not in ("in", "of") \
                    and (lead != "for" or _SET_FOR.search(text, max(match.start() - 16, 0), match.start())) \
                    and text[max(match.start() - 1, 0)] != "(":
                yield Span(*match.span(), Form.TIME, _time_fields(match.group()[:2], match.group()[3:], None),
                           recognizer=self.name)


_SET_AFTER = re.compile(",? (?:and )?[0-9]{1,2}[-–][0-9]")
_SET_BEFORE = re.compile("[0-9][-–][0-9]{1,2},? (?:and )?$")
"""Another score beside a score, as the sets of a match write them."""


@dataclass(frozen=True)
class Score:
    """`won 3-1` and `The score is 2-2`: two numbers up to 199 that a range mark joins, with a word of `score_words` in the
    three words before them. A lowercase word after them that is not in `function_words` names a count, as in
    `won 3-5 games`, and keeps them a range. So does a lower first number, as in `a pain score of 0-10` and `They won 3-4
    in a row`, unless another pair stands beside it, as in the sets `4-6, 6-4`. The odds of `won at 10-1`, the hours of
    `lost my 9-5` and the love of `leading 40-0` are no such score."""
    name: str = "score"
    form: Form = Form.RANGE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in re.finditer("(1?[0-9]?[0-9])[-–](1?[0-9]?[0-9])", text):
            start, end = match.span()
            before = clause_window(text, words, start, end, -1, limit=3, breaks=breaks)
            after = clause_window(text, words, start, end, 1, limit=1, breaks=breaks)
            if (not is_bounded(text, start, end) or start and text[start - 1] in ".,:/-–#$£€"
                    or re.match("[%°]|[-–:.,/][0-9]", text[end:end + 2])
                    or not any(word.lower() in data["score_words"] for word in before)
                    or after and after[0].islower() and after[0] not in data["function_words"]
                    or int(match.group(1)) < int(match.group(2))
                    and _SET_AFTER.match(text, end) is None and _SET_BEFORE.search(text, max(start - 8, 0), start) is None
                    or before[-1].lower() in ("a", "my", "your", "his", "her", "our", "their")
                    or before[-1].lower() == "at" and match.group(1) != match.group(2)
                    or (match.group() in ("40-0", "40\u20130") and any(word.lower().startswith("lead") for word in before))):
                continue
            request.memo.setdefault(_SCORES, set()).add(start)
            yield Span(start, end, Form.RANGE, FrozenMap({"low": match.group(1), "high": match.group(2)}),
                       recognizer=self.name)


_RATIO = re.compile("([1-9][0-9]?):([1-9][0-9]{0,2}(?:(?:,000)+|000)?)")


@dataclass(frozen=True)
class Ratio:
    """`a 16:9 screen` and `a ratio of 2:1`. A shape of `screen_shapes` near a word of `screen_words` reads "by":
    "sixteen by nine" (Wikipedia, "Aspect ratio (image)": "generally named Four-by-Three"). Any ratio
    near a word of `ratio_nouns`, and near a word of `mix_words` when it cannot be a clock time, reads "to": "two to
    one" (Wikipedia, "Ratio": "the ratio of A to B"). Near a word of `verse_words`, and with no such word, as in
    `John 3:16`, the two numbers stay as written."""
    name: str = "ratio"
    form: Form = Form.RANGE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in _RATIO.finditer(text):
            start, end = match.span()
            if not _alone(text, start, end):
                continue
            near = [word.lower() for word in (*clause_window(text, words, start, end, -1, limit=5, breaks=breaks),
                                              *clause_window(text, words, start, end, 1, limit=3, breaks=breaks))]
            clock = int(match.group(1)) < 24 and re.fullmatch("[1-5][0-9]", match.group(2)) is not None
            lead = clause_window(text, words, start, end, -1, limit=1, breaks=breaks)
            if any(word in data["verse_words"] for word in near) or lead and lead[0] in data["verse_books"] or clock and lead and lead[0].lower() in data["time_words"]:
                continue
            if match.group() in data["screen_shapes"] and any(word in data["screen_words"] for word in near):
                link = data["shape_word"]
            elif any(word in data["ratio_nouns"] or not clock and word in data["mix_words"] for word in near):
                link = data["range_word"]
            else:
                continue
            request.memo.setdefault(_RATIOS, {})[start] = link
            yield Span(start, end, Form.RANGE,
                       FrozenMap({"low": match.group(1), "high": match.group(2).replace(",", "")}),
                       recognizer=self.name)


_STREET_TYPE = re.compile(" (" + "|".join(sorted(STREET_TYPES, key=len, reverse=True)) + ")")
_SAINT = re.compile("St[.]? [A-Z][a-z]")
_STREET_NAME = re.compile("[A-Z][a-z][A-Za-z’'-]*|[A-Z]|[1-9][0-9]{0,2}(?:st|nd|rd|th)|Jr[.]?")
_NAME_BEFORE = re.compile("(?:[A-Z][A-Z]+|[A-Z]['’][A-Za-z]+|[0-9]) $")
"""The end of a name that `_STREET_NAME` lacks, as in `O'Connell St Limerick`, `MLK St.` and `34 St`."""
_NEXT_WORD = re.compile("[.]? ([A-Z][A-Za-z]*(?:['’]s)?)")
_NO_STREETS = frozenset({"Mount", "Mt", "Port", "Fort", "Sault"})
"""The words of `saint_places` that name no street, so that a cut `Mount St.` stays as written."""
_STATE_BEFORE = re.compile("(?:^|[^A-Za-z])(?:Ala|Ariz|Ark|Calif|Colo|Conn|Fla|Ga|Ill|Ind|Kan|Ky|La|Mich|Minn|Miss|Mo|Mont|Okla|Ore|Pa|Tenn|Tex"
                           "|Wash|Wis)[.] $")
"""The abbreviation of a state before `St.`, as in the university `Mich. St.`"""
_STREET_ONLY = frozenset({"house", "on", "down", "along", "off", "up", "across", "onto", "between"})
"""What before a name shows a street: a team also stands after "at", "to", "of" and "from"."""
_TAKES_ON = re.compile("[Tt](?:ake|akes|ook|aking) on [A-Z]")
_SAINT_STREET = re.compile("St[.]? [A-Z][a-z]+ $")
"""The name of a street that is a saint's, as in `St. James St.`"""
_RANK = re.compile("[Nn]os?[.] $")
"""What makes a number a rank and no house number, as in `No. 15 Arizona St.`"""
_HOUSE_NUMBER = re.compile("[1-9][0-9]{0,4}[A-Za-z]?")
_POINT_AFTER = re.compile(" (NE|NW|SE|SW|N|S|E|W)")
_CAPITALISED = re.compile(" [A-Z][a-z]")


def _abbreviation_end(text: str, end: int) -> int:
    """The end of the abbreviation at text[:end] with its full stop, or 0 when a longer word goes on there."""
    if end < len(text) and (is_word_char(text[end]) or text[end] in "’'-"):
        return 0
    return end + (text[end:end + 1] == ".")


@dataclass(frozen=True)
class Street:
    """`Main St.`, `5th Ave.` and `Elm Dr.`: a type of street of `street_types` after the name of the street, a
    capitalised word or an ordinal, and `St. John`: "Saint" before a capitalised name.

    A type that is another word too, as `Dr.` and `Ct` (marked in `street_types`), needs a word of `street_leads` or a
    house number before the name, as in `on Elm Dr.`, so `Thanks Dr.` stays, and `from Stamford Ct` names Connecticut.
    Before a word with a capital the type reads when that word opens a sentence (`sentence_openers`), when a house
    number comes before the name, as in `12 Main St. Montreal`, and before a day or a month after "on" or "at", as in
    `on Oak St. Monday night`. `Ohio St.` names a university too, so `_is_street` asks for more before it reads `St.` `St.` before a capitalised name reads "Saint" when no name of a street comes
    before it, after a word of `saint_places`, as in `Port St. Lucie`, and before a name of `saint_names` with no
    word of `street_leads` before both, because `down Main St. John followed` holds two sentences; otherwise, as
    in `Wall St. Journal`, it stays as written. A direction before the name of a street with a house number or a lead,
    as in `12 N. Main St.`, and after its type, as in `Park Ave. S`, reads whole."""
    name: str = "street"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        openers = frozenset(data["sentence_openers"])
        directions = data["address_directions"]
        days = frozenset((*data["weekdays"].values(), *data["months"]))
        for match in _STREET_TYPE.finditer(text):
            key, start = match.group(1), match.start(1)
            end = _abbreviation_end(text, match.end())
            if not end:
                continue
            name, lead, direction = self._name_before(text, start, data)
            if not name or name in openers or name in data["titles"]:
                continue
            following = _NEXT_WORD.match(text, start + len(key))
            word = following.group(1) if following else ""
            after = self._direction_after(text, end, directions)
            opens = word in openers
            if key == "Dr" and opens and after is None and name not in data["street_names"] \
                    and word in _names("given_names.json"):
                # `Dr.` before a person's first name is the title, also when the name opens a sentence, as in `Dr. Will Smith`.
                continue
            if word and not opens and after is None and (
                    lead != "house" and not (lead in ("on", "at") and word in days)
                    or word.endswith(("'s", "’s")) or key == "Dr"
                    or name in data["saint_places"] and (word in data["saint_names"] or name in _NO_STREETS)
                    or key == "St" and word in data["saint_names"] and name not in data["street_names"]):
                continue
            if data["street_types"][key][1] and not lead or key == "Ct" and lead not in ("house", "on", "down", "along", "off") \
                    or name[0].isdigit() and (key == "Cir" or key == "Rd" and not lead) \
                    or key == "St" and not self._is_street(text, start, end, name, lead, word, data):
                continue
            dotted = text[end - 1] == "." and after is None
            stop = dotted and (next_visible(text, end) == "" or text[end:end + 1] == "\n" or opens)
            yield self._span(start, end, _STREET + key, "." if stop else "")
            if after is not None:
                point, begin, close = after
                stop = text[close - 1] == "." and next_visible(text, close) == ""
                yield self._span(begin, close, _DIRECTION + point, "." if stop else "")
            if direction is not None:
                written = text[slice(*direction)]
                if written.rstrip(".").lower() in directions:
                    yield self._span(*direction, _DIRECTION + written, "")
        for match in _SAINT.finditer(text) if "st" in data["address_saints"] else ():
            start, end = match.start(), match.end() - 3
            if start and (is_word_char(text[start - 1]) or text[start - 1] in "-.'’"):
                continue
            word = _NEXT_WORD.match(text, end).group(1)
            if word.lower() in data["address_units"]:
                continue
            name, lead, _ = self._name_before(text, start, data)
            if word not in data["saint_names"] and (
                    word in days or not name and (_STATE_BEFORE.search(text, max(start - 8, 0), start)
                                                  or _NAME_BEFORE.search(text, max(start - 16, 0), start))):
                continue
            if word in openers or word in data["months"] or name and not (
                    name in openers or name in _NO_STREETS or name in data["saint_places"] and word in data["saint_names"] or word.endswith(("'s", "’s"))
                    or word in data["saint_names"] and not lead):
                continue
            yield self._span(start, end, _SAINT_KEY + text[start:end], "")

    @staticmethod
    def _is_street(text: str, start: int, end: int, name: str, lead: str, word: str, data: FrozenMap) -> bool:
        """Whether `St` at text[start:end] after *name* is a street and no university. A name of `street_names`, an
        ordinal and a saint's name, as in `St. James St.`, name one; any other name needs a house number or a word that
        stands before streets only. A state name with no house number names a university whatever the lead, so `St.`
        stays as written; after a house number it also needs that no count, score or day follows."""
        if name in _NO_STREETS:
            return False
        if name in data["street_names"] or name[0].isdigit() \
                or _SAINT_STREET.search(text, max(start - 24, 0), start) is not None:
            return True
        if name in data["state_names"] and lead != "house":
            return False
        if lead not in _STREET_ONLY or lead == "on" and _TAKES_ON.search(text, max(start - 40, 0), start) is not None:
            return False
        following = re.match(" ([a-z]+|[0-9])", text[end:end + 24])
        return name not in data["state_names"] or not word and (
            following is None or following.group(1) in data["function_words"])

    def _span(self, start: int, end: int, key: str, trail: str) -> Span:
        return Span(start, end, Form.ABBREVIATION, FrozenMap({"key": key}), trail=trail, recognizer=self.name)

    @staticmethod
    def _direction_after(text: str, end: int, directions: Mapping[str, str]) -> tuple[str, int, int] | None:
        """The direction after the type of a street that ends at `end`, as in `Park Ave. S`, with its start and its
        end, or None. The letter before a capitalised word belongs to that word, as in `Oak St. E Smith`."""
        match = _POINT_AFTER.match(text, end)
        close = _abbreviation_end(text, match.end()) if match is not None else 0
        if match is None or not close or match.group(1).lower() not in directions or _CAPITALISED.match(text, close):
            return None
        return match.group(1), match.start(1), close

    @staticmethod
    def _name_before(text: str, start: int, data: FrozenMap) -> tuple[str, str, tuple[int, int] | None]:
        """The word before text[start:] when it can end the name of a street, what stands before the name: "house"
        for a house number, a word of `street_leads`, or "", and the place of a direction that opens the name."""
        name, end, direction = "", start - 1, None
        for _ in range(6):
            begin = text.rfind(" ", 0, max(end, 0)) + 1
            begin = max(begin, text.rfind("\n", 0, max(end, 0)) + 1)
            word = text[begin:end].lstrip("\"'(“‘«[")
            quoted = len(word) < end - begin
            if not word or text[end:end + 1] != " ":
                break
            if name and _HOUSE_NUMBER.fullmatch(word) and _RANK.search(text, max(begin - 5, 0), begin) is None:
                return name, "house", direction
            if name and word.lower() in data["street_leads"]:
                return name, word.lower(), direction
            point = re.fullmatch("(?:N|S|E|W|NE|NW|SE|SW)[.]?", word) is not None
            if not (_STREET_NAME.fullmatch(word) or name and (point or re.fullmatch("St[.]?|[A-Z][.]", word))):
                break
            direction = (begin, end) if name and point else None
            name = name or word
            if quoted:
                break
            end = begin - 1
        return name, "", None


_POINT = re.compile("(?:N|S)?(?:N|S)(?:E|W)|(?:E|W)(?:N|S)(?:E|W)|[NSEW]")


@dataclass(frozen=True)
class WindPoint:
    """`Wind NE at 20 km/h` and `NNW winds`: a point of `compass_points` in capitals near a word of `wind_words`, or
    right after a word of `heading_words`. One letter needs the word right beside it, or "from", "the" or "to"
    between them, as in `wind from the W`. Before a capitalised word, as in `SW Airlines`, the letters stay as written."""
    name: str = "wind_point"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        winds, points = frozenset(data["wind_words"]), data["compass_points"]
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        for match in _POINT.finditer(text):
            start, end = match.span()
            if match.group() not in points or not is_bounded(text, start, end) or text[start - 1:start] in ("'", "’", "&") \
                    or text[end:end + 1] in ("'", "’", "&", "/") or re.match("[.]?[A-Z]| [A-Z][a-z]", text[end:end + 3]) \
                    or re.search("[A-Z][a-z]+, $", text[max(start - 16, 0):start]):  # the state of `Omaha, NE`
                continue
            before = [word.lower() for word in clause_window(text, words, start, end, -1, limit=5, breaks=breaks)]
            after = [word.lower() for word in clause_window(text, words, start, end, 1, limit=3, breaks=breaks)]
            if len(match.group()) == 1:
                while before and before[-1] in ("from", "the", "to", "and", "is", "are", *map(str.lower, points)):
                    before.pop()
                while after and after[0] in ("to", "and", *map(str.lower, points)):
                    after.pop(0)
                before, after = before[-1:], after[:1]
            if winds.isdisjoint(before) and winds.isdisjoint(after) \
                    and not (before and before[-1] in data["heading_words"]):
                continue
            yield Span(start, end, Form.ABBREVIATION, FrozenMap({"key": _POINT_OF_WIND + match.group()}),
                       recognizer=self.name)


_LABEL_VERBS = frozenset({"building", "bus", "route", "channel", "gate"})
"""The nouns of `label_nouns` that also open a sentence as a verb: `Building 250 homes takes years`."""
_INSIDE = frozenset({"in", "inside", "outside", "at", "to", "from", "near"})
"""The words before `building` as a noun with a number: `in building 250`."""


@dataclass(frozen=True)
class LabelNumber:
    """`Room 101`, `Flight 370` and `Highway 101`: a number of three or four digits right after a noun of `label_nouns`,
    and the numbers that "or", "and" or a comma links to it. It names the thing and counts nothing, so it reads by
    digits or pairs (`_label_words`). A round hundred, `Room 200`, reads as a cardinal. A number that counts what
    follows it (`_counts`) is no label: `building 250 homes`, `a highway 120 miles away`. A noun with a capital inside a
    sentence, as in `Flight 370 leaves`, needs no such check, and neither does one that opens it, unless the noun is also
    a verb, as in `Building 250 homes`. A linked number always does, as in `On Flight 370, 239 people died`."""
    name: str = "label_number"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        nouns = request.data["label_nouns"]
        for noun in re.finditer("[A-Za-z]+", text):
            if noun.group().lower() not in nouns or not is_bounded(text, *noun.span()):
                continue
            number = re.match(" ([1-9][0-9][0-9][0-9]?)", text[noun.end():noun.end() + 5])
            at = noun.end()
            lower = noun.group().lower()
            opens = re.search("(?:^|[.!?:] |\n)$", text[max(noun.start() - 2, 0):noun.start()]) is not None
            named = noun.group()[0].isupper() and not (opens and lower in _LABEL_VERBS)
            if lower == "building" and not named and _word_ahead(text, noun.start()) not in _INSIDE:
                continue
            while number is not None:
                start, end = at + number.start(1), at + number.end(1)
                word = re.match(" ([a-z]+)", text[end:end + 24])
                counts = (_counts(text, end, request) and not (word and word.group(1) in request.data["label_verbs"])
                          or re.match(" to [0-9]", text[end:end + 5]) is not None)
                named = named and not (word and word.group(1) in request.data["count_nouns"])
                if not is_bounded(text, start, end) or re.match("[-–.,:/][0-9]", text[end:end + 2]) or counts and not named:
                    break
                named = False
                if not number.group(1).endswith("00"):
                    request.memo.setdefault(_LABELS, set()).add(start)
                    yield Span(start, end, Form.CARDINAL,
                               FrozenMap({"digits": number.group(1), "sign": "", "lead": "", "script": "Latn"}),
                               recognizer=self.name)
                at = end
                number = re.match("(?:, | and | or | to )([1-9][0-9][0-9][0-9]?)", text[at:at + 9])  # `Rooms 101 to 110` names two rooms


LANGUAGE = LanguageSpec(
    code="en",
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], SHARED["electronic"], Telephone(declines=True), SHARED["color"], SHARED["idiom"],
                 Weekday(), DayRange(), DateNamed(),
                 EnglishDateNumeric(), DayMonth(), ClockRange(), Ratio(), ColonDuration(), SHARED["time_clock"],
                 BareClock(), Telephone(), Duration(), Height(), FractionMeasure(),
                 VulgarFraction(), MoneyRange(capitals_touch=True), EnglishMoney(), SHARED["kept_money"],
                 SHARED["percent_range"],
                 SHARED["percent"], EnglishMeasure(), Decade(), YearSpan(), Year(),
                 SHARED["expression"], SHARED["fraction"], Score(), SHARED["range"], OrdinalMark(accept=ordinal_suffix_fits),
                 Roman(), NameSuffix(), Street(), WindPoint(), EnglishAbbreviation(),
                 SHARED["letters"], SHARED["decimal"], LabelNumber(), SHARED["cardinal"], SHARED["emoji"], SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.COLOR: speak_color, Form.IDIOM: speak_idiom, Form.DATE: speak_date,
        Form.TIME: speak_time, Form.TELEPHONE: speak_telephone, Form.MONEY: speak_money,
        Form.PERCENT: speak_percent, Form.MEASURE: speak_measure, Form.EXPRESSION: speak_expression,
        Form.FRACTION: speak_fraction, Form.RANGE: speak_score, Form.ORDINAL: speak_ordinal, Form.ROMAN: speak_roman,
        Form.ABBREVIATION: speak_short, Form.DECIMAL: speak_decimal, Form.CARDINAL: speak_label,
        Form.YEAR: speak_year, Form.ELECTRONIC: speak_electronic, Form.LETTERS: speak_letters,
        Form.SYMBOL: speak_symbol, Form.EMOJI: speak_emoji,
    },
    writers=("numtag", "unicode-rbnf"),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER,
              Form.YEAR: SPELLER},
    genders=frozenset(),
    default_gender=None,
    context_words=True,
    options={
        "date_order": frozenset({"DMY", "MDY", "YMD"}),
        "clock": frozenset({"12h", "24h"}),
        "minute_style": frozenset({"number", "phrase"}),
        "decimal_mark": frozenset({".", ","}),
        "scale": frozenset({"short"}),
        "phone_regions": frozenset(PHONE_PLANS),
    },
    not_applicable=frozenset({"default_gender", "register"}) | frozenset(READING_OPTIONS),
)
