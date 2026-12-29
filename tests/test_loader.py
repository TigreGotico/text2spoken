"""Language tags and the loader (design section 6). The loader needs `langcodes`, which the package requires
through `linguatag[langcodes]`."""
from decimal import Decimal
from importlib.metadata import requires

import numtag
import pytest
from packaging.requirements import Requirement

from tests.contract import language_files, module_table

from text2spoken import Form, InvalidParameterError, NormalizationParams, UnsupportedParameterError, normalize, supports
from text2spoken.core.language import (check_tag, cldr_locale, language_file, plural_locales, rbnf_locales, select,
                                       subtags)

# (input tag, standardized tag with region, file code, variety): design section 6 and loader_probe.out.txt.
LOADER_ROWS = [
    ("en", "en-GB", "en", "en-GB"),
    ("en_us", "en-US", "en", "en-US"),
    ("EN-us", "en-US", "en", "en-US"),
    ("en-AU", "en-AU", "en", "en-GB"),
    ("en-IN", "en-IN", "en", "en-GB"),
    ("en-PR", "en-PR", "en", "en-US"),
    ("en-VI", "en-VI", "en", "en-US"),
    ("en-Latn-US", "en-US", "en", "en-US"),
    ("lb", "lb-LU", "lb", "lb-LU"),
    ("gsw", "gsw-CH", "gsw", "gsw-CH"),
    ("yue", "yue-CN", "yue", "yue-CN"),
    ("wuu", "wuu-CN", "wuu", "wuu-CN"),
    ("sco", "sco-GB", "sco", "sco-GB"),
    ("en-x-scouse", "en-GB-x-scouse", "en", "en-GB"),
]


@pytest.mark.parametrize("row", LOADER_ROWS, ids=[row[0] for row in LOADER_ROWS])
def test_loader_rows(row):
    tag, language, variety = select(row[0])
    assert (row[0], tag, language.code, variety.tag) == row


def test_the_package_requires_langcodes_through_linguatag():
    declared = [Requirement(r) for r in requires("text2spoken") if "extra ==" not in r]
    assert any(r.name == "linguatag" and "langcodes" in r.extras for r in declared)


@pytest.mark.parametrize("tag", ["not a tag", "", "x-private", "en--US", "12", "e", "en-US-", "pt PT"])
def test_a_tag_that_is_not_bcp47_raises(tag):
    with pytest.raises(InvalidParameterError):
        normalize("1", tag)


def test_a_tag_with_a_repeated_extension_singleton_raises():
    """RFC 5646 section 2.2.6, rule 3: "Each singleton subtag MUST appear at most one time in each tag"."""
    with pytest.raises(InvalidParameterError):
        normalize("1", "en-a-bb-a-cc")


@pytest.mark.parametrize("tag, preferred", [("i-klingon", "tlh"), ("en-GB-oed", "en-GB-oxendict")])
def test_a_grandfathered_tag_reads_as_its_preferred_value(tag, preferred):
    """The Preferred-Value of each tag in the IANA Language Subtag Registry."""
    assert select(tag)[0] == preferred


@pytest.mark.parametrize("value", [None, 5, b"en"])
def test_a_tag_that_is_not_a_str_is_no_language_tag(value):
    with pytest.raises(InvalidParameterError):
        select(value)


@pytest.mark.parametrize("tag, standard", [("EN_us", "en-US"), ("iw", "he"), ("pt_br", "pt-BR")])
def test_check_tag_gives_the_standardized_tag(tag, standard):
    """`iw` is the deprecated subtag of `he` in the IANA registry; case and `_` carry no meaning (RFC 5646 §2.1.1)."""
    assert check_tag(tag) == standard


def test_a_tag_with_no_language_subtag_has_the_language_und():
    assert subtags("und-Latn-RS") == ("und", "Latn", "RS")


@pytest.mark.parametrize("value", [None, 5, b"en"])
def test_lang_and_text_must_be_str(value):
    with pytest.raises(TypeError, match="lang"):
        normalize("1", value)
    with pytest.raises(TypeError, match="text"):
        normalize(value, "en")


def test_a_served_code_loads_the_file_that_serves_it(gendered):
    tag, language, _ = select("qab")
    assert language is gendered.LANGUAGE and tag.startswith("qab")


