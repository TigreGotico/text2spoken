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
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from functools import cache
from importlib.resources import files

from text2spoken.core.color import speak_color
from text2spoken.core.currencies import currency_name, currency_table
from text2spoken.core.dates import is_valid
from text2spoken.core.electronic import speak_electronic
from text2spoken.core.language import LanguageSpec, Request, Variety, plural_category
from text2spoken.core.letters import speak_letters
from text2spoken.core.numbers import Number, written_amount
from text2spoken.core.recognizers import (PHONE_PLANS, SHARED, DateNumeric, OrdinalMark, Telephone, Year, amount_words,
                                          join_ranges, number_gaps, signed, speak_abbreviation, speak_cardinal,
                                          speak_decimal,
                                          speak_expression, speak_fraction as core_speak_fraction, speak_idiom,
                                          speak_lexicon, speak_ordinal,
                                          speak_percent, speak_range, speak_telephone, unit_after)
from bisect import bisect_right

from text2spoken.core.spans import Features, Span, SpanContext, clause_breaks, clause_window, context_words
from text2spoken.core.spellers import NumtagSpeller, RbnfSpeller, bounded_integer, spell_digits
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.times import twelve_hour
from text2spoken.core.tokens import Token, fold_digits, is_bounded, is_word_char, one_digit_set
from text2spoken.core.units import unit_reading, unit_table
from text2spoken.params import FrozenMap, Form, READING_OPTIONS, freeze

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
_MONTH = "(" + "|".join(MONTHS + [month.lower() for month in MONTHS]) + ")"
_ORDINAL_MARK = "(?:st|nd|rd|th)"

COLORS = {
    "000000": "black", "0000cd": "medium blue", "0000ff": "blue", "006400": "dark green", "008000": "green",
    "008080": "teal", "008b8b": "dark cyan", "00bfff": "deep sky blue", "00ced1": "dark turquoise",
    "00fa9a": "medium spring green", "00ff00": "lime", "00ff7f": "spring green", "00ffff": "cyan",
    "191970": "midnight blue", "1e90ff": "dodger blue", "20b2aa": "light sea green", "228b22": "forest green",
    "2e8b57": "sea green", "2f4f4f": "dark slate gray", "32cd32": "lime green", "3cb371": "medium sea green",
    "40e0d0": "turquoise", "4169e1": "royal blue", "4682b4": "steel blue", "483d8b": "dark slate blue",
    "48d1cc": "medium turquoise", "4b0082": "indigo", "556b2f": "dark olive green", "5f9ea0": "cadet blue",
    "6495ed": "cornflower blue", "66cdaa": "medium aquamarine", "696969": "dim gray", "6a5acd": "slate blue",
    "6b8e23": "olive drab", "708090": "slate gray", "778899": "light slate gray", "7b68ee": "medium slate blue",
    "7cfc00": "lawn green", "7fff00": "chartreuse", "7fffd4": "aquamarine", "800000": "maroon", "800080": "purple",
    "808000": "olive", "808080": "gray", "87ceeb": "sky blue", "87cefa": "light sky blue", "8a2be2": "blue-violet",
    "8b0000": "dark red", "8b008b": "dark magenta", "8b4513": "saddle brown", "8fbc8b": "dark sea green",
    "90ee90": "light green", "9370db": "medium purple", "9400d3": "dark violet", "9932cc": "dark orchid",
    "9acd32": "yellow-green", "a0522d": "sienna", "a52a2a": "brown", "add8e6": "light blue",
    "b0c4de": "light steel blue", "b0e0e6": "powder blue", "b22222": "firebrick", "b8860b": "dark goldenrod",
    "ba55d3": "medium orchid", "bc8f8f": "rosy brown", "bdb76b": "dark khaki", "c0c0c0": "silver",
    "cd5c5c": "indian red", "d2691e": "chocolate", "d2b48c": "tan", "d3d3d3": "light gray", "d8bfd8": "thistle",
    "da70d6": "orchid", "daa520": "goldenrod", "dc143c": "crimson", "dcdcdc": "gainsboro", "dda0dd": "plum",
    "deb887": "burlywood", "e0ffff": "light cyan", "e6e6fa": "lavender", "e9967a": "dark salmon", "ee82ee": "violet",
    "f08080": "light coral", "f0e68c": "khaki", "f0f8ff": "alice blue", "f0ffff": "azure", "f4a460": "sandy brown",
    "f5deb3": "wheat", "f5f5dc": "beige", "f5fffa": "mint cream", "f8f8ff": "ghost white", "fa8072": "salmon",
    "faebd7": "antique white", "faf0e6": "linen", "fafad2": "light goldenrod yellow", "fdf5e6": "old lace",
    "ff0000": "red", "ff00ff": "magenta", "ff1493": "deep pink", "ff6347": "tomato", "ff69b4": "hot pink",
    "ff7f50": "coral", "ff8c00": "dark orange", "ffa07a": "light salmon", "ffa500": "orange", "ffb6c1": "light pink",
    "ffc0cb": "pink", "ffd700": "gold", "ffdab9": "peach puff", "ffdead": "navajo white", "ffe4b5": "moccasin",
    "ffe4c4": "bisque", "ffe4e1": "misty rose", "ffebcd": "blanched almond", "ffefd5": "papaya whip",
    "fff0f5": "lavender blush", "fff5ee": "seashell", "fff8dc": "cornsilk", "fffacd": "lemon chiffon",
    "fffaf0": "floral white", "fffafa": "snow", "ffff00": "yellow", "ffffe0": "light yellow", "fffff0": "ivory",
    "ffffff": "white",
}
"""Seeded by `scripts/seed_colors.py en` from the ovos-color-parser palette `en-US/dot-net-colors.json`."""


