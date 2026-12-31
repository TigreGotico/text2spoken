"""Say-as `digits`, `telephone`, `characters` and `ordinal` in every language that reads numbers (design section
17.5), over forty language tags from the major language families.

Each expected value comes from numtag or from a CLDR RBNF rule set of unicode_rbnf, which the test calls directly,
with the cited words of data/rbnf_corrections.json. No expected value comes from text2spoken code."""
import json
import logging
import re
import warnings
from pathlib import Path

import numtag
import pytest
from unicode_rbnf import RbnfEngine

from unicode_rbnf.engine import NoRuleForNumberError

from text2spoken import (Form, FrozenMap, GrammaticalGender, NormalizationParams, ParameterNotHonouredWarning, SayAs,
                         UnsupportedParameterError, normalize, supports)

TAGS = ["en-US", "pt-PT", "de-DE", "fr-FR", "es-ES", "it-IT", "nl-NL", "ru-RU", "eu-ES", "el-GR", "ar", "ca-ES",
        "gl-ES", "pl-PL", "tr-TR", "uk-UA", "sv-SE", "da-DK", "fi-FI", "hu-HU", "cs-CZ", "ro-RO", "zh-CN", "ja-JP",
        "ko-KR", "hi-IN", "fa-IR", "he-IL", "sw-KE", "yo-NG", "ha-NG", "tw", "apc", "oc-FR", "vi-VN", "id-ID",
        "cy-GB", "is-IS", "bn-IN", "ta-IN", "et-EE"]
"""Forty-one language tags: the languages with a file, and others with and without a CLDR RBNF locale."""

NO_NUMBERS = frozenset({"yo-NG", "ha-NG", "tw"})
"""Tags with no writer of numtag and no RBNF locale: no word for a digit, so `digits`, `telephone` and
`characters` decline to the plain reading."""

NO_ORDINAL = NO_NUMBERS | {"cy-GB", "bn-IN"}
"""Tags whose say-as `ordinal` declines. RBNF `cy` has no ordinal rule set, and no writer
reads it. The `bn` file reads no ordinal."""

LETTER_NAMES = frozenset({"en-US", "pt-PT", "it-IT", "nl-NL"})
"""Tags whose language file has a `letter_names` table."""

WRITERS = frozenset(name.split("-")[0] for name in numtag.writer_languages())
"""The languages with a numtag writer."""

LEVANTINE_DIGITS = ("صفر", "واحد", "تنين", "تلاتة", "أربعة", "خمسة", "ستة", "سبعة", "تمانية", "تسعة")
"""The Levantine words of 0 to 9, which numtag writes for `apc`."""


RBNF_DIGITS = frozenset({"ca", "ko"})
"""Languages with a writer whose file names each digit by RBNF `spellout-numbering`. The Catalan file names the digit 1
"u", by the `1: u` rule of RBNF `ca`, where the writer writes "un". The Korean file names the digit 0 "공", by the
`0: 공` rule of RBNF `ko`, where the writer writes the cardinal "영"."""


def test_numtag_writes_the_levantine_digits():
    assert tuple(numtag.spell(str(digit), "apc")[0].text for digit in range(10)) == LEVANTINE_DIGITS


def code(tag: str) -> str:
    return tag.split("-")[0]


CORRECTIONS = {(row["language"], row["wrong"]): row["right"] for row in json.loads(
    (Path(__file__).parents[1] / "text2spoken" / "data" / "rbnf_corrections.json").read_text(encoding="utf-8"))[
    "corrections"]}


def rbnf(tag: str, number: int, rule_set: str) -> str:
    text = RbnfEngine.for_language(code(tag)).format_number(number, ruleset_names=[rule_set]).text_by_ruleset[rule_set]
    return "".join(CORRECTIONS.get((code(tag), part), part) for part in re.split("([ \u00a0\u200b]+)", text))


BN_DIGITS = ("শূন্য", "এক", "দুই", "তিন", "চার", "পাঁচ", "ছয়", "সাত", "আট", "নয়")
"""The words of 0 to 9 of the English Wiktionary, "Appendix:Bengali numerals" (oldid 95460450). RBNF has no `bn`."""