def test_cldr_locale_tries_the_tag_then_the_code_then_the_aliases(gendered):
    assert cldr_locale("pt-PT", rbnf_locales(), gendered.LANGUAGE) == "pt_PT"
    assert cldr_locale("pt-BR", plural_locales(), gendered.LANGUAGE) == "pt"
    assert cldr_locale("qaa", plural_locales(), gendered.LANGUAGE) == "pt"
    assert cldr_locale("qaa", {"qaa"}, gendered.LANGUAGE) == "qaa"
    assert cldr_locale("zh-Hant-TW", {"zh_Hant_TW", "zh_Hant", "zh"}, gendered.LANGUAGE) == "zh_Hant_TW"
    assert cldr_locale("zh-Hant-TW", {"zh_Hant", "zh"}, gendered.LANGUAGE) == "zh_Hant"
    assert cldr_locale("xx", {"yy"}, gendered.LANGUAGE) is None


def test_a_language_with_no_file_reads_cardinals_through_rbnf():
    # Wiktionary, eenanzwanzeg (fetched): Luxembourgish "twenty-one".
    assert normalize("Ech hunn 21 Äppel.", "lb") == "Ech hunn eenanzwanzeg Äppel."
    assert supports("lb").code == "lb" and set(supports("lb").forms) == {"lexicon", "cardinal", "decimal"}


# README: "A language with no file reads cardinal numbers from the CLDR spell-out rules, and keeps all other forms
# as written." Each text holds one form other than a cardinal, so it stays whole.
WRITTEN_FORMS = [
    ("lb-LU", "Et kascht £5."), ("lb-LU", "Et kascht 5 €."), ("lb-LU", "Et kascht 5\u00a0€."),
    ("lb-LU", "Den 12/03/2024 um 7:30."), ("lb-LU", "Et kascht $5."), ("lb-LU", "Et kascht 50%."),
    ("lb-LU", "Et weit 5 kg."), ("lb-LU", "Et huet 25°."), ("lb-LU", "Mir fueren 50 km/h."), ("lb-LU", "den 3. Mee"),
    ("lb-LU", "Hie gouf 2. Sieger."), ("mt-MT", "Il-prezz: $5."), ("mt-MT", "Jiswa R$5."), ("tr-TR", "%50 indirim"),
]


@pytest.mark.parametrize(("tag", "text"), WRITTEN_FORMS)
def test_a_language_with_no_file_keeps_the_forms_it_cannot_read_as_written(tag, text, caplog):
    assert normalize(text, tag) == text
    assert normalize(text, tag, NormalizationParams().only(Form.CARDINAL)) == text
    assert "unread written form" in caplog.text
    with pytest.raises(UnsupportedParameterError):
        normalize(text, tag, NormalizationParams(strict=True))


def test_a_language_with_no_file_reads_the_cardinals_next_to_a_kept_form():
    # Wiktionary, dräi (fetched): Luxembourgish "three".
    assert normalize("Den 3. Mee kaaft ech 3.", "lb-LU") == "Den 3. Mee kaaft ech dräi."
    # CLDR `digits-ordinal` writes 3.º in Portuguese, so a full stop and a space end a sentence.
    assert normalize("Tenho 3. Ele tem 2.", "pt-PT") == "Tenho três. Ele tem dois."


# A language with no file reads a minus through the owner of its number words (design section 6.1). Expected
# words: the uk.xml and bg.xml rules of CLDR 49 (uk 5 пʼять with U+02BC, 21 двадцять один, "мінус"; bg 3 три, 5 пет,
# 10 десет, 12 дванайсет, "минус").
NO_FILE_MINUS = [
    ("uk-UA", "сьогодні -5 дуже", "сьогодні мінус пʼять дуже"),
    ("uk", "Було \u221221.", "Було мінус двадцять один."),
    ("bg", "Днес -5 градуса", "Днес минус пет градуса"),
    ("bg-BG", "Температура (\u22123)", "Температура (минус три)"),
]

# A minus stays as written where it may be no minus. A hyphen after a letter, between two numbers or before a
# percent sign is no sign at all, by the rule of `find_numbers` that en.py reads too. A minus after a number or a
# dash can mark a range or a code: the number before it stays as written too, so that a second pass reads the
# same. A number grouped with a space that is no group mark of the locale, as in `-1 000`, stays as written whole.
# A minus next to a currency symbol leaves the money form, which a language with no file keeps as written. RBNF has
# no word for minus zero, and zu.xml has no -x rule. Each number that reads takes its word from RBNF:
# 5 пʼять.
NO_FILE_KEPT_MINUS = [
    ("uk-UA", "з 5-10 градусів", "з 5-10 градусів"),
    ("uk-UA", "код A-5", "код A-пʼять"),
    ("uk-UA", "знижка -5%", "знижка -5%"),
    ("uk-UA", "температура -0 градусів", "температура -0 градусів"),
    ("uk-UA", "від 5 -10 градусів", "від 5 -10 градусів"),
    ("uk-UA", "розділи 5--10", "розділи пʼять--10"),
    ("uk-UA", "тел. 333 -1234567", "тел. 333 -1234567"),
    ("uk-UA", "температура -1 000 градусів", "температура -1 000 градусів"),
    ("bg-BG", "Температура -1 000 градуса", "Температура -1 000 градуса"),
    ("bg-BG", "Разлика -12\u202f000 кг", "Разлика -12\u202f000 кг"),
    ("zu", "Izinga -5 namuhla.", "Izinga -5 namuhla."),
]

