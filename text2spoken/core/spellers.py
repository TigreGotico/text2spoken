"""Number spellers: one interface and three implementations (design.md#design-5-4).

A speller holds no tag and no option. Each method takes the Request, so one speller serves every variety of
its file. A speller returns words separated by single spaces, with no space at either end.
"""
from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from decimal import Decimal
from functools import cache, lru_cache
from importlib.resources import files
from typing import TYPE_CHECKING, Protocol

from text2spoken.core.language import cldr_locale, language_file, rbnf_locales, resolve
from text2spoken.core.spans import Features
from text2spoken.errors import DeclinedReading
from text2spoken.params import GrammaticalGender, NormalizationParams

if TYPE_CHECKING:
    from unicode_rbnf import RbnfEngine

    from text2spoken.core.language import LanguageSpec, Request


def words(text: str) -> str:
    """Speller output as words separated by single spaces; a comma between words is written style, not a word."""
    return " ".join(text.replace(",", " ").split())


@lru_cache(maxsize=None)
def scale_words(speller: NumberSpeller, tag: str) -> frozenset[str]:
    """The scale nouns that numtag writes after a number, as "milió" and "milions". A thousand of a scale, as in
    "dos mil bilions", adds no noun. The list stops where numtag writes no scale noun."""
    request = resolve(tag, NormalizationParams())
    words = set()
    for power in range(6, DIGIT_BOUND, 3):
        try:
            readings = [speller.cardinal(str(lead * 10 ** power), Features(), request).split() for lead in (1, 2)]
        except DeclinedReading:
            break
        if all(len(reading) == 2 for reading in readings):
            words.update(reading[1] for reading in readings)
        elif any(reading[-1] not in words for reading in readings):
            break
    return frozenset(words)


class NumberSpeller(Protocol):
    def cardinal(self, digits: str, features: Features, request: Request) -> str: ...
    def ordinal(self, digits: str, features: Features, request: Request) -> str: ...
    def year(self, digits: str, features: Features, request: Request) -> str: ...
    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str: ...
    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str: ...


DIGIT_BOUND = 308
"""The longest run of digits that a speller reads. A float holds an integer part of 308 digits, so the decimal path
reads no more. RBNF reads at most 17 digits in `en`.
The bound is below 640, the lowest integer string limit that Python lets a process set, so `int()` reads every run
under the bound in every environment, and the output does not depend on `sys.int_max_str_digits`. Leading zeros do
not count: they are stripped before the check and before `int()`."""


def _significant(digits: str) -> str:
    """The digits with no leading zeros; a run of zeros keeps one, and an empty string stays empty."""
    return digits.lstrip("0") or digits[-1:]


def bounded_integer(digits: str) -> int | None:
    """The value of a run of digits, or None for a run of more than DIGIT_BOUND significant digits. An `int()` of a
    run from the input goes through this check, or reads a run that a pattern or a length test holds to a few
    digits, so its result does not depend on `sys.int_max_str_digits`. Text that is not digits raises."""
    significant = _significant(digits)
    return int(significant) if len(significant) <= DIGIT_BOUND else None


def _integer(digits: str) -> int:
    """The value of a run of digits; a run of more than DIGIT_BOUND significant digits declines."""
    value = bounded_integer(digits)
    if value is None:
        raise DeclinedReading(f"{len(_significant(digits))} digits pass the bound of {DIGIT_BOUND} digits that a "
                              "speller reads")
    return value