@cache
def _names(file: str) -> frozenset[str]:
    """The `names` field of a person-name list of `text2spoken/data/en/`, read on first use, because importing a
    language file reads no file (contract clause 12)."""
    return frozenset(json.loads((files("text2spoken") / "data" / "en" / file).read_text(encoding="utf-8"))["names"])


_CODAS = [*"bcdfgklmnprstvxz", "ch", "sh", "th", "ng", "lp", "lb", "lt", "ld", "lk", "lch", "rp", "rb",
          "rt", "rd", "rk", "rg", "rch", "lf", "lv", "lth", "ls", "lsh", "rf", "rv", "rth", "rs", "rsh",
          "lm", "ln", "rm", "rn", "rl", "mp", "nt", "nd", "nch", "nk", "mph", "nth", "nz", "ft", "sp",
          "st", "sk", "pt", "ct", "fth", "pth", "ps", "tz", "dth", "xt", "rst"]

# USPS Publication 28 (July 2006), Appendix C1: the primary name, the common forms and the standard abbreviation of
# each street suffix. A form that two primary names share (MDW, PKWY), a form that is a whole word (Express), a
# plural form of a primary name (Tracks) and a form equal to its primary name carry no entry.
STREET_SUFFIXES = {
    "allee": "Alley", "ally": "Alley", "aly": "Alley", "anex": "Annex", "annx": "Annex", "anx": "Annex",
    "arc": "Arcade", "av": "Avenue", "ave": "Avenue", "aven": "Avenue", "avenu": "Avenue", "avn": "Avenue",
    "avnue": "Avenue", "bayoo": "Bayou", "bch": "Beach", "bg": "Burg", "bgs": "Burgs", "blf": "Bluff",
    "blfs": "Bluffs", "bluf": "Bluff", "blvd": "Boulevard", "bnd": "Bend", "bot": "Bottom", "bottm": "Bottom",
    "boul": "Boulevard", "boulv": "Boulevard", "br": "Branch", "brdge": "Bridge", "brg": "Bridge", "brk": "Brook",
    "brks": "Brooks", "brnch": "Branch", "btm": "Bottom", "byp": "Bypass", "bypa": "Bypass", "bypas": "Bypass",
    "byps": "Bypass", "byu": "Bayou", "canyn": "Canyon", "causway": "Causeway", "cen": "Center", "cent": "Center",
    "centr": "Center", "centre": "Center", "cir": "Circle", "circ": "Circle", "circl": "Circle", "cirs": "Circles",
    "clb": "Club", "clf": "Cliff", "clfs": "Cliffs", "cmn": "Common", "cmns": "Commons", "cmp": "Camp",
    "cnter": "Center", "cntr": "Center", "cnyn": "Canyon", "cor": "Corner", "cors": "Corners", "cp": "Camp",
    "cpe": "Cape", "crcl": "Circle", "crcle": "Circle", "cres": "Crescent", "crk": "Creek", "crse": "Course",
    "crsent": "Crescent", "crsnt": "Crescent", "crssng": "Crossing", "crst": "Crest", "cswy": "Causeway",
    "ct": "Court", "ctr": "Center", "ctrs": "Centers", "cts": "Courts", "curv": "Curve", "cv": "Cove", "cvs": "Coves",
    "cyn": "Canyon", "div": "Divide", "dl": "Dale", "dm": "Dam", "dr": "Drive", "driv": "Drive", "drs": "Drives",
    "drv": "Drive", "dv": "Divide", "dvd": "Divide", "est": "Estate", "ests": "Estates", "exp": "Expressway",
    "expr": "Expressway", "expw": "Expressway", "expy": "Expressway", "ext": "Extension", "extn": "Extension",
    "extnsn": "Extension", "exts": "Extensions", "fld": "Field", "flds": "Fields", "fls": "Falls", "flt": "Flat",
    "flts": "Flats", "forg": "Forge", "frd": "Ford", "frds": "Fords", "freewy": "Freeway", "frg": "Forge",
    "frgs": "Forges", "frk": "Fork", "frks": "Forks", "frry": "Ferry", "frst": "Forest", "frt": "Fort",
    "frway": "Freeway", "frwy": "Freeway", "fry": "Ferry", "ft": "Fort", "fwy": "Freeway", "gardn": "Garden",
    "gatewy": "Gateway", "gatway": "Gateway", "gdn": "Garden", "gdns": "Gardens", "gln": "Glen", "glns": "Glens",
    "grden": "Garden", "grdn": "Garden", "grdns": "Gardens", "grn": "Green", "grns": "Greens", "grov": "Grove",
    "grv": "Grove", "grvs": "Groves", "gtway": "Gateway", "gtwy": "Gateway", "harb": "Harbor", "harbr": "Harbor",
    "hbr": "Harbor", "hbrs": "Harbors", "highwy": "Highway", "hiway": "Highway", "hiwy": "Highway", "hl": "Hill",
    "hllw": "Hollow", "hls": "Hills", "holw": "Hollow", "holws": "Hollow", "hrbor": "Harbor", "ht": "Heights",
    "hts": "Heights", "hvn": "Haven", "hway": "Highway", "hwy": "Highway", "inlt": "Inlet", "is": "Island",
    "islnd": "Island", "islnds": "Islands", "iss": "Islands", "jct": "Junction", "jction": "Junction",
    "jctn": "Junction", "jctns": "Junctions", "jcts": "Junctions", "junctn": "Junction", "juncton": "Junction",
    "knl": "Knoll", "knls": "Knolls", "knol": "Knoll", "ky": "Key", "kys": "Keys", "lck": "Lock", "lcks": "Locks",
    "ldg": "Lodge", "ldge": "Lodge", "lf": "Loaf", "lgt": "Light", "lgts": "Lights", "lk": "Lake", "lks": "Lakes",
    "ln": "Lane", "lndg": "Landing", "lndng": "Landing", "lodg": "Lodge", "mdws": "Meadows", "medows": "Meadows",
    "missn": "Mission", "ml": "Mill", "mls": "Mills", "mnr": "Manor", "mnrs": "Manors", "mnt": "Mount",
    "mntain": "Mountain", "mntn": "Mountain", "mntns": "Mountains", "mountin": "Mountain", "msn": "Mission",
    "mssn": "Mission", "mt": "Mount", "mtin": "Mountain", "mtn": "Mountain", "mtns": "Mountains", "mtwy": "Motorway",
    "nck": "Neck", "opas": "Overpass", "orch": "Orchard", "orchrd": "Orchard", "ovl": "Oval", "parkwy": "Parkway",
    "pkway": "Parkway", "pkwys": "Parkways", "pky": "Parkway", "pl": "Place", "pln": "Plain", "plns": "Plains",
    "plz": "Plaza", "plza": "Plaza", "pne": "Pine", "pnes": "Pines", "pr": "Prairie", "prk": "Park", "prr": "Prairie",
    "prt": "Port", "prts": "Ports", "psge": "Passage", "pt": "Point", "pts": "Points", "rad": "Radial",
    "radiel": "Radial", "radl": "Radial", "ranches": "Ranch", "rd": "Road", "rdg": "Ridge", "rdge": "Ridge",
    "rdgs": "Ridges", "rds": "Roads", "riv": "River", "rivr": "River", "rnch": "Ranch", "rnchs": "Ranch",
    "rpd": "Rapid", "rpds": "Rapids", "rst": "Rest", "rte": "Route", "rvr": "River", "shl": "Shoal", "shls": "Shoals",
    "shoar": "Shore", "shoars": "Shores", "shr": "Shore", "shrs": "Shores", "skwy": "Skyway", "smt": "Summit",
    "spg": "Spring", "spgs": "Springs", "spng": "Spring", "spngs": "Springs", "sprng": "Spring", "sprngs": "Springs",
    "sq": "Square", "sqr": "Square", "sqre": "Square", "sqrs": "Squares", "sqs": "Squares", "squ": "Square",
    "st": "Street", "sta": "Station", "statn": "Station", "stn": "Station", "str": "Street", "stra": "Stravenue",
    "strav": "Stravenue", "straven": "Stravenue", "stravn": "Stravenue", "streme": "Stream", "strm": "Stream",
    "strt": "Street", "strvn": "Stravenue", "strvnue": "Stravenue", "sts": "Streets", "sumit": "Summit",
    "sumitt": "Summit", "ter": "Terrace", "terr": "Terrace", "tpke": "Turnpike", "trak": "Track", "trce": "Trace",
    "trfy": "Trafficway", "trk": "Track", "trks": "Track", "trl": "Trail", "trlr": "Trailer", "trlrs": "Trailer",
    "trls": "Trail", "trnpk": "Turnpike", "trwy": "Throughway", "tunel": "Tunnel", "tunl": "Tunnel",
    "tunls": "Tunnel", "tunnl": "Tunnel", "turnpk": "Turnpike", "un": "Union", "uns": "Unions", "upas": "Underpass",
    "vally": "Valley", "vdct": "Viaduct", "via": "Viaduct", "viadct": "Viaduct", "vill": "Village",
    "villag": "Village", "villg": "Village", "villiage": "Village", "vis": "Vista", "vist": "Vista", "vl": "Ville",
    "vlg": "Village", "vlgs": "Villages", "vlly": "Valley", "vly": "Valley", "vlys": "Valleys", "vst": "Vista",
    "vsta": "Vista", "vw": "View", "vws": "Views", "wl": "Well", "wls": "Wells", "wy": "Way", "xing": "Crossing",
    "xrd": "Crossroad", "xrds": "Crossroads",
}