# A line break or a tab groups no digits: the minus at the end of a line reads, and so does the number of the next
# line. A minus at the start of a line reads, as in a language file. The no-break space is the group mark of uk in
# CLDR 49 (numbers.json, symbols-numberSystem-latn), so `-10\u00a0000` is one number. Words of the English
# Wiktionary, Module:number list/data/bg (5 пет, 3 три, 10 десет, 12 дванайсет), /uk (5 пʼять, 3 три, 10 десять,
# 10000 десять тисяч) and /pl (5 pięć, 3 trzy).
NO_FILE_LINE_BREAKS = [
    ("uk-UA", "Оцінка: -5\n10 студентів прийшли", "Оцінка: мінус пʼять\nдесять студентів прийшли"),
    ("uk-UA", "сьогодні -5\n3 яблука", "сьогодні мінус пʼять\nтри яблука"),
    ("uk-UA", "сьогодні -5\t10", "сьогодні мінус пʼять\tдесять"),
    ("pl-PL", "dziś -5\n3 jabłka", "dziś minus pięć\ntrzy jabłka"),
    ("bg-BG", "Оценка: -5\n10 души", "Оценка: минус пет\nдесет души"),
    ("bg-BG", "днес -5\n\n3 ябълки", "днес минус пет\n\nтри ябълки"),
    ("bg-BG", "-5\n\n12 души", "минус пет\n\nдванайсет души"),
    ("uk-UA", "-3 яблука", "мінус три яблука"),
    ("uk-UA", "Список:\n  -3 яблука", "Список:\n  мінус три яблука"),
    ("uk-UA", "борг -10\u00a0000 гривень", "борг мінус десять тисяч гривень"),
]

NO_FILE_KEPT_MONEY = [(tag, text, text) for tag, texts in (
    ("uk-UA", ("Баланс: -50 €", "Баланс: € -50", "Баланс: -1 000 €")),
    ("bg-BG", ("Баланс: -50 €", "Баланс: € -50", "Баланс: -1 000 €")),
    ("he-IL", ("יתרה: -50 ₪", "יתרה: ₪ -50")),
    ("pl-PL", ("Saldo: -50 €", "Saldo: € -50")),
) for text in texts]


@pytest.mark.parametrize(("tag", "text", "expected"),
                         NO_FILE_MINUS + NO_FILE_KEPT_MINUS + NO_FILE_LINE_BREAKS + NO_FILE_KEPT_MONEY)
def test_a_language_with_no_file_reads_the_minus_of_rbnf(tag, text, expected):
    assert normalize(text, tag) == expected
    assert normalize(expected, tag) == expected


# In ast the full stop groups (CLDR 49 numbers.json, `symbols-numberSystem-latn` group `.`), so `3.5` is no number.
# A minus and digits after a number and a space may mark a range or a code, as in `5 -10`, so the number before them
# stays as written too, whether or not a number of the locale covers the digits. A minus at the start of the next
# line is no range, and neither is a minus before a letter, so `5` reads there.
NO_FILE_NUMBER_BEFORE_MINUS = [
    ("ast-ES", "5 -3.5", "5 -3.5"),
    ("ast-ES", "de 5 \u22123.5 graos", "de 5 \u22123.5 graos"),
    ("ast-ES", "5\t-3.5", "5\t-3.5"),
    ("ast-ES", "5 -1.2.3", "5 -1.2.3"),
    ("uk-UA", "від 5 -3.5 градусів", "від 5 -3.5 градусів"),
    ("ast-ES", "5\n-3.5", "{5}\n-3.5"),
    ("ast-ES", "5 -abc", "{5} -abc"),
]


@pytest.mark.parametrize(("tag", "text", "expected"), NO_FILE_NUMBER_BEFORE_MINUS)
def test_a_number_before_a_minus_and_digits_stays_as_written(tag, text, expected):
    expected = expected.replace("{5}", _numtag_words("ast", "5"))
    assert normalize(text, tag) == expected
    assert normalize(expected, tag) == expected