def digit_word(tag: str, digit: str) -> str:
    """The cardinal of one digit: the writer of the language, else RBNF `spellout-numbering`, with zero from the
    first plain cardinal rule set of the locale (`spellout-numbering` of `zh` writes the digit sign 〇 for zero)."""
    if code(tag) == "bn":
        return BN_DIGITS[int(digit)]
    if code(tag) in WRITERS and code(tag) not in RBNF_DIGITS:
        return numtag.spell(digit, code(tag))[0].text
    if digit == "0":
        names = RbnfEngine.for_language(code(tag)).rulesets
        return rbnf(tag, 0, next(name for name in ("spellout-cardinal", "spellout-cardinal-masculine",
                                                   "spellout-numbering") if name in names))
    return rbnf(tag, int(digit), "spellout-numbering")


def spelled(tag: str, digits: str) -> str:
    return " ".join(digit_word(tag, digit) for digit in digits)


def native_ordinal(number: int) -> str:
    """The Korean native ordinal of RBNF `spellout-ordinal-native`. The native numerals end at 99, so 100 and up have
    no native ordinal, and the rule set reads none for the test."""
    if number > 99:
        raise NoRuleForNumberError(f"no native ordinal of {number}")
    return rbnf("ko-KR", number, "spellout-ordinal-native")


def writer_ordinal(number: int, tag: str, gender: str | None = None) -> str:
    """The ordinal of a language with no file, by numtag."""
    named = {"gender": gender} if gender else {}
    return numtag.spell(str(number), tag.split("-")[0], form="ordinal", **named)[0].text


def arabic_ordinal(number: int) -> str:
    """The masculine ordinal of numtag, which writes none from 100."""
    if number > 99:
        raise NoRuleForNumberError(f"no Arabic ordinal of {number}")
    return writer_ordinal(number, "ar", "masculine")


ORDINALS = {
    **{tag: lambda number, tag=tag: writer_ordinal(number, tag)
       for tag in ("gl-ES", "pl-PL", "tr-TR", "sv-SE", "cs-CZ", "ro-RO", "oc-FR", "id-ID", "fi-FI", "et-EE", "fa-IR")},
    "hu-HU": lambda number: rbnf("hu-HU", number, "spellout-ordinal"),
    "he-IL": lambda number: rbnf("he-IL", number, "spellout-ordinal-masculine"),
    "ar": arabic_ordinal,
    "el-GR": lambda number: rbnf("el-GR", number, "spellout-ordinal-neuter"),
    "da-DK": lambda number: rbnf("da-DK", number, "spellout-ordinal-common"),
    "hi-IN": lambda number: rbnf("hi-IN", number, "spellout-ordinal-masculine"),
    "ko-KR": native_ordinal,
    **{tag: lambda number, tag=tag: rbnf(tag, number, "spellout-ordinal")
       for tag in ("zh-CN", "ja-JP", "sw-KE", "vi-VN")},
    "ta-IN": {1: "முதலாவது", 3: "மூன்றாவது", 21: "இருபத்தொன்றாவது", 101: "நூற்று ஒன்றாவது"}.__getitem__,
    "is-IS": {1: "fyrsti", 3: "þriðji", 21: "tuttugasti og fyrsti", 101: "hundraðasti og fyrsti"}.__getitem__,
}
"""The source of the ordinal of each tag that no language file reads with an ordinal verbalizer. A language that numtag
writes reads through it, as it reads its cardinals; a language with no numtag ordinal reads through RBNF; the Danish
file reads its ordinals through RBNF (`da.py`). The Korean file reads the native ordinal (`ko.py`). The Greek file
reads a number with no noun in the neuter (`el.py`), and the Arabic file reads its default gender, the masculine
(`ar.py`). With no gender, RBNF `hi`
reads the masculine and RBNF `da` the common gender: neither has an ordinal rule set with no gender.

Tamil: English Wiktionary, Module:number list/data/ta, "முதலாவது", "மூன்றாவது", "இருபத்தொன்றாவது" and "நூற்றொன்றாவது"
(101), with the ending "ஆவது" after the whole numeral; Andronov, A Grammar of Modern and Classical Tamil, 1989, § 49,
p. 88, and p. 94, "irunuuRRu naalu" (204): the parts from 100 up "are frequently spelt separately". Icelandic: Jón
Friðjónsson, A Course in Modern Icelandic, 1978, § 9.6, pp. 122 and 123, "fyrsti", "þriðji", "tuttugasti og fyrsti",
and "110. hundraðasti og tíundi", which 101 follows; § 9.7 gives the masculine nominative in -i."""


