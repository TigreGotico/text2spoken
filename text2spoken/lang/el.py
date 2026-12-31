"""Greek: el-GR.

The module reads cardinals, percentages, fractions, numeric dates, and the hour and the day of the month after
a weekday name. Cardinals come from the CLDR RBNF rule sets of `el`, and a number takes the gender and the case of
the noun that it counts: the nouns come from `data/wiktionary/el_nouns.json`, and `articles`, `case_words`,
`halves`, `hour_phrases`, `month_names` and `weekdays` hold the other words.

A number with no noun reads the neuter, and `default_gender` changes it.

The rules and their sources are in docs/languages/el.md.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib.resources import files

from text2spoken.core.language import LanguageSpec, Request, Variety
from text2spoken.core.recognizers import (GAPS, SHARED, OrdinalStop, _free_before, numbers_in, signed,
                                          speak_lexicon, written_shapes)
from text2spoken.core.spans import (FIELDS, Features, Recognizer, Span, SpanContext, clause_breaks, clause_window,
                                    context_words)
from text2spoken.core.spellers import RbnfSpeller
from text2spoken.core.tokens import Token
from text2spoken.errors import DeclinedReading
from text2spoken.params import OPTIONS, FrozenMap, Form, GrammaticalGender, freeze

M, F, N = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE, GrammaticalGender.NEUTER
NOMINATIVE, ACCUSATIVE, GENITIVE = "nominative", "accusative", "genitive"
MASCULINE, FEMININE, NEUTER = M.value, F.value, N.value

_HUNDREDS = ("διακόσι", "τριακόσι", "τετρακόσι", "πεντακόσι", "εξακόσι", "επτακόσι", "οκτακόσι", "εννιακόσι")

DATA = freeze({
    **written_shapes(),
    "number_marks": {"Latn": [{"decimal": ",", "group": "."}]},
    "sign_words": {"-": "μείον"},
    "decimal_word": "κόμμα",
    "percent": {**written_shapes()["percent"], "word": "τοις εκατό"},
    "months": ["Ιανουαρίου", "Φεβρουαρίου", "Μαρτίου", "Απριλίου", "Μαΐου", "Ιουνίου", "Ιουλίου", "Αυγούστου",
               "Σεπτεμβρίου", "Οκτωβρίου", "Νοεμβρίου", "Δεκεμβρίου"],
    "half": {
        MASCULINE: {NOMINATIVE: "μισός", ACCUSATIVE: "μισό", GENITIVE: "μισού"},
        FEMININE: {NOMINATIVE: "μισή", ACCUSATIVE: "μισή", GENITIVE: "μισής"},
        NEUTER: {NOMINATIVE: "μισό", ACCUSATIVE: "μισό", GENITIVE: "μισού"},
    },
    "fraction_names": {"3": ["τρίτο", "τρίτα"], "4": ["τέταρτο", "τέταρτα"], "5": ["πέμπτο", "πέμπτα"],
                       "6": ["έκτο", "έκτα"], "7": ["έβδομο", "έβδομα"], "8": ["όγδοο", "όγδοα"],
                       "9": ["ένατο", "ένατα"], "10": ["δέκατο", "δέκατα"], "11": ["ενδέκατο", "ενδέκατα"],
                       "12": ["δωδέκατο", "δωδέκατα"], "20": ["εικοστό", "εικοστά"], "60": ["εξηκοστό", "εξηκοστά"],
                       "70": ["εβδομηκοστό", "εβδομηκοστά"], "80": ["ογδοηκοστό", "ογδοηκοστά"],
                       "100": ["εκατοστό", "εκατοστά"]},
    "halves": {
        "1": {MASCULINE: {NOMINATIVE: "ενάμισης", GENITIVE: "ενάμιση"},
              FEMININE: {NOMINATIVE: "μιάμιση", ACCUSATIVE: "μιάμιση", GENITIVE: "μιάμισης"},
              NEUTER: dict.fromkeys((NOMINATIVE, ACCUSATIVE, GENITIVE), "ενάμισι")},
        **{whole: {MASCULINE: dict.fromkeys((NOMINATIVE, ACCUSATIVE, GENITIVE), other),
                   FEMININE: dict.fromkeys((NOMINATIVE, ACCUSATIVE, GENITIVE), other),
                   NEUTER: {NOMINATIVE: neuter, ACCUSATIVE: neuter, GENITIVE: other}}
           for whole, other, neuter in (
               ("2", "δυόμισι", "δυόμισι"), ("3", "τρεισήμισι", "τριάμισι"), ("4", "τεσσερισήμισι", "τεσσεράμισι"),
               ("5", "πεντέμισι", "πεντέμισι"), ("6", "εξίμισι", "εξίμισι"), ("7", "επτάμισι", "επτάμισι"),
               ("8", "οκτώμισι", "οκτώμισι"), ("9", "εννεάμισι", "εννεάμισι"), ("10", "δεκάμισι", "δεκάμισι"),
               ("11", "εντεκάμισι", "εντεκάμισι"), ("12", "δωδεκάμισι", "δωδεκάμισι"),
               ("13", "δεκατρεισήμισι", "δεκατριάμισι"), ("14", "δεκατεσσερισήμισι", "δεκατεσσεράμισι"),
               ("15", "δεκαπεντέμισι", "δεκαπεντέμισι"), ("16", "δεκαεξίμισι", "δεκαεξίμισι"),
               ("17", "δεκαεπτάμισι", "δεκαεπτάμισι"), ("18", "δεκαοκτώμισι", "δεκαοκτώμισι"),
               ("19", "δεκαεννεάμισι", "δεκαεννεάμισι"), ("20", "εικοσίμισι", "εικοσίμισι"))},
    },
    "leads": {},
    "case_words": {
        ACCUSATIVE: {"ένας": "έναν", "χίλιοι": "χίλιους", **{f"{h}οι": f"{h}ους" for h in _HUNDREDS}},
        GENITIVE: {"ένας": "ενός", "ένα": "ενός", "μία": "μιας", "τρεις": "τριών", "τρία": "τριών",
                   "τέσσερις": "τεσσάρων", "τέσσερα": "τεσσάρων", "δεκατρείς": "δεκατριών", "δεκατρία": "δεκατριών",
                   "δεκατέσσερις": "δεκατεσσάρων", "δεκατέσσερα": "δεκατεσσάρων", "χίλιοι": "χιλίων",
                   "χίλιες": "χιλίων", "χίλια": "χιλίων", "χιλιάδες": "χιλιάδων", "εκατομμύριο": "εκατομμυρίου",
                   "εκατομμύρια": "εκατομμυρίων", "δισεκατομμύριο": "δισεκατομμυρίου",
                   "δισεκατομμύρια": "δισεκατομμυρίων", "τρισεκατομμύριο": "τρισεκατομμυρίου",
                   "τρισεκατομμύρια": "τρισεκατομμυρίων",
                   **{f"{h}{end}": h.replace("όσι", "οσί") + "ων" for h in _HUNDREDS for end in ("οι", "ες", "α")}},
    },
    "articles": {
        "ο": [[MASCULINE, NOMINATIVE]], "η": [[FEMININE, NOMINATIVE]],
        "το": [[NEUTER, NOMINATIVE], [NEUTER, ACCUSATIVE]], "τον": [[MASCULINE, ACCUSATIVE]],
        "τη": [[FEMININE, ACCUSATIVE]], "την": [[FEMININE, ACCUSATIVE]],
        "του": [[MASCULINE, GENITIVE], [NEUTER, GENITIVE]], "της": [[FEMININE, GENITIVE]],
        "οι": [[MASCULINE, NOMINATIVE], [FEMININE, NOMINATIVE]], "τα": [[NEUTER, NOMINATIVE], [NEUTER, ACCUSATIVE]],
        "τους": [[MASCULINE, ACCUSATIVE]], "τις": [[FEMININE, ACCUSATIVE]],
        "των": [[MASCULINE, GENITIVE], [FEMININE, GENITIVE], [NEUTER, GENITIVE]],
        "στο": [[NEUTER, ACCUSATIVE]], "στον": [[MASCULINE, ACCUSATIVE]], "στη": [[FEMININE, ACCUSATIVE]],
        "στην": [[FEMININE, ACCUSATIVE]], "στου": [[MASCULINE, GENITIVE], [NEUTER, GENITIVE]],
        "στης": [[FEMININE, GENITIVE]], "στα": [[NEUTER, ACCUSATIVE]], "στους": [[MASCULINE, ACCUSATIVE]],
        "στις": [[FEMININE, ACCUSATIVE]], "στων": [[MASCULINE, GENITIVE], [FEMININE, GENITIVE], [NEUTER, GENITIVE]],
    },
    "number_links": ["ή", "έως", "ως", "μέχρι", "με", "και"],
    "walk_adverbs": ["ακόμη", "ακόμα"],
    "pronoun_adjectives": {
        "άλλος": [[MASCULINE, NOMINATIVE]], "άλλου": [[MASCULINE, GENITIVE], [NEUTER, GENITIVE]],
        "άλλο": [[MASCULINE, ACCUSATIVE], [NEUTER, NOMINATIVE], [NEUTER, ACCUSATIVE]],
        "άλλοι": [[MASCULINE, NOMINATIVE]], "άλλους": [[MASCULINE, ACCUSATIVE]],
        "άλλων": [[MASCULINE, GENITIVE], [FEMININE, GENITIVE], [NEUTER, GENITIVE]],
        "άλλη": [[FEMININE, NOMINATIVE], [FEMININE, ACCUSATIVE]], "άλλης": [[FEMININE, GENITIVE]],
        "άλλες": [[FEMININE, NOMINATIVE], [FEMININE, ACCUSATIVE]], "άλλα": [[NEUTER, NOMINATIVE], [NEUTER, ACCUSATIVE]],
    },
    "hour_phrases": [["η", "ώρα"], ["και", "μισή"], ["και", "#", "λεπτά"], ["και", "#", "λεπτό"]],
    "weekdays": ["κυριακή", "δευτέρα", "τρίτη", "τετάρτη", "πέμπτη", "παρασκευή", "σάββατο"],
    "month_names": ["ιανουαρίου", "φεβρουαρίου", "μαρτίου", "απριλίου", "μαΐου", "ιουνίου", "ιουλίου", "αυγούστου",
                    "σεπτεμβρίου", "οκτωβρίου", "νοεμβρίου", "δεκεμβρίου", "ιαν", "φεβ", "μαρ", "απρ", "μαΐ", "ιουν",
                    "ιουλ", "αυγ", "σεπ", "οκτ", "νοε", "δεκ"],
})

GENDER_ORDER = (M, F, N)
CASE_ORDER = (NOMINATIVE, ACCUSATIVE, GENITIVE)
ADJECTIVE_WALK = 2
"""The adjectives that may stand between a number and its noun."""
NUMBER = re.compile(r"[0-9]{1,3}(?:[.][0-9]{3})+|[0-9]+")
"""A number among the words after a number: digits, or groups of three digits after the full stop of `number_marks`."""
NO_TONOS = str.maketrans("άέήίόύώΐΰ", "αεηιουωϊϋ")
VOWELS = re.compile("[αεηιουωϊϋ]+")


class GreekSpeller:
    """The RBNF `el` cardinal of a gender, with the case words of `case_words`. The accusative words are masculine
    words only; the genitive words serve each gender."""

    def __init__(self):
        self.rbnf = RbnfSpeller(
            cardinal={Features(): "spellout-numbering", Features(gender=M): "spellout-cardinal-masculine",
                      Features(gender=F): "spellout-cardinal-feminine", Features(gender=N): "spellout-cardinal-neuter"},
            ordinal={Features(): "spellout-ordinal-neuter", Features(gender=M): "spellout-ordinal-masculine",
                     Features(gender=F): "spellout-ordinal-feminine", Features(gender=N): "spellout-ordinal-neuter"})

    @staticmethod
    def _respell(words: str, features: Features, request: Request) -> str:
        if features.case == GENITIVE or (features.case == ACCUSATIVE and features.gender == M):
            table = request.data["case_words"][features.case]
            return " ".join(table.get(word, word) for word in words.split())
        return words

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self._respell(self.rbnf.cardinal(digits, Features(gender=features.gender), request), features, request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return self._respell(self.rbnf.ordinal(digits, Features(gender=features.gender), request), Features(),
                             request)

    def year(self, digits: str, features: Features, request: Request) -> str:
        raise NotImplementedError("the Greek file reads no year")

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The RBNF rule `x.x: << κόμμα >>`: the integer, `decimal_word` and each written digit."""
        digits = " ".join(self.cardinal(digit, features, request) for digit in fraction)
        return f"{self.cardinal(integer, features, request)} {request.data['decimal_word']} {digits}"

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        """A half in the gender and case of `features`, as μισή; any other fraction as the neuter numerator and the
        name of `fraction_names`, as "ένα τρίτο" and "δύο τρίτα"."""
        numerator, denominator = str(int(numerator)), str(int(denominator))
        if denominator == "2":
            gender = (features.gender or N).value
            return request.data["half"][gender][features.case or NOMINATIVE]
        singular, plural = request.data["fraction_names"][denominator]
        count = self.cardinal(numerator, Features(gender=N, case=NOMINATIVE), request)
        return f"{count} {singular if numerator == '1' else plural}"