def _rbnf_words(locale: str, rule_set: str, number: str) -> str:
    """unicode_rbnf called directly, with the rule set that holds the rule, as words separated by single spaces."""
    from unicode_rbnf import RbnfEngine

    text = RbnfEngine.for_language(locale).format_number(Decimal(number), ruleset_names=[rule_set]).text
    return " ".join(text.replace(",", " ").split())


# Languages with no file that read through RBNF: (tag, RBNF locale, the rule set of the -x and x.x rules, the decimal
# mark of the locale). The rule set is `spellout-cardinal`, or the rule set that its 0 rule names, as in km.
# The decimal mark is `decimal` of symbols-numberSystem-latn in CLDR 49 numbers.json.
NO_FILE_RBNF_DECIMALS = [
    ("hi-IN", "hi", "spellout-cardinal", "."),
    ("th-TH", "th", "spellout-cardinal", "."),
    ("sw-TZ", "sw", "spellout-cardinal", "."),
    ("vi-VN", "vi", "spellout-cardinal", ","),
    ("km-KH", "km", "spellout-numbering", "."),
    ("hy-AM", "hy", "spellout-cardinal", ","),
    ("ka-GE", "ka", "spellout-cardinal", ","),
    ("ta-IN", "ta", "spellout-cardinal", "."),
    ("my-MM", "my", "spellout-cardinal", "."),
    ("mt-MT", "mt", "spellout-cardinal-masculine", "."),
    ("lt-LT", "lt", "spellout-cardinal-masculine", ","),
    ("am-ET", "am", "spellout-cardinal", "."),
    ("af-ZA", "af", "spellout-cardinal", ","),
    ("bg-BG", "bg", "spellout-cardinal-masculine", ","),
]


NUMTAG_WRITERS = {name.split("-")[0] for name in numtag.writer_languages()}
"""numtag writes the words of the CLDR rules, with its own joiners between them."""


NUMTAG_COUNTING = {
    ("mt", "-5"): "minus ħamsa", ("mt", "3.5"): "tlieta punt ħamsa", ("mt", "-3.5"): "minus tlieta punt ħamsa",
    ("mt", "-12.05"): "minus tnax punt żero ħamsa",
    ("lt", "-5"): "minus penki", ("lt", "-3.5"): "minus trys kablelis penki",
    ("lt", "-12.05"): "minus dvylika kablelis nulis penki",
}
"""The readings that differ from the RBNF rule set. Maltese counts with the absolute forms: English Wiktionary,
ħamsa, "The absolute form is used without a following noun"; CLDR mt.xml %spellout-numbering writes them. Lithuanian
writes "minus", and the lt.xml of CLDR writes "mīnus", with a letter that Lithuanian does not have."""


def _letters(text: str) -> str:
    """The text with no space and no U+200B: RBNF writes the digits after the mark with no joiner, numtag with a
    space."""
    return "".join(text.replace("\u200b", " ").split())


@pytest.mark.parametrize(("tag", "locale", "rule_set", "mark"), NO_FILE_RBNF_DECIMALS)
def test_a_language_with_no_file_reads_a_minus_and_a_decimal_through_rbnf(tag, locale, rule_set, mark):
    """A minus at the start of the text and a decimal in the mark of the locale read through the `-x` and `x.x`
    rules of RBNF (design section 6.1)."""
    for written, number in (("-5", "-5"), (f"3{mark}5", "3.5"), (f"-3{mark}5", "-3.5"),
                            (f"x -12{mark}05 y", "-12.05")):
        expected = _rbnf_words(locale, rule_set, number)
        if locale in NUMTAG_WRITERS:
            expected = NUMTAG_COUNTING.get((locale, number), expected)
        if written.startswith("x "):
            expected = f"x {expected} y"
        spoken = normalize(written, tag)
        if locale in NUMTAG_WRITERS:
            assert _letters(spoken) == _letters(expected)
        else:
            assert spoken == expected
        assert normalize(spoken, tag) == spoken


# Slovenian reads through the numtag writer `sl`. "cel" agrees with the whole part: «ena cela», «dve celi»,
# «tri cele», «pet celih» (SSKJ², «stotinka»: «ena cela, pet stotink»).
SL_DECIMALS = [
    ("-5", "minus pet"),
    pytest.param("3,5", "tri cele pet", marks=pytest.mark.xfail(strict=True, reason="numtag#742: cela after tri")),
    pytest.param("-3,5", "minus tri cele pet",
                 marks=pytest.mark.xfail(strict=True, reason="numtag#742: cela after tri")),
    pytest.param("x -12,05 y", "x minus dvanajst celih nič pet y",
                 marks=pytest.mark.xfail(strict=True, reason="numtag#742: cela after dvanajst")),
]