def say(text: str, tag: str, value: str, params: NormalizationParams | None = None, **fields) -> str:
    return normalize(text, tag, params, say_as=SayAs(interpret_as=value, **fields))


def reads_again_the_same(spoken: str, tag: str) -> bool:
    """Design section 17.7: a second pass changes nothing, alone and spliced into a sentence."""
    return normalize(spoken, tag) == spoken and normalize(f"Room {spoken} is free.", tag) == f"Room {spoken} is free."


READ = [tag for tag in TAGS if tag not in NO_NUMBERS]


@pytest.mark.parametrize("tag", READ)
@pytest.mark.parametrize("text", ["2024", "007", "1 9"])
def test_digits_read_each_digit_by_its_cardinal(tag, text):
    """Amazon Polly, `digits`: "Spells out each digit individually"."""
    spoken = say(text, tag, "digits")
    expected = " ".join(spelled(tag, run) for run in text.split())
    assert spoken == expected
    assert reads_again_the_same(spoken, tag)


def test_a_korean_digit_reading_writes_zero_as_gong():
    """CLDR RBNF `ko`, `spellout-numbering`: "0: 공;". 표준국어대사전, «공»12: "값이 없는 수. ‘0’으로 표기한다.=영."."""
    assert say("007", "ko-KR", "digits") == "공 공 칠"
    assert say("010-1234-5678", "ko-KR", "telephone") == "공 일 공 일 이 삼 사 오 육 칠 팔"


@pytest.mark.parametrize("tag", READ + ["zh-TW", "yue"])
def test_a_digit_reading_writes_zero_as_the_plain_reading_does(tag):
    """Zero in a digit reading is the word that the plain reading of the language writes for 0. Wiktionary, "〇":
    "Used to express a zero digit in a number"; a phonemizer that reads 零 can leave the sign unread. The French file
    reads a telephone group of an even length in pairs (`fr.py`)."""
    zero = normalize("0", tag)
    assert say("007", tag, "digits").split()[:2] == [zero, zero]
    if tag != "fr-FR":
        assert say("555-0100", tag, "telephone").split()[-2:] == [zero, zero]


@pytest.mark.parametrize("tag", [tag for tag in READ if tag != "fr-FR"])
@pytest.mark.parametrize("text", ["912 345 678", "555-0199", "3981900", "(212) 555-0199", "212 555-0199"])
def test_a_telephone_number_reads_digit_by_digit(tag, text):
    """W3C Note, section 3.3: the telephone format is processor specific; each group reads digit by digit, as in
    the `en` and `pt` files, and the groups stay in the order the text writes them. The French file reads a group of
    an even length in pairs, by the numbering plan of France (`fr.py`). An area code in brackets is a group."""
    spoken = say(text, tag, "telephone")
    assert spoken == spelled(tag, "".join(char for char in text if char.isdigit()))
    assert reads_again_the_same(spoken, tag)


@pytest.mark.parametrize("text,tag,value", [("Il totale è 6.000 franchi.", "it-CH", "cardinal"),
                                             ("COVID-19.", "eu-ES", "cardinal"),
                                             ("6/89 Legea, uztailaren 6koa.", "eu-ES", "fraction")])