SPELLER = GreekSpeller()

Reading = frozenset[tuple[str, str]]
"""The (gender, case) pairs that a word may have."""


@lru_cache(maxsize=1)
def _word_list() -> dict:
    path = files("text2spoken") / "data" / "wiktionary" / "el_nouns.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _readings(table: dict) -> dict[str, Reading]:
    """Each form with its readings, and each form of more than one vowel group also with no accent, as text in
    capitals writes it; a form with no accent of its own keeps its readings."""
    found: dict[str, set[tuple[str, str]]] = {}
    for gender, by_case in table.items():
        for case, forms in by_case.items():
            for form in forms:
                found.setdefault(form, set()).add((gender, case))
    bare: dict[str, set[tuple[str, str]]] = {}
    for form, pairs in found.items():
        key = form.translate(NO_TONOS)
        if key not in found and len(VOWELS.findall(key)) > 1:
            bare.setdefault(key, set()).update(pairs)
    return {form: frozenset(pairs) for form, pairs in (bare | found).items()}


@lru_cache(maxsize=1)
def noun_readings() -> dict[str, Reading]:
    """The gender and the case of each noun form of `data/wiktionary/el_nouns.json`."""
    return _readings(_word_list()["nouns"])


@lru_cache(maxsize=1)
def adjective_readings() -> dict[str, Reading]:
    """The gender and the case of each adjective form of `data/wiktionary/el_nouns.json`."""
    return _readings(_word_list()["adjectives"])