@pytest.mark.parametrize(("written", "spoken"), SL_DECIMALS)
def test_slovenian_reads_a_minus_and_a_decimal_through_numtag(written, spoken):
    assert normalize(written, "sl-SI") == spoken


# Hand readings of the CLDR XML rules of unicode-rbnf 2.5.0. hi.xml spellout-cardinal: `-x: ऋण →→;`,
# `x.x: ←← दशमलव →→;`, 3 तीन, 5 पाँच. sw.xml: `-x: kasoro →→;`, `x.x: ←← nukta →→;`, 3 tatu, 5 tano. th.xml:
# `-x: ลบ→→;` and `x.x: ←←จุด→→→;` with a zero-width space around each word, 3 สาม, 5 ห้า.
NO_FILE_RBNF_BY_HAND = [
    ("hi", "-5", "ऋण पाँच"),
    ("hi", "3.5", "तीन दशमलव पाँच"),
    ("hi", "-3.5", "ऋण तीन दशमलव पाँच"),
    ("hi", "३.५", "तीन दशमलव पाँच"),
    ("sw", "-5", "kasoro tano"),
    ("sw", "3.5", "tatu nukta tano"),
    ("sw", "-3.5", "kasoro tatu nukta tano"),
    ("th", "-5", "ลบ\u200bห้า"),
    ("th", "3.5", "สาม\u200bจุด\u200bห้า"),
]

# numtag writes th and joins the parts of a decimal with a space: the words of th.xml above, `x.x: ←←จุด→→→;`.
NUMTAG_BY_HAND = {("th", "3.5"): "สาม จุด ห้า"}


@pytest.mark.parametrize(("tag", "text", "expected"), NO_FILE_RBNF_BY_HAND)
def test_a_language_with_no_file_reads_the_rbnf_rules_as_the_xml_writes_them(tag, text, expected):
    if tag.split("-")[0] in NUMTAG_WRITERS:
        expected = NUMTAG_BY_HAND.get((tag, text), expected)
    assert normalize(text, tag) == expected


@pytest.mark.parametrize("code", sorted({tag.split("-")[0] for tag, _, _, _ in NO_FILE_RBNF_DECIMALS} - {"hi"}))
def test_one_writer_reads_the_cardinals_and_the_decimals_of_a_language_with_no_file(code):
    """numtag where it writes the language, else RBNF."""
    from text2spoken.core.language import select
    from text2spoken.core.spellers import CoreNumtagSpeller, RbnfSpeller

    spellers = select(code)[1].spellers
    writer = CoreNumtagSpeller if code in NUMTAG_WRITERS else RbnfSpeller
    assert type(spellers[Form.CARDINAL]) is type(spellers[Form.DECIMAL]) is writer


# Slovak reads through the numtag writer `sk`. The words are the CLDR sk.xml rules of unicode-rbnf 2.5.0, read by
# hand: `-x: mínus →→;`, `x.x: ←← čiarka →→;`, 0 nula, 3 tri, 5 päť, 12 dvanásť.
SK_DECIMALS = [
    ("-5", "mínus päť"),
    ("3,5", "tri čiarka päť"),
    ("-3,5", "mínus tri čiarka päť"),
    ("x -12,05 y", "x mínus dvanásť čiarka nula päť y"),
]


@pytest.mark.parametrize(("written", "spoken"), SK_DECIMALS)
def test_slovak_reads_a_minus_and_a_decimal_through_numtag(written, spoken):
    assert normalize(written, "sk-SK") == spoken


# A say-as `cardinal` reads a decimal in the CLDR mark of the locale, as a text with no say-as does. The mark of sw
# is the full stop, so `3,5` stays as written in sw-TZ.
SAY_AS_DECIMALS = [("sv-SE", "3,5"), ("nb-NO", "3,5"), ("af-ZA", "3,5"), ("sw-TZ", "3.5")]


@pytest.mark.parametrize(("tag", "text"), SAY_AS_DECIMALS)
def test_a_say_as_cardinal_reads_a_decimal_of_a_language_with_no_file(tag, text):
    from text2spoken.core.say_as import SayAs

    expected = normalize(text, tag)
    assert expected != text
    assert normalize(text, tag, say_as=SayAs(interpret_as="cardinal")) == expected


def _numtag_words(code: str, number: str) -> str:
    """numtag called directly, with as many places as the written fraction has digits."""
    from numtag import spell

    places = len(number.partition(".")[2])
    kwargs = {"decimals": "digits", "places": places} if places else {}
    return " ".join(spell(number, code, **kwargs)[0].text.replace(",", " ").split())