# USPS Publication 28, Appendix B, "Geographic Directional".
DIRECTIONALS = {"n": "North", "e": "East", "s": "South", "w": "West", "ne": "Northeast", "se": "Southeast",
                "nw": "Northwest", "sw": "Southwest"}

# USPS Publication 28, Appendix C2: the approved abbreviation of each secondary unit designator that takes a range.
SECONDARY_UNITS = {"apt": "Apartment", "bldg": "Building", "dept": "Department", "fl": "Floor", "hngr": "Hanger",
                   "rm": "Room", "spc": "Space", "ste": "Suite", "trlr": "Trailer"}

# USPS Publication 28, Appendix B, "Two-Letter State and Possession Abbreviations", with the military "states".
STATE_CODES = (
    "AL", "AK", "AS", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "GU", "HI", "ID", "IL", "IN", "IA", "KS", "KY",
    "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "MP", "OH", "OK",
    "OR", "PW", "PA", "PR", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VI", "VA", "WA", "WV", "WI", "WY", "AE", "AP", "AA",
)


DATA = freeze({
    "number_marks": {"Latn": [{"decimal": ".", "group": ","}, {"decimal": ",", "group": "."}]},
    "defaults": {"date_order": "DMY", "clock": "12h", "minute_style": "number", "decimal_mark": ".",
                 "scale": "short"},
    "sign_words": {"-": "minus", "+": "plus"},
    "decimal_word": "point",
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
    "year_words": ["in", "since", "until", "till", "during", "circa", "year"],
    "year_links": ["and", "or", "to"],
    "function_words": ["a", "an", "the", "and", "or", "but", "so", "then", "to", "in", "on", "at", "by",
                       "for", "from", "with", "as", "after", "before", "until", "since", "when", "while", "where",
                       "he", "she", "it", "we", "they", "you", "me", "us", "his", "her", "its", "our", "their", "this",
                       "that", "there", "was", "were", "is", "are", "had", "has", "have", "many", "some", "all",
                       "now", "immediately", "today", "tonight"],
    "day_periods": {"am": ["am", "a.m.", "AM", "A.M."], "pm": ["pm", "p.m.", "PM", "P.M."]},
    "spoken_periods": {"am": "AM", "pm": "PM"},
    "minute_phrases": {"0": "{hour} o'clock", "15": "quarter past {hour}", "30": "half past {hour}",
                       "45": "quarter to {next_hour}"},
    "months": MONTHS,
    "numeric_date_reading": {"full": "the {day} of {month} {year}", "no_year": "the {day} of {month}"},
    "currencies": {
        "USD": {"one": "dollar", "other": "dollars", "minor": {"one": "cent", "other": "cents"}},
        "GBP": {"one": "pound", "other": "pounds", "minor": {"one": "penny", "other": "pence"}},
        "EUR": {"minor": {"one": "cent", "other": "cents"}},
        "JPY": {"one": "yen", "other": "yen", "minor": {"one": "sen", "other": "sen"}},
    },
    "currency_symbols": ["USD", "EUR", "GBP", "JPY", "CHF"],
    "scales": {"thousand": "thousand", "million": "million", "billion": "billion", "trillion": "trillion",
               "k": "thousand", "m": "million", "bn": "billion"},
    "percent": {"signs": ["%"], "position": "after", "word": "per cent"},
    "unjoined_symbols": ["CD", "ML"],
    "unit_symbols": ["kg", "g", "mg", "km", "m", "cm", "mm", "mph", "ml", "MHz", "GHz", "MB"],
    "phone_words": ["phone", "telephone", "tel", "call", "dial", "ring", "text", "mobile", "cell", "fax"],
    "short_codes": ["000", "101", "111", "112", "211", "311", "411", "511", "611", "711", "811", "911", "988", "999"],
    "list_links": ["and", "or"],
    "phone_shapes": ["[(][2-9][0-9]{2}[)] [2-9][0-9]{2}[- ][0-9]{4}", "[2-9][0-9]{2}-[2-9][0-9]{2}-[0-9]{4}"],
    "phone_unit_shapes": ["(?:[(]0[0-9]*[)]|0[0-9]*)(?: [0-9]+)+"],
    "phone_kept_shapes": ["[1-9][0-9]{0,2}(?: [0-9]{3})+"],
    "no_phone_shapes": ["(?:1[0-9]{3}|20[0-9]{2})-(?:1[0-9]{3}|20[0-9]{2})"],
    "color_words": ["color", "colour", "colors", "colours"],
    "colors": COLORS,
    "titles": {"Dr.": "Doctor", "Mr.": "Mister", "Mrs.": "Missus", "Prof.": "Professor",
               "Dr": "Doctor", "Mr": "Mister", "Mrs": "Missus"},
    "abbreviations": {"etc.": "et cetera", "e.g.": "for example", "i.e.": "that is", "vs.": "versus",
                      "Prof.": "Professor"},
    "sentence_final": ["etc.", "Prof."],
    "address_position": "last",
    "address_suffixes": STREET_SUFFIXES,
    "address_directions": DIRECTIONALS,
    "address_units": SECONDARY_UNITS,
    "address_saints": {"st": "Saint"},
    "address_states": STATE_CODES,
    "number_abbreviations": {"No.": "number"},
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
    "letter_onsets": [*"bcdfghjklmnprstvwyz", "ch", "sh", "th", "ph", "wh", "qu", "pl", "bl", "cl", "gl", "pr", "br",
                      "tr", "dr", "cr", "gr", "tw", "dw", "fl", "sl", "fr", "thr", "shr", "sw", "thw", "sp", "st",
                      "sk", "sm", "sn", "sph", "spl", "sc", "scl", "spr", "str", "scr", "squ"],
    "letter_codas": [*_CODAS, *(coda + "s" for coda in _CODAS if not coda.endswith(("s", "z", "x", "sh", "ch")))],
    "regnal_titles": ["King", "Queen", "Pope", "Prince", "Princess", "Saint", "Emperor", "Empress", "Tsar", "Tsarina",
                      "king", "queen", "pope", "prince", "princess", "saint", "emperor", "empress", "tsar", "tsarina"],
    "apposition_marks": [",", "(", "[", '"', "“", "‘", "'", "«", ")", "]", "”", "’", "»"],
    "regnal_names": ["Abdullah", "Adrian", "Agapetus", "Albert", "Alexander", "Alexios", "Alfonso", "Amadeo",
                    "Amenhotep", "Anastasius", "Andronikos", "Artaxerxes", "Baldwin", "Basil", "Bela", "Béla",
                    "Benedict", "Boniface", "Callixtus", "Carl", "Carloman", "Carlos", "Catherine", "Celestine",
                    "Ceolwulf", "Charibert", "Charles", "Childebert", "Childeric", "Chilperic", "Chlothar", "Christian",
                    "Clement", "Cleomenes", "Clovis", "Conrad", "Constans", "Constantine", "Constantius", "Dagobert",
                    "Damasus", "Darius", "David", "Donald", "Duncan", "Edmund", "Edward", "Elizabeth", "Eugene",
                    "Felipe", "Felix", "Ferdinand", "Fernando", "Francis", "Franz", "Frederick", "Gelasius", "George",
                    "Gregory", "Gustav", "Hadrian", "Harold", "Henry", "Honorius", "Innocent", "Isaac", "Isabel",
                    "Isabella", "Ivan", "James", "Jan", "Jayavarman", "João", "John", "Joseph", "Julius", "Justin",
                    "Justinian", "Karl", "Kenneth", "Kirtivarman", "Konrad", "Ladislaus", "Leo", "Leopold", "Lothair",
                    "Louis", "Lucius", "Luis", "Malcolm", "Manuel", "Marcellus", "Maria", "Marinus", "Martin", "Mary",
                    "Matthias", "Maximilian", "Menander", "Michael", "Moctezuma", "Mutesa", "Napoleon",
                    "Narasimhavarman", "Nicholas", "Nikephoros", "Otto", "Parakramabahu", "Paschal", "Paul", "Pedro",
                    "Pelagius", "Peter", "Philip", "Pius", "Richard", "Robert", "Romanos", "Rudolf", "Sergius",
                    "Siemowit", "Sigebert", "Sigismund", "Sixtus", "Stanisław", "Stephen", "Sylvester", "Tehaapapa",
                    "Theodore", "Theodosius", "Theudebert", "Theuderic", "Tiberius", "Tigranes", "Tiridates", "Tvrtko",
                    "Tzath", "Urban", "Valentinian", "Victor", "Vikramaditya", "Vladimir", "Władysław", "Welf",
                    "Wilhelm", "William"],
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
        "decade": "(?:(1[0-9]|20)([0-9]0)|['’]([1-9]0))s",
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
            bottom = self.ordinal(denominator, features, request).replace(" ", "-") + ("s" if plural else "")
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
    date recognizers mark such a date in `Request.memo` (`mark_article`)."""
    request = context.request
    fields = span.fields
    month = request.data["months"][fields["month"] - 1]
    year = SPELLER.year(str(fields["year"]), Features(), request) if fields["year"] is not None else None
    if fields["day"] is None:
        return f"{month} {year}"
    day = SPELLER.ordinal(str(fields["day"]), Features(), request)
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
    (Wikipedia, "12-hour clock"). Minutes 1 to 9 read "oh one" to "oh nine"."""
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
        if not twelve:
            words = f"{_cardinal(str(face), request)} hundred"
        elif period is not None:
            words = _cardinal(str(face), request)
        else:
            words = request.data["minute_phrases"]["0"].format(hour=_cardinal(str(face), request))
    else:
        minutes = f"oh {_cardinal(str(minute), request)}" if minute < 10 else _cardinal(str(minute), request)
        words = f"{_cardinal(str(face), request)} {minutes}"
    if second is not None:
        unit = "second" if plural_category(request, str(second)) == "one" else "seconds"
        words += f" and {_cardinal(str(second), request)} {unit}"
    if period is not None:
        words += " " + request.data["spoken_periods"][period]
    return words


def speak_money(span: Span, context: SpanContext) -> str:
    """A scale word comes between the amount and the plural currency name: "two million dollars". Two decimals
    read as the minor unit when the currency names one: "five dollars and fifty cents"."""
    request = context.request
    fields = span.fields
    amount = FrozenMap({**fields["amount"], "sign": ""})
    currency = currency_table(request)[fields["currency"]]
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
    request = context.request
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    pattern, _ = unit_reading(request, span.fields["unit"], plural_category(request, written_amount(amounts[-1])))
    link = request.data["range_word" if span.fields["relation"] == "range" else "dimension_word"]
    return pattern.replace("{0}", f" {link} ".join(amount_words(a, request) for a in amounts))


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


VULGAR_FRACTIONS = {"¼": ("1", "4"), "½": ("1", "2"), "¾": ("3", "4"), "⅐": ("1", "7"), "⅑": ("1", "9"),
                    "⅒": ("1", "10"), "⅓": ("1", "3"), "⅔": ("2", "3"), "⅕": ("1", "5"), "⅖": ("2", "5"),
                    "⅗": ("3", "5"), "⅘": ("4", "5"), "⅙": ("1", "6"), "⅚": ("5", "6"), "⅛": ("1", "8"),
                    "⅜": ("3", "8"), "⅝": ("5", "8"), "⅞": ("7", "8")}
"""The vulgar fractions of Unicode 17.0 `UnicodeData.txt` with a numerator above zero, as their decompositions
give them: `00BD;VULGAR FRACTION ONE HALF;...;<fraction> 0031 2044 0032`."""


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


@dataclass(frozen=True)
class Decade:
    """`1980s`, `1900s`, `'80s`: a decade, a year from 1000 to 2099 that ends in 0, or an apostrophe and its last two
    digits, with a plural `s`."""
    name: str = "decade"
    form: Form = Form.YEAR

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return join_ranges(self._decades(text, request), text, request)

    def _decades(self, text: str, request: Request) -> Iterator[Span]:
        """A decade right after a currency sign, as in `$1980s`, and a decade of a thousand, as in `2000s`, which
        no source reads, stay as written."""
        for match in re.finditer(request.data["patterns"]["decade"], fold_digits(text)):
            start, end = match.span()
            if is_bounded(text, start, end) and one_digit_set(text[start:end]):
                digits = match.group(3) or match.group(1) + match.group(2)
                if start and unicodedata.category(text[start - 1]) == "Sc":
                    start -= 1
                    keep = True
                else:
                    keep = digits.endswith("000")
                yield Span(start, end, Form.YEAR, FrozenMap({"digits": digits, "suffix": "s"}),
                           recognizer=self.name, keep=keep)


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
    """`March 12, 2024`, `12th of March 2024`, `March 2024`: a date with a month name."""
    name: str = "date_named"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        patterns = request.data["patterns"]
        symbols = request.data["symbols"]
        folded = fold_digits(text)
        for key, order in (("date_month_day", "MDY"), ("date_day_month", "DMY"), ("date_month_year", "MY")):
            for match in re.finditer(patterns[key], folded):
                start, end = match.span()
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
                if month_name not in request.data["months"]:
                    if day is None or year is None:
                        continue
                    month_name = month_name.capitalize()
                month = request.data["months"].index(month_name) + 1
                year_value = int(year) if year is not None else None
                if day is not None and not is_valid(year_value, month, int(day)):
                    continue
                yield mark_article(Span(start, end, Form.DATE,
                                        FrozenMap({"year": year_value, "month": month,
                                                   "day": int(day) if day else None,
                                                   "written_order": "DMY" if order == "DMY" else "MDY",
                                                   "month_written": "name", "era": ""}),
                                        recognizer=self.name), text, request)


LANGUAGE = LanguageSpec(
    code="en",
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], SHARED["electronic"], Telephone(declines=True), SHARED["color"], SHARED["idiom"],
                 DateNamed(),
                 EnglishDateNumeric(), SHARED["time_clock"],
                 Telephone(),
                 VulgarFraction(), SHARED["money"], SHARED["kept_money"], SHARED["percent"], SHARED["measure"], Decade(), Year(),
                 SHARED["expression"], SHARED["fraction"], SHARED["range"], OrdinalMark(accept=ordinal_suffix_fits),
                 Roman(), SHARED["abbreviation"],
                 SHARED["letters"], SHARED["decimal"], SHARED["cardinal"], SHARED["emoji"], SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.COLOR: speak_color, Form.IDIOM: speak_idiom, Form.DATE: speak_date,
        Form.TIME: speak_time, Form.TELEPHONE: speak_telephone, Form.MONEY: speak_money,
        Form.PERCENT: speak_percent, Form.MEASURE: speak_measure, Form.EXPRESSION: speak_expression,
        Form.FRACTION: speak_fraction, Form.RANGE: speak_range, Form.ORDINAL: speak_ordinal, Form.ROMAN: speak_roman,
        Form.ABBREVIATION: speak_abbreviation, Form.DECIMAL: speak_decimal, Form.CARDINAL: speak_cardinal,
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