def test_a_span_kept_as_written_stays_so_under_a_value_other_than_telephone(text, tag, value):
    """The markup is evidence of a phone number only. `6.000` in Swiss Italian has no evidence for the thousands or
    the decimal reading, and `cardinal` does not choose one, so the span stays as written."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert say(text, tag, value) == normalize(text, tag)


NO_PLUS = [tag for tag in READ if code(tag) not in {"en", "pt", "de", "fr", "es", "it", "nl", "ru", "eu"}]
"""Tags with no sign word for `+`: the language files of these languages hold none, and no source for one is cited."""


@pytest.mark.parametrize("tag", NO_PLUS)
@pytest.mark.parametrize("text,country_code", [("+351 912 345 678", "351"), ("+1 (212) 555-0199", "1")])
def test_a_country_code_reads_without_a_plus_that_the_language_has_no_word_for(caplog, tag, text, country_code):
    """A country code before an area code in brackets is part of the phone number, as in `+1 (212) 555-0199`."""
    with caplog.at_level(logging.WARNING, logger="text2spoken"):
        spoken = say(text, tag, "telephone")
    assert spoken == spelled(tag, "".join(char for char in text if char.isdigit()))
    records = [record for record in caplog.records if "+" in record.getMessage()]
    assert len(records) == 1 and records[0].levelno == logging.WARNING
    assert f"country code {country_code};" in records[0].getMessage()
    with pytest.raises(UnsupportedParameterError):
        say(text, tag, "telephone", NormalizationParams(strict=True))


NO_LETTER_NAMES = [tag for tag in READ if tag not in LETTER_NAMES]


@pytest.mark.parametrize("tag", NO_LETTER_NAMES)
@pytest.mark.parametrize("value", ["characters", "spell-out", "letters"])
@pytest.mark.parametrize("text,letters", [("NASA", "N A S A"), ("XK7", "X K 7"), ("ab", "a b")])
def test_characters_with_no_letter_names_read_each_letter_alone(tag, value, text, letters):
    """W3C Note, section 3.4: "the enclosed text should be spoken as a series of alpha-numeric characters". With no
    `letter_names` table each letter stays as written, alone, a digit reads by its cardinal, and the call warns."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        spoken = say(text, tag, value)
    expected = " ".join(digit_word(tag, char) if char.isdigit() else char for char in letters.split())
    assert spoken == expected
    honoured = [str(w.message) for w in caught if issubclass(w.category, ParameterNotHonouredWarning)]
    assert len(honoured) == 1 and "letter_names" in honoured[0]
    assert reads_again_the_same(spoken, tag)
    with pytest.raises(UnsupportedParameterError, match="letter_names"):
        say(text, tag, value, NormalizationParams(strict=True))


def test_a_letter_keeps_its_combining_marks():
    """A letter and the combining marks after it are one character: Devanagari `कि` is क and the vowel sign ि."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert say("कि2", "hi-IN", "characters") == f"कि {rbnf('hi-IN', 2, 'spellout-numbering')}"


@pytest.mark.parametrize("tag", sorted(ORDINALS))
@pytest.mark.parametrize("number", [1, 3, 21, 101])
def test_a_bare_ordinal_reads_through_the_ordinal_of_the_language(tag, number):
    """W3C Note, section 3.6: "the processor will produce the best representation of the ordinal that it can". A
    number that the rule set has no rule for, as 21 in RBNF `ta`, stays as written."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        spoken = say(str(number), tag, "ordinal")
    try:
        expected = " ".join(ORDINALS[tag](number).replace(",", " ").split())
    except NoRuleForNumberError:
        expected = str(number)
    if any(char.isdigit() for char in expected):  # unicode-rbnf 2.5.1 writes digits for a number with no rule
        expected = str(number)
    assert spoken == expected
    assert spoken == str(number) or reads_again_the_same(spoken, tag)


@pytest.mark.parametrize("gender,rule_set", [(GrammaticalGender.FEMININE, "spellout-ordinal-feminine"),
                                              (GrammaticalGender.MASCULINE, "spellout-ordinal-masculine")])