SWAHILI_3500 = ("elfu tatu na mia tano" if " na " in _numtag_words("sw", "3500") else
                _rbnf_words("sw", "spellout-cardinal", "3500"))
"""The Kiswahili Book for Peace Corps Tanzania (ERIC ED402737) writes "na" before a bare hundred: "shilingi elfu moja na
mia moja" (p. 68), "elfu sita na mia tano" (p. 256). A numtag that writes the CLDR rule "1000: elfu ←←[, →→];" has no
"na" (numtag#998)."""


# The marks of each locale come from CLDR 49 numbers.json, `symbols-numberSystem-latn`. hi writes 3,500 (group `,`),
# nb 3,5 (decimal `,`, group no-break space), tr and vi 1.234,5 (decimal `,`, group `.`), and sw-CD 3,5 where sw
# writes 3.5. Each mark reads in the role that the locale gives it, as in a language file: `1.234` is a group in tr
# and `3,500` a decimal in nb. A full stop where the locale has no such mark splits the number, so `3.5` stays as
# written in nb.
NO_FILE_MARKS = [
    ("hi-IN", "3,500", _rbnf_words("hi", "spellout-cardinal", "3500")),
    ("hi-IN", "1,234.5", _rbnf_words("hi", "spellout-cardinal", "1234.5")),
    ("sw-TZ", "3,500", SWAHILI_3500),
    ("sw-CD", "3,5", _rbnf_words("sw", "spellout-cardinal", "3.5")),
    ("sw-CD", "3,500", _rbnf_words("sw", "spellout-cardinal", "3.500")),
    ("vi-VN", "1.234.567", _rbnf_words("vi", "spellout-cardinal", "1234567")),
    ("vi-VN", "1.234", _rbnf_words("vi", "spellout-cardinal", "1234")),
    ("vi-VN", "10.000", _rbnf_words("vi", "spellout-cardinal", "10000")),
    ("nb-NO", "3,500", _numtag_words("nb", "3.500")),
    ("nb-NO", "2,500", _numtag_words("nb", "2.500")),
    ("nb-NO", "3.5", "3.5"),
    ("tr-TR", "1.234", _numtag_words("tr", "1234")),
    ("tr-TR", "10.000", _numtag_words("tr", "10000")),
    ("hi-IN", "3.0", "3.0"),
    ("nb-NO", "3,0", "3,0"),
    ("hi-IN", "03.5", "03.5"),
    ("hi-IN", "+3.5", "+3.5"),
    ("hi-IN", "3.5.1", "3.5.1"),
    ("hi-IN", "5 -3.5", "5 -3.5"),
]


@pytest.mark.parametrize(("tag", "text", "expected"), NO_FILE_MARKS)
def test_a_language_with_no_file_reads_the_marks_of_its_locale(tag, text, expected):
    assert normalize(text, tag) == expected
    assert normalize(expected, tag) == expected


# CLDR 49 gives hi, ta and en-IN the pattern `#,##,##0.###` (`decimalFormats-numberSystem-latn`, standard), and hi
# the same pattern for its Deva digits: three digits last, then groups of two. Groups of three read too.
# ta-MY writes `#,##0.###`, and a head of three digits or a group of three before a group of two is no
# grouping of either pattern. Words: unicode_rbnf hi; ta «ஒரு» is the 1 before a word
# that it counts (Andronov, A Grammar of Modern and Classical Tamil, 1989, § 57, p. 96, "oru"); en-IN "one lakh" from
# Wikipedia, "Indian numbering
# system": "1,00,000 (one lakh)".
NO_FILE_INDIAN_GROUPING = [
    ("hi-IN", "1,00,000", _rbnf_words("hi", "spellout-cardinal", "100000")),
    ("hi-IN", "12,34,567", _rbnf_words("hi", "spellout-cardinal", "1234567")),
    ("hi-IN", "1,234,567", _rbnf_words("hi", "spellout-cardinal", "1234567")),
    ("hi-IN", "\u0967,\u0966\u0966,\u0966\u0966\u0966", _rbnf_words("hi", "spellout-cardinal", "100000")),
    ("hi-IN", "1,00,000.5", _rbnf_words("hi", "spellout-cardinal", "100000.5")),
    ("ta-IN", "1,00,000", "ஒரு லட்சம்"),
    ("en-IN", "1,00,000", "one lakh"),
    ("hi-IN", "123,45,678", "123,45,678"),
    ("hi-IN", "1,23,456,789", "1,23,456,789"),
    ("ta-MY", "1,00,000", "1,00,000"),
    ("en-GB", "1,00,000", "1,00,000"),
]