def phrase_after(after: Sequence[str], data: FrozenMap, singular: bool) -> tuple[Reading | None, bool]:
    """The genders and cases that the words after a number give, and whether a month name follows it. The walk skips
    a word of `number_links` with the number after it, a word of `walk_adverbs`, and up to `ADJECTIVE_WALK`
    adjectives; a noun form ends it, unless it is also an adjective that agrees with the noun or adjective after it.
    Unless the number is `singular`, a genitive reading counts only in a form in -ων."""
    nouns, adjectives = noun_readings(), adjective_readings()
    words = [word.lower() for word in after]
    found: Reading | None = None
    walked = 0
    index = 0
    while index < len(words):
        word = words[index]
        if word in data["month_names"]:
            return frozenset({(FEMININE, NOMINATIVE)}), True
        if any(len(phrase) <= len(words) - index
               and all(w == p or (p == "#" and NUMBER.fullmatch(w)) for w, p in zip(words[index:], phrase))
               for phrase in data["hour_phrases"]):
            return frozenset({(FEMININE, NOMINATIVE)}), False
        if word in data["number_links"] and index + 1 < len(words) and NUMBER.fullmatch(words[index + 1]):
            index += 2
            continue
        if word in data["walk_adverbs"]:
            index += 1
            continue
        genitive = singular or word.translate(NO_TONOS).endswith("ων")
        noun = frozenset(p for p in nouns.get(word, ()) if genitive or p[1] != GENITIVE)
        adjective = frozenset(p for p in adjectives.get(word) or data["pronoun_adjectives"].get(word, ())
                              if genitive or p[1] != GENITIVE)
        following = words[index + 1] if index + 1 < len(words) else ""
        agrees = adjective & (nouns.get(following, frozenset()) | adjectives.get(following, frozenset()))
        if word in nouns and not (agrees and walked < ADJECTIVE_WALK):
            return noun or None, False
        if adjective and walked < ADJECTIVE_WALK:
            found = adjective if found is None else (found & adjective) or found
            walked += 1
            index += 1
            continue
        break
    return found, False