class NumtagSpeller:
    """numtag.spell. A value that numtag refuses declines the span. `cases` names the cases that numtag inflects
    in the language; a speller with no cases passes no case. `plural` is the numtag gender of a plural number, for a
    language whose plural has one form for all genders. The key None of `gender_arg` is the gender of a number whose
    features give none."""

    def __init__(self, gender_arg: Mapping[GrammaticalGender | None, str | None], cases: tuple[str, ...] = (),
                 plural: str | None = None):
        self.gender_arg = dict(gender_arg)
        self.cases = cases
        self.plural = plural

    def spellings(self, value: str, features: Features, request: Request, form: str = "cardinal", **kwargs):
        """All the spellings of numtag, the standard one first."""
        from numtag import InvalidNumberError, OutOfRangeError, UnsupportedLanguageError, spell
        gender = self.plural if self.plural and features.number == "plural" else self.gender_arg.get(features.gender)
        case = features.case if gender and features.case in self.cases else None
        try:
            return spell(value, request.tag, form=form, gender=gender, case=case, scale=request.params.scale,
                         **kwargs)
        except (UnsupportedLanguageError, InvalidNumberError, OutOfRangeError) as error:
            raise DeclinedReading(f"numtag reads no {form} of {len(value)} characters in {request.tag}: "
                                  f"{error}") from error

    def _spell(self, value: str, features: Features, request: Request, form: str = "cardinal", **kwargs) -> str:
        return words(self.spellings(value, features, request, form, **kwargs)[0].text)

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self._spell(str(_integer(digits)), features, request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return self._spell(str(_integer(digits)), features, request, "ordinal")

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The decimals as one number, with their written zeros: `1.80` reads eighty."""
        return self._spell(f"{_integer(integer or '0')}.{fraction}", features, request, decimals="number",
                           places=len(fraction))

    def decimal_in_parts(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The decimals as a whole part and a fraction: "16,725" reads sixteen units and 725 thousandths."""
        return self._spell(f"{_integer(integer or '0')}.{fraction}", features, request, decimals="fraction",
                           places=len(fraction))

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        return self._spell(f"{_integer(numerator)}/{_integer(denominator)}", features, request)


class CoreNumtagSpeller(NumtagSpeller):
    """numtag for a language with no file. A cardinal or a decimal above `maximum`, the largest cardinal of numtag, reads
    through `rbnf`, and declines when RBNF does not read the language. A decimal reads its digits one by one, with the
    zeros at its end."""

    def __init__(self, gender_arg: Mapping[GrammaticalGender | None, str | None], cases: tuple[str, ...], maximum: int,
                 rbnf: RbnfSpeller | None):
        super().__init__(gender_arg, cases)
        self.maximum = maximum
        self.rbnf = rbnf

    def _writer(self, integer: str) -> RbnfSpeller | None:
        """The RBNF speller for a number above the maximum of numtag, or None where numtag reads the number."""
        return self.rbnf if _integer(integer or "0") > self.maximum else None

    def spellings(self, value: str, features: Features, request: Request, form: str = "cardinal", **kwargs):
        return super().spellings(value, features, replace(request, tag=numtag_tag(request.tag)), form, **kwargs)

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        if rbnf := self._writer(digits):
            return rbnf.cardinal(digits, features, request)
        return self._count(str(_integer(digits)), features, request)

    def _count(self, value: str, features: Features, request: Request) -> str:
        """A whole number. numtag has the variants of `COUNT_VARIANT` only with no gender."""
        variant = None if features.gender else count_variant(request.language.code)
        return self._spell(value, features, request, variant=variant)

    def attributive(self, sign: str, digits: str, request: Request) -> str:
        """The cardinal before a noun of `attributive_nouns`, as mt "ħames" for "ħamsa"."""
        return self._spell(f"{sign}{_integer(digits)}", Features(), request, variant="attributive")

    def year(self, digits: str, features: Features, request: Request) -> str:
        """The `year` form of numtag, which a language gives in `numtag.capabilities`."""
        return self._spell(str(_integer(digits)), features, request, "year")

    def negative_cardinal(self, digits: str, features: Features, request: Request) -> str:
        """The cardinal of minus the number. Zero declines, and so does a reading equal to the reading of the number,
        because then the sign is not read. CLDR joins the minus word with U+200B in th, lo, km and my, so a word
        count does not show the sign."""
        number = _integer(digits)
        if number == 0:
            raise DeclinedReading("minus zero has no sign word")
        if rbnf := self._writer(digits):
            return rbnf.negative_cardinal(digits, features, request)
        spoken = self._count(f"-{number}", features, request)
        if spoken == self.cardinal(digits, features, request):
            raise DeclinedReading(f"numtag reads no minus in {request.tag}")
        return spoken

    def _decimal(self, sign: str, integer: str, fraction: str, features: Features, request: Request) -> str:
        return self._spell(f"{sign}{_integer(integer or '0')}.{fraction}", features, request, decimals="digits",
                           places=len(fraction))

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        if rbnf := self._writer(integer):
            return rbnf.decimal(integer, fraction, features, request)
        return self._decimal("", integer, fraction, features, request)

    def negative_decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The decimal of minus the number, which declines when the sign is not read."""
        if rbnf := self._writer(integer):
            return rbnf.negative_decimal(integer, fraction, features, request)
        spoken = self._decimal("-", integer, fraction, features, request)
        if spoken == self.decimal(integer, fraction, features, request):
            raise DeclinedReading(f"numtag reads no minus in {request.tag}")
        return spoken


@cache
def numtag_tag(tag: str) -> str:
    """The numtag lexicon of the language and its script, as `sr-Latn` for `sr-ME` and `sr-Latn-BA`, or the tag when
    numtag has no lexicon for the script. A tag with no script takes `linguatag.likely_script`."""
    import linguatag
    import numtag

    parsed = linguatag.parse_tag(tag)
    name = f"{parsed.language}-{parsed.script or linguatag.likely_script(tag)}"
    return name if name in numtag.writer_languages() else tag


@cache
def attributive_nouns(code: str) -> frozenset[str]:
    """The nouns of `data/attributive_nouns.json` for a language code, when numtag writes its `attributive` variant."""
    forms = numtag_forms(code)
    if forms is None or "attributive" not in forms["cardinal"].get("names", ()):
        return frozenset()
    table = json.loads((files("text2spoken") / "data" / "attributive_nouns.json").read_text(encoding="utf-8"))
    return frozenset(table["nouns"].get(code, {"words": ()})["words"])


COUNT_GENDER = {"bg": "masculine"}
"""The numtag gender of a whole number whose noun gives no gender, for a language with no file. A Bulgarian number that
counts no noun is neuter ("две", CLDR bg.xml `%spellout-numbering`, numtag#936), and a masculine noun such as "лев"
takes "два": ИБЕ БАН, «Езикови справки», prints "триста и два лева". The masculine is named here, so the reading does
not depend on the default of numtag."""


DECIMAL_GENDER = {"bg": "neuter"}
"""The numtag gender of a decimal, for a language with no file. The Bulgarian whole part counts the neuter "цяло":
P. Kancheva, «Числително име», Medical University Sofia, 2016, prints "две цяло и триста шестдесет и пет"."""


COUNT_VARIANT = {"sl": "dva"}
"""The numtag variant of a whole number whose noun gives no gender, for a language with no file. A Slovene number that
counts no noun takes "dve" (numtag#937), and a masculine noun such as "evro" takes "dva". The masculine of numtag does not
fit here, because it also changes 1, 3 and 4 ("en", "trije", "štirje")."""


@cache
def count_variant(code: str) -> str | None:
    """The name in `COUNT_VARIANT`, or None when the installed numtag does not write that variant."""
    name = COUNT_VARIANT.get(code)
    return name if name and name in numtag_forms(code)["cardinal"].get("names", ()) else None


RBNF_FORMS = {"he": frozenset({"ordinal"})}
"""The forms that CLDR RBNF reads though numtag writes the language: numtag writes the Hebrew ordinals 1 to 10
only, and RBNF reads them all."""


@cache
def numtag_forms(code: str) -> Mapping[str, Mapping] | None:
    """The forms that numtag writes for a language code and that numtag reads, from `numtag.capabilities`, or None
    when numtag has no writer for the language."""
    import numtag

    if code not in numtag.writer_languages():
        return None
    return {name: form for name, form in numtag.capabilities(code)["forms"].items()
            if name not in RBNF_FORMS.get(code, ())}


@lru_cache(maxsize=None)
def rbnf_engine(locale: str) -> RbnfEngine:
    """The RBNF engine of a CLDR locale id; an engine with no rule sets is refused."""
    from unicode_rbnf import RbnfEngine

    engine = RbnfEngine.for_language(locale)
    if not engine.rulesets:
        raise LookupError(f"the RBNF locale {locale!r} has no rule sets")
    return engine


@cache
def rbnf_bound(locale: str, name: str) -> int | None:
    """The first number whose magnitude a rule set has no rule for, or None. RBNF reads past the last rule through
    that rule, and a quotient there reaches the radix: sr spellout-ordinal ends at 400 and reads 2000 двадесетстоти."""
    from unicode_rbnf.engine import SubRulePart, SubType

    rules = rbnf_engine(locale).rulesets[name].numeric_rules
    value = max(rules)
    last = rules[value]
    if not any(isinstance(part, SubRulePart) and part.type == SubType.QUOTIENT for part in last.parts):
        return None
    divisor = 1
    while divisor * last.radix <= value:
        divisor *= last.radix
    return divisor * last.radix


_WORD_BREAK = re.compile("([ \u00a0\u200b]+)")
"""A space, a no-break space, or a zero-width space, which the Lao rules of CLDR write between the parts of a
number."""


@cache
def rbnf_corrections() -> dict[str, dict[str, str]]:
    """The cited corrections of `data/rbnf_corrections.json`, by language: each wrong word of the CLDR RBNF data and
    its right word (design.md#design-5-4). The core keeps every such correction in this one table, never in a language
    file. The dict is shared, so a caller does not change it."""
    table = json.loads((files("text2spoken") / "data" / "rbnf_corrections.json").read_text(encoding="utf-8"))
    by_language: dict[str, dict[str, str]] = {}
    for row in table["corrections"]:
        by_language.setdefault(row["language"], {})[row["wrong"]] = row["right"]
    return by_language


def corrected(text: str, locale: str) -> str:
    """RBNF output of a CLDR locale, with each word that `rbnf_corrections` holds for its language replaced."""
    table = rbnf_corrections().get(locale.split("_")[0])
    if not table:
        return text
    return "".join(table.get(part, part) for part in _WORD_BREAK.split(text))


class RbnfSpeller:
    """unicode_rbnf, with explicit rule set names. The output passes through `corrected`.

    It reads integers, and decimals when `decimal` names the rule set that holds the `x.x` rule. With no such rule
    set, a decimal raises NotImplementedError."""

    def __init__(self, cardinal: Mapping[Features, str], ordinal: Mapping[Features, str],
                 year: str = "spellout-numbering-year", decimal: str | None = None):
        for name, table in (("cardinal", cardinal), ("ordinal", ordinal)):
            if Features() not in table:
                raise ValueError(f"the {name} map of an RbnfSpeller needs an entry for Features()")
        self.cardinal_sets = dict(cardinal)
        self.ordinal_sets = dict(ordinal)
        self.year_set = year
        self.decimal_set = decimal

    @staticmethod
    def rule_set(table: Mapping[Features, str], features: Features) -> str:
        key = Features(gender=features.gender, animacy=features.animacy, case=features.case,
                       numeral_system=features.numeral_system)
        for drop in ("case", "animacy", "numeral_system"):
            if key in table:
                return table[key]
            key = replace(key, **{drop: None})
        return table.get(key, table[Features()])

    @staticmethod
    def locale(request: Request) -> str:
        locale = cldr_locale(request.tag, rbnf_locales(), request.language)
        if locale is None:
            raise LookupError(f"no RBNF locale for {request.tag!r}")
        return locale

    def _format(self, digits: str, name: str, request: Request, sign: int = 1) -> str:
        return self._spell(sign * _integer(digits), f"{len(digits)} digits", name, request)

    def _spell(self, number: int | Decimal, size: str, name: str, request: Request) -> str:
        from unicode_rbnf.engine import NoRuleForNumberError

        locale = self.locale(request)
        bound = rbnf_bound(locale, name)
        if bound is not None and abs(number) >= bound:
            raise DeclinedReading(f"{name} of {locale} has no rule for a number of {size}")
        try:
            result = rbnf_engine(locale).format_number(number, ruleset_names=[name])
        except (NoRuleForNumberError, ArithmeticError) as error:  # 2.5.1 raises decimal.InvalidOperation on a 30-digit ordinal
            raise DeclinedReading(f"no rule of {name} reads a number of {size}") from error
        text = result.text_by_ruleset[name]
        if any(char.isdigit() for char in text):  # unicode-rbnf 2.5.1 writes digits where no rule reads the number
            raise DeclinedReading(f"no rule of {name} reads a number of {size}")
        return words(corrected(text, locale))

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self._format(digits, self.rule_set(self.cardinal_sets, features), request)

    def negative_cardinal(self, digits: str, features: Features, request: Request) -> str:
        """The cardinal of minus the number, through the `-x` rule of the cardinal rule set, which places the sign
        word and its space. A rule set with no `-x` rule declines. Zero declines too, because RBNF reads `-0` as
        zero, with no sign word."""
        if _integer(digits) == 0:
            raise DeclinedReading("the -x rule of RBNF reads no minus zero")
        return self._format(digits, self.rule_set(self.cardinal_sets, features), request, sign=-1)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        return self._format(digits, self.rule_set(self.ordinal_sets, features), request)

    def year(self, digits: str, features: Features, request: Request) -> str:
        return self._format(digits, self.year_set, request)

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The decimal through the `x.x` rule of `decimal_set`, which writes the word of the decimal mark and the
        digits after it."""
        return self._decimal(integer, fraction, request, sign=1)

    def negative_decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The decimal of minus the number, through the `-x` rule that `decimal_set` finds and its `x.x` rule."""
        return self._decimal(integer, fraction, request, sign=-1)

    def _decimal(self, integer: str, fraction: str, request: Request, sign: int) -> str:
        """unicode_rbnf picks the `x.x` rule when the float of the number is more than DEFAULT_TOLERANCE from an
        integer, and else reads the integer alone. So a fraction of zeros, as in `3.0`, a fraction too small for
        the tolerance, and an integer part too long for a float to keep the fraction decline."""
        from unicode_rbnf.engine import DEFAULT_TOLERANCE

        if self.decimal_set is None:
            raise NotImplementedError("RbnfSpeller reads integers only")
        if len(fraction) > DIGIT_BOUND:
            raise DeclinedReading(f"{len(fraction)} fraction digits pass the bound of {DIGIT_BOUND} digits that a "
                                  "speller reads")
        value = Decimal(f"{_integer(integer or '0')}.{fraction}")
        if abs(float(value) - round(float(value))) <= DEFAULT_TOLERANCE:
            raise DeclinedReading(f"RBNF reads the decimal {len(integer)}.{len(fraction)} digits as an integer")
        return self._spell(sign * value, f"{len(integer)}.{len(fraction)} digits", self.decimal_set, request)

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        raise NotImplementedError("RbnfSpeller reads integers and decimals only")


#: The CLDR RBNF rule set that reads a plain cardinal: the first of these that the locale has.
CARDINAL_RULE_SETS = ("spellout-cardinal", "spellout-cardinal-masculine", "spellout-numbering")


@lru_cache(maxsize=128)
def cardinal_digit_words(tag: str, language: LanguageSpec) -> tuple[str, ...] | None:
    """The cardinal of each digit from 0 to 9 by numtag for a language that it writes, else by the CLDR RBNF rule set
    `spellout-numbering`. UTS #35, Part 3, "Rule-Based Number Formatting", names that rule set
    "the default used when there is no context for the number. Usually this is used for counting without reference
    to a noun". Zero reads as the plain cardinal of the locale reads 0: the `zh` rule set `spellout-numbering` writes
    the digit sign 〇, and its cardinal writes the word 零. A tag that numtag does not write, as a spoken lect of
    Arabic, reads the words of its language code. None when neither reads all ten, or a reading holds a digit."""
    if numtag_forms(language.code) is not None:
        from numtag import UnsupportedLanguageError, spell
        try:
            spoken = tuple(words(spell(str(digit), numtag_tag(tag))[0].text) for digit in range(10))
        except UnsupportedLanguageError:
            spoken = tuple(words(spell(str(digit), language.code)[0].text) for digit in range(10))
    else:
        locale = cldr_locale(tag, rbnf_locales(), language)
        engine = None if locale is None else rbnf_engine(locale)
        if engine is None or "spellout-numbering" not in engine.rulesets:
            return None
        cardinal = next(name for name in CARDINAL_RULE_SETS if name in engine.rulesets)
        spoken = tuple(words(corrected(engine.format_number(digit, ruleset_names=[rule_set])
                                       .text_by_ruleset[rule_set], locale))
                       for digit, rule_set in enumerate([cardinal, *["spellout-numbering"] * 9]))
    if not all(spoken) or any(char.isdigit() for word in spoken for char in word):
        return None
    return spoken


def spell_digits(digits: str, request: Request) -> str:
    """The digits one by one, by the `digit_words` of the language."""
    return DigitSpeller(request.data["digit_words"]).cardinal(digits, Features(), request)


class DigitSpeller:
    """One word per digit, from a table in the language file."""

    def __init__(self, digit_words: Sequence[str]):
        if len(digit_words) != 10:
            raise ValueError("a DigitSpeller needs one word for each of the ten digits")
        self.digit_words = tuple(digit_words)

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return " ".join(self.digit_words[int(d)] for d in digits)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        raise NotImplementedError("DigitSpeller reads digit strings only")

    def year(self, digits: str, features: Features, request: Request) -> str:
        raise NotImplementedError("DigitSpeller reads digit strings only")

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        raise NotImplementedError("DigitSpeller reads digit strings only")

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        raise NotImplementedError("DigitSpeller reads digit strings only")