@pytest.mark.parametrize(("tag", "text", "expected"), NO_FILE_INDIAN_GROUPING)
def test_a_number_reads_in_the_secondary_grouping_of_its_locale(tag, text, expected):
    assert normalize(text, tag) == expected
    assert normalize(expected, tag) == expected


# CLDR 49 gives uk and az the decimal comma, and RBNF reads their decimals through the x.x rule: uk.xml
# `←← кома →→`, az.xml `←← tam →→`.
HELD_DECIMALS = [
    ("uk-UA", "1,5", _rbnf_words("uk", "spellout-cardinal-masculine", "1.5")),
    ("az-AZ", "1,5", _rbnf_words("az", "spellout-cardinal", "1.5")),
]


@pytest.mark.parametrize(("tag", "text", "expected"), HELD_DECIMALS)
def test_a_decimal_of_uk_and_az_reads_through_the_x_x_rule_of_rbnf(tag, text, expected):
    assert normalize(text, tag) == expected
    assert normalize(expected, tag) == expected


NO_MINUS_RULE = ("ko", "zu")
"""The RBNF locales whose cardinal rule set has no `-x` rule, in itself or in the rule set that its 0 rule names."""
NO_DECIMAL_RULE = ("zu",)
"""The RBNF locales whose cardinal rule set has no `x.x` rule, in itself or in the rule set that its 0 rule names."""


def test_the_languages_without_the_rules_are_listed():
    from unicode_rbnf import RbnfEngine
    from unicode_rbnf.engine import RbnfSpecialRule, ReplaceRulePart

    def holds(names, name, rule):
        while name is not None:
            if rule in names[name].special_rules:
                return True
            zero = names[name].numeric_rules.get(0)
            name = zero.parts[0].ruleset_name if zero and isinstance(zero.parts[0], ReplaceRulePart) else None
        return False

    missing = {RbnfSpecialRule.NEGATIVE_NUMBER: set(), RbnfSpecialRule.IMPROPER_FRACTION: set()}
    for locale in rbnf_locales():
        names = RbnfEngine.for_language(locale).rulesets
        cardinal = next(n for n in ("spellout-cardinal", "spellout-cardinal-masculine", "spellout-numbering")
                        if n in names)
        for rule, locales in missing.items():
            if not holds(names, cardinal, rule):
                locales.add(locale)
    assert sorted(missing[RbnfSpecialRule.NEGATIVE_NUMBER]) == list(NO_MINUS_RULE)
    assert sorted(missing[RbnfSpecialRule.IMPROPER_FRACTION]) == list(NO_DECIMAL_RULE)
    assert "fy" not in {locale.split("_")[0] for locale in rbnf_locales()}


@pytest.mark.parametrize("code", [code for code in NO_MINUS_RULE if language_file(code) is None]
                         + ["kab"])
def test_a_language_with_no_minus_word_keeps_the_minus(code):
    for text in ("-5", "x -5 y", "-3.5", "-3,5"):
        assert normalize(text, code) == text


@pytest.mark.parametrize("code", NO_DECIMAL_RULE + ("kab",))
def test_a_language_with_no_decimal_rule_or_marks_keeps_the_decimal(code):
    for text in ("3.5", "3,5", "-3.5", "-3,5"):
        assert normalize(text, code) == text


# A language with no file reads its number words from numtag where numtag writes the language, and from RBNF
# otherwise (design section 6.1). Expected words: English Wiktionary, Module:number list/data/nb (3 tre), /az (5 beş,
# 7 yeddi, 40 qırx) and /sl (7 sedem, 40 štirideset).
NO_FILE_OWNER = [
    ("nb-NO", "Jeg har 3 katter", "Jeg har tre katter"),
    ("az-AZ", "bu gün 7 gün 40 il 5", "bu gün yeddi gün qırx il beş"),
    ("sl-SI", "danes 7 je 40 zelo", "danes sedem je štirideset zelo"),
]