def test_the_default_gender_chooses_the_rbnf_ordinal_rule_set(gender, rule_set):
    params = NormalizationParams(default_gender=FrozenMap({"hi": gender}))
    assert say("3", "hi-IN", "ordinal", params) == rbnf("hi-IN", 3, rule_set)


WRITER_GENDERED = {"pl-PL": "feminine", "cs-CZ": "neuter", "ro-RO": "feminine", "oc-FR": "feminine"}
"""Tags whose writer reads the ordinal in another gender than the masculine, and that gender."""


@pytest.mark.parametrize("tag", sorted(WRITER_GENDERED))
@pytest.mark.parametrize("number", [1, 2, 3, 21])
def test_the_default_gender_chooses_the_gender_of_the_writer_ordinal(tag, number):
    """Design section 17.5: a bare digit run reads through the `ORDINAL` speller "with the `default_gender` of the
    params". The expected value is the writer called with that gender."""
    gender = WRITER_GENDERED[tag]
    params = NormalizationParams(default_gender=FrozenMap({code(tag): GrammaticalGender(gender)}))
    expected = " ".join(writer_ordinal(number, tag, gender).replace(",", " ").split())
    assert say(str(number), tag, "ordinal", params) == expected
    assert say(str(number), tag, "ordinal") == " ".join(writer_ordinal(number, tag).replace(",", " ").split())


@pytest.mark.parametrize("number, gender, expected", [
    ("2", GrammaticalGender.MASCULINE, "al doilea"), ("2", GrammaticalGender.NEUTER, "al doilea"),
    ("2", GrammaticalGender.FEMININE, "a doua"), ("3", GrammaticalGender.MASCULINE, "al treilea"),
    ("3", GrammaticalGender.NEUTER, "al treilea"), ("3", GrammaticalGender.FEMININE, "a treia")])
def test_a_romanian_neuter_ordinal_reads_the_masculine(number, gender, expected):
    """Wiktionary, "doilea": "al doilea" m or n, feminine "a doua"; "treilea": "al treilea" m or n, feminine
    "a treia"."""
    params = NormalizationParams(default_gender=FrozenMap({"ro": gender}))
    assert say(number, "ro-RO", "ordinal", params) == expected


def test_a_language_whose_writer_reads_genders_declares_them():
    """Polish "trzeci", "trzecia", "trzecie"; Galician "terceiro", "terceira"; Turkish "üçüncü" in every gender."""
    assert supports("pl-PL").genders == {GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE,
                                         GrammaticalGender.NEUTER}
    assert supports("gl-ES").genders == {GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE}
    assert supports("tr-TR").genders == frozenset()
    with pytest.raises(UnsupportedParameterError):
        say("3", "gl-ES", "ordinal", NormalizationParams(default_gender=FrozenMap({"gl": GrammaticalGender.NEUTER})))