def choose(readings: Reading, default: GrammaticalGender) -> Features:
    """One gender and case of the open ones: the default gender when it is one of them, else the first of
    `GENDER_ORDER`, and the first case of `CASE_ORDER` that the gender has."""
    genders = {gender for gender, _ in readings}
    gender = default.value if default.value in genders else next(g.value for g in GENDER_ORDER if g.value in genders)
    case = next(c for c in CASE_ORDER if (gender, c) in readings)
    return Features(gender=GrammaticalGender(gender), case=case)


def number_features(context: SpanContext, singular: bool) -> tuple[Features, bool]:
    """The gender and case of a number, from the noun phrase around it, and whether it is a day of the month: a
    month name follows it, or a weekday name stands before it and no noun follows."""
    if context.hint is not None:
        return context.hint, False
    request = context.request
    default = request.params.default_gender.get(request.language.code) or request.language.default_gender
    data = request.data
    after, month = phrase_after(context.after, data, singular)
    before = context.before[-1].lower() if context.before else ""
    if after is None and before in data["weekdays"]:
        after, month = frozenset({(FEMININE, NOMINATIVE)}), True
    article = data["articles"].get(before)
    if article is not None:
        pairs = frozenset(map(tuple, article))
        genders = {gender for gender, _ in pairs}
        agreeing = frozenset(pair for pair in after or () if pair[0] in genders)
        after = ((after or frozenset()) & pairs) or agreeing or frozenset((gender, NOMINATIVE) for gender in genders)
    if after is None:
        return Features(gender=default, case=NOMINATIVE), month
    return choose(after, default), month


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A cardinal in the gender and case of its noun phrase; day 1 before a month name reads its ordinal."""
    request = context.request
    digits = span.fields["digits"]
    features, month = number_features(context, digits == "1")
    if month and digits == "1":
        words = SPELLER.ordinal(digits, features, request)
    else:
        words = SPELLER.cardinal(digits, features, request)
    return signed(words, span.fields["sign"], request)


KEPT_FIELDS = FrozenMap(dict.fromkeys(FIELDS[Form.CARDINAL], ""))


def kept(span: Span, name: str) -> Span:
    """`span` as a span that keeps its text and guards it from the cardinal reading (design.md#design-6-1)."""
    return replace(span, form=Form.CARDINAL, fields=KEPT_FIELDS, recognizer=name, keep=True)


def speak_date(span: Span, context: SpanContext) -> str:
    """Day, month name and year: the day in the feminine of ημέρα, day 1 as its ordinal, the month in the genitive
    of `months`, and the year in the neuter."""
    request = context.request
    fields = span.fields
    day = str(fields["day"])
    if day == "1":
        day_words = SPELLER.ordinal(day, Features(gender=F), request)
    else:
        day_words = SPELLER.cardinal(day, Features(gender=F, case=NOMINATIVE), request)
    year = SPELLER.cardinal(str(fields["year"]), Features(gender=N, case=NOMINATIVE), request)
    return f"{day_words} {request.data['months'][fields['month'] - 1]} {year}"


def speak_percent(span: Span, context: SpanContext) -> str:
    """The amount in the neuter, the gender of τοις εκατό, then the word of the `percent` table."""
    request = context.request
    amount = span.fields["amount"]
    neuter = Features(gender=N, case=NOMINATIVE)
    words = (SPELLER.decimal(amount["integer"], amount["fraction"], neuter, request) if amount["fraction"]
             else SPELLER.cardinal(amount["integer"], neuter, request))
    return f"{signed(words, amount['sign'], request)} {request.data['percent']['word']}"


def speak_fraction(span: Span, context: SpanContext) -> str:
    """A fraction in the gender and case of the noun phrase around it, which only a half shows, and a whole number
    and a half as the one word of `halves`."""
    fields = span.fields
    features, _ = number_features(context, int(fields["whole"] or fields["numerator"]) == 1)
    if fields["whole"]:
        words = context.request.data["halves"][fields["whole"]][(features.gender or N).value]
        if (features.case or NOMINATIVE) not in words:
            raise DeclinedReading(f"no word for {fields['whole']} 1/2 in the {features.case}")
        return words[features.case or NOMINATIVE]
    return signed(SPELLER.fraction(fields["numerator"], fields["denominator"], features, context.request),
                  fields["sign"], context.request)


DASHES = ("-", "–", "−")


@dataclass(frozen=True)
class ReadPercent:
    """A number before a percent sign, with no sign or a minus. A per mille sign, a sign before the number and two
    percentages that a dash joins, as `10%-20%`, stay as written: the file has no range word. So
    does a percentage that a word character or a symbol touches from the left, as the fraction recognizer of the core
    decides, because its words would join that character."""
    name: str = "read_percent"
    form: Form = Form.PERCENT

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in SHARED["percent"].find(text, tokens, request):
            amount = span.fields["amount"]
            read = (isinstance(amount, FrozenMap) and amount["integer"]
                    and (not amount["sign"] or amount["sign"] in request.data["sign_words"])
                    and span.fields["sign_position"] == "after" and "%" in text[span.start:span.end]
                    and _free_before(text, span.start, request.data["symbols"])
                    and text[span.end:span.end + 1] not in DASHES
                    and not (span.start > 1 and text[span.start - 1] in DASHES and text[span.start - 2] in "%٪‰"))
            yield span if read else replace(span, keep=True)


@dataclass(frozen=True)
class ListedFraction:
    """A proper fraction whose denominator has a name: 2 and the keys of `fraction_names`, and a whole number of
    `halves` and 1/2. A fraction whose denominator is not 20 or 100 may be a date or a number with a year, so it
    reads only after a neuter article, before a genitive article or noun, or, for 1/2, before a noun. Any other
    fraction and mixed number stays as written."""
    name: str = "listed_fraction"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        spans = list(SHARED["fraction"].find(text, tokens, request))
        if not spans:
            return
        data, nouns = request.data, noun_readings()
        words, breaks = context_words(tokens, request.memo), clause_breaks(text)
        for span in spans:
            fields = span.fields
            numerator, denominator = fields["numerator"], fields["denominator"]
            if fields["whole"]:
                read = fields["whole"] in data["halves"] and numerator == "1" and denominator == "2"
            else:
                before = clause_window(text, words, span.start, span.end, -1, limit=1, breaks=breaks)
                after = [word.lower() for word in clause_window(text, words, span.start, span.end, 1, limit=1,
                                                                breaks=breaks)]
                article = data["articles"].get(before[0].lower(), ()) if before else ()
                readings = (data["articles"].get(after[0]) or nouns.get(after[0], ())) if after else ()
                genitive = {case for _, case in readings} == {GENITIVE}
                read = ((denominator == "2" or denominator in data["fraction_names"])
                        and (denominator in ("20", "100") or any(gender == NEUTER for gender, _ in article) or genitive
                             or (denominator == "2" and after and after[0] in nouns))
                        and (not fields["sign"] or fields["sign"] in data["sign_words"]))
            yield span if read and not span.keep else replace(span, keep=True)


@dataclass(frozen=True)
class Kept:
    """The spans of a shape recognizer, kept as written, as for a language with no file. A span takes the form and
    the fields of the cardinal that it guards, so that it guards the digits also when only `CARDINAL` is on."""
    shape: Recognizer
    form: Form = Form.CARDINAL

    @property
    def name(self) -> str:
        return self.shape.name

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        return (kept(span, self.name) for span in self.shape.find(text, tokens, request))


@dataclass(frozen=True)
class SignedMoney:
    """A number with a sign next to a currency sign, as `-50 €` and `€ -50`, stays as written, as money does."""
    name: str = "signed_money"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        symbols = request.data["currencies"]["Sc"]["symbols"]
        for number in numbers_in(text, request):
            if not number.sign:
                continue
            for gap in GAPS:
                after = number.end + len(gap)
                before = number.start - len(gap) - 1
                if text.startswith(gap, number.end) and text[after:after + 1] in symbols:
                    yield kept(Span(number.start, after + 1, Form.CARDINAL, KEPT_FIELDS), self.name)
                    break
                if before >= 0 and text[before] in symbols and text[before + 1:number.start] == gap:
                    yield kept(Span(before, number.end, Form.CARDINAL, KEPT_FIELDS), self.name)
                    break


SHAPES = (SHARED["money"], SHARED["percent"], SHARED["measure"], SHARED["date_numeric"],
          OrdinalStop(bare_stop=False))

LANGUAGE = LanguageSpec(
    code="el",
    varieties=(Variety("el-GR"),),
    data=DATA,
    recognizers=(SHARED["lexicon"], SHARED["date_numeric"], ReadPercent(), ListedFraction(), *map(Kept, SHAPES),
                 SignedMoney(), SHARED["cardinal"]),
    verbalizers={Form.LEXICON: speak_lexicon, Form.CARDINAL: speak_cardinal, Form.DATE: speak_date,
                 Form.PERCENT: speak_percent, Form.FRACTION: speak_fraction},
    writers=("unicode-rbnf",),
    spellers={Form.CARDINAL: SPELLER, Form.FRACTION: SPELLER, Form.ORDINAL: SPELLER},
    genders=frozenset({M, F, N}),
    default_gender=N,
    context_words=True,
    options={"default_gender": frozenset({"masculine", "feminine", "neuter"})},
    not_applicable=frozenset(OPTIONS) - {"default_gender"},
)