# Lao reads through RBNF, and the core table rbnf_corrections.json gives the Lao words where the CLDR rules of lo
# write Thai ones. Expected words: English Wiktionary, Module:number list/data/lo: 7 ເຈັດ, 4 ສີ່, 10 ສິບ, 2 ສອງ, 1
# ໜຶ່ງ, 3 ສາມ, 5 ຫ້າ, 100 ຮ້ອຍ, 1000 ພັນ; SEAlang Lao dictionary, ລົບ: "preposition minus". RBNF writes a zero-width space
# between the parts of a number.
NO_FILE_LAO = [
    ("lo", "ມື້ນີ້ 7 ອາກາດ 42 ດີຫຼາຍ 1234",
     "ມື້ນີ້ ເຈັດ ອາກາດ ສີ່\u200bສິບ\u200bສອງ ດີຫຼາຍ ໜຶ່ງ\u200bພັນ\u200bສອງ\u200bຮ້ອຍ\u200bສາມ\u200bສິບ\u200bສີ່"),
    ("lo-LA", "ມື້ນີ້ 7 ອາກາດ 42 ດີຫຼາຍ 1234",
     "ມື້ນີ້ ເຈັດ ອາກາດ ສີ່\u200bສິບ\u200bສອງ ດີຫຼາຍ ໜຶ່ງ\u200bພັນ\u200bສອງ\u200bຮ້ອຍ\u200bສາມ\u200bສິບ\u200bສີ່"),
    ("lo-LA", "ມື້ນີ້ -5 ອາກາດ", "ມື້ນີ້ ລົບ\u200bຫ້າ ອາກາດ"),
]


# Seven is sjö in Icelandic, and the RBNF rules write sjó, a form of sjór, "sea". Árnastofnun, Íslensk
# nútímamálsorðabók: sjö, töluorð, "talan 7"; English Wiktionary, sjötíu: "seventy".
NO_FILE_ICELANDIC = [
    ("is", "Ég á 7 hesta.", "Ég á sjö hesta."),
    ("is-IS", "Ég á 7 hesta og 77 kindur.", "Ég á sjö hesta og sjötíu og sjö kindur."),
]


@pytest.mark.parametrize(("tag", "text", "expected"), NO_FILE_OWNER + NO_FILE_LAO + NO_FILE_ICELANDIC)
def test_a_language_with_no_file_reads_each_number_word_from_its_one_owner(tag, text, expected):
    assert normalize(text, tag) == expected
    assert normalize(expected, tag) == expected


@pytest.mark.parametrize("tag", ["lo", "lo-LA"])
def test_a_lao_number_holds_no_thai_letter(tag):
    """The Thai block is U+0E00 to U+0E7F, and Lao is U+0E80 to U+0EFF (The Unicode Standard, Thai and Lao blocks)."""
    spoken = normalize("0 7 42 100 1234 21000 150000 1000000 -5", tag)
    assert not [char for char in spoken if "\u0e00" <= char <= "\u0e7f"], spoken


@pytest.mark.parametrize("tag", ["is", "is-IS"])
def test_no_icelandic_number_reads_the_word_for_sea(tag):
    """sjó is a form of sjór, "sea" (Íslensk nútímamálsorðabók). No path gives the RBNF word sjóhundrað either: numtag
    writes up to 10^18 - 1, and RBNF reads no number of 19 digits."""
    for number in (*range(1001), 1700, 2700, 17_700, 700_000, 7 * 10**17, 10**15 + 700, 10**18 - 1):
        spoken = normalize(str(number), tag)
        assert not any(char.isdigit() for char in spoken) and "sjó" not in spoken, (number, spoken)


def test_a_language_with_no_file_and_no_rbnf_reads_only_the_lexicon():
    assert supports("tlh").forms == {"lexicon"}
    assert normalize("jIH 3", "tlh") == "jIH 3"


def test_the_module_table_lists_every_code_of_every_language_file():
    from importlib import import_module

    from text2spoken.core.language import LANGUAGE_MODULES

    modules = {name: import_module(f"text2spoken.lang.{name}").LANGUAGE for name in language_files()}
    assert LANGUAGE_MODULES == module_table(modules)


def test_a_module_that_raises_a_key_error_at_import_is_not_an_unknown_code(monkeypatch):
    from text2spoken.core import language

    def broken(name):
        raise KeyError("inside the module")

    monkeypatch.setitem(language.LANGUAGE_MODULES, "qaz", "qaz")
    monkeypatch.setattr(language, "import_module", broken)
    with pytest.raises(KeyError, match="inside the module"):
        language_file("qaz")
    assert language_file("qay") is None
    assert "qaz" in language._Registry() and "qay" not in language._Registry()


def test_a_call_imports_only_the_language_file_that_it_reads():
    import subprocess
    import sys

    probe = ("import sys; from text2spoken import normalize; normalize('12 euros', 'pt-PT'); normalize('3', 'xx'); "
             "print(sorted(m for m in sys.modules if m.startswith('text2spoken.lang.')))")
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout
    assert out.strip() == "['text2spoken.lang._pt_data', 'text2spoken.lang._pt_electronic', 'text2spoken.lang.pt']"