@pytest.mark.parametrize("tag", TAGS)
@pytest.mark.parametrize("digits", ["0", "999999999", "1" + "0" * 17, "12345678901234567890123", "9" * 30])
def test_a_say_as_ordinal_never_raises(tag, digits):
    """Section 17.6: with `strict=False` no say-as case raises. A writer that raises or gives digits for an ordinal
    declines, and the text reads as plain text."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        spoken = say(digits, tag, "ordinal")
    assert not any(char.isdigit() for char in spoken) or spoken == digits


DECLINES = [(tag, value) for value, tags in (("digits", NO_NUMBERS), ("telephone", NO_NUMBERS),
                                             ("characters", NO_NUMBERS), ("ordinal", NO_ORDINAL)) for tag in TAGS
            if tag in tags]


@pytest.mark.parametrize("tag,value", DECLINES, ids=[f"{tag}-{value}" for tag, value in DECLINES])
def test_a_language_with_no_reading_of_the_value_gives_the_plain_reading_and_an_ordinal_stays_as_written(tag, value):
    text = {"digits": "2024", "telephone": "912 345 678", "characters": "XK7", "ordinal": "3"}[value]
    with pytest.warns(ParameterNotHonouredWarning, match=value):
        assert say(text, tag, value) == (text if value == "ordinal" else normalize(text, tag))


def test_the_declining_languages_are_exactly_the_listed_ones():
    """Each tag outside the decline lists reads the value; the lists name every tag that does not."""
    texts = {"digits": "2024", "telephone": "912 345 678", "characters": "XK7", "ordinal": "3"}
    declining = set()
    for value, text in texts.items():
        for tag in TAGS:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                say(text, tag, value)
            if any(value in str(w.message) and "reads no say-as" in str(w.message) for w in caught):
                declining.add((tag, value))
    assert declining == set(DECLINES)


IT_LETTER_NAMES = ("a bi ci di e effe gi acca i i-lunga cappa elle emme enne o pi cu erre esse ti u vu vu-doppia ics "
                   "ipsilon zeta").replace("-", " ")
"""The 26 names of Vocabolario Treccani (16 letters) and it.wikipedia "Alfabeto italiano" (the rest), in the order of
the alphabet."""


def test_italian_characters_read_the_26_letter_names():
    assert say("abcdefghijklmnopqrstuvwxyz", "it-IT", "characters") == IT_LETTER_NAMES
    assert say("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "it-IT", "characters") == IT_LETTER_NAMES


def test_dutch_characters_read_the_letter_names_of_the_file():
    """Wiktionary nl "n" /ɛn/, "a" /a/, "s" /ɛs/, "x" /ɪks/ and "k" /ka/, in Dutch spelling."""
    assert say("NASA", "nl-NL", "characters") == "enn aa es aa"
    assert say("XK7", "nl-NL", "spell-out", NormalizationParams(strict=True)) == "iks kaa zeven"


@pytest.mark.parametrize("params", [None, NormalizationParams(strict=True)])
@pytest.mark.parametrize(("text", "spoken"), [
    ("ZOË", "zet oo ee trema"), ("CAFÉ", "cee aa ef ee accent aigu"),
    ("Façade", "ef aa cee cedille aa dee ee"),
])
def test_dutch_characters_read_a_letter_with_a_mark(text, spoken, params):
    """Wiktionary nl: "trema", "cedille" and "accent aigu" name the marks. The file joins the letter name and the
    mark name."""
    assert say(text, "nl-NL", "characters", *([params] if params else [])) == spoken


@pytest.mark.parametrize("params", [None, NormalizationParams(strict=True)])
@pytest.mark.parametrize(("text", "spoken"), [
    ("Straße", "es tee err aa ß ee"), ("Bjørn", "bee jee ø err enn"), ("Aš", "aa š"), ("Aα", "aa α"),
    ("ZOE\u0308", "zet oo ee trema"), ("A\u030a1", "Å één"), ("A-ß", "aa-ß"),
])
def test_dutch_characters_keep_an_unnamed_letter_as_written(text, spoken, params):
    """W3C Note, section 3.4: the text reads "as a series of alpha-numeric characters". A letter with no Dutch name
    stays as written, alone, and a decomposed letter reads as its composed form (Unicode UAX 15, NFC)."""
    assert say(text, "nl-NL", "characters", *([params] if params else [])) == spoken


@pytest.mark.parametrize("text,spoken", [
    ("TC", "ti ci"), ("RM", "erre emme"), ("SMS", "esse emme esse"), ("CGIL", "ci gi i elle"), ("B12", "bi uno due"),
])
def test_italian_characters_read_a_sigla_and_a_code(text, spoken):
    assert say(text, "it-IT", "characters") == spoken
    assert say(text, "it-IT", "spell-out", NormalizationParams(strict=True)) == spoken


@pytest.mark.parametrize("text", ["La ROMA e l'IVA.", "La TV, il DNA, gli USA e l'ONU."])
def test_italian_default_reading_spells_no_run_of_capitals(text):
    assert normalize(text, "it-IT") == text
    assert normalize(text, "it-IT", NormalizationParams().plus(Form.LETTERS)) == text
