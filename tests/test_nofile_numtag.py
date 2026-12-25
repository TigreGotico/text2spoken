"""A language with no file reads cardinals through numtag where `numtag.writer_languages()` lists it."""
import copy
import importlib.metadata
from dataclasses import replace
from decimal import Decimal

import numtag
import pytest
from unicode_rbnf import RbnfEngine

from text2spoken import SayAs, distributions, normalize, revision
from text2spoken.core import spellers
from text2spoken.core.language import core_language, language_file, rbnf_locales, resolve
from text2spoken.core.spans import Features, Form
from text2spoken.params import GrammaticalGender, NormalizationParams

CORE = ("text2spoken", "linguatag", "quebra-frases", "unicode-rbnf")

NUMTAG_CODES = frozenset(code.split("-")[0] for code in numtag.writer_languages())
"""The languages that numtag writes."""

# The words of `numtag.spell` for the same value, written out. The parser reads sv "etthundra", ms "kosong" and
# cs "milion", and reads no mwr number.
READINGS = [
    ("sv", "100", "hundra"),
    ("sv", "1000", "tusen"),
    ("ms", "0", "sifar"),
    ("ms", "-5", "minus lima"),
    ("cs", "1000000", "jeden milion"),
    ("cs", "-5", "minus pět"),
    ("mwr", "7", "सात"),
    ("mwr", "-5", "ऋण पाच"),
    ("ne", "7", "सात"),
    ("pl", "21", "dwadzieścia jeden"),
    ("pl", "3,50", "trzy przecinek pięć zero"),
    ("sv", "3,500", "tre komma fem noll noll"),
    ("hu", "1772", "ezerhétszázhetvenkettő"),
    ("hu", "2001", "kétezer-egy"),
    ("hu", "3016", "háromezer-tizenhat"),
    ("hu", "47563", "negyvenhétezer-ötszázhatvanhárom"),
    ("hu", "7490530", "hétmillió-négyszázkilencvenezer-ötszázharminc"),
    ("az", "1000000000000", "bir trilyon"),
    ("fi", "1000000", "miljoona"),
    ("fi", "21", "kaksikymmentäyksi"),
    ("et", "100", "sada"),
    ("et", "1000", "tuhat"),
    ("fa", "1000", "هزار"),
    ("fa", "21", "بیست و یک"),
    ("fy", "21", "ienentweintich"),
    ("fy", "-5", "min fiif"),
    ("fy", "3,5", "trije komma fiif"),
]
"""The Hungarian rows are the examples of AkH 12 point 291 a): one word up to 2000, then a hyphen between the groups
of three digits."""


@pytest.mark.parametrize(("lang", "text", "spoken"), READINGS)
def test_a_language_with_no_file_reads_cardinals_through_numtag(lang, text, spoken):
    assert language_file(lang) is None
    assert normalize(text, lang) == spoken


BULGARIAN_COUNTS = [("1 лев", "един лев"), ("2 лева", "два лева"), ("21 лева", "двайсет и един лева"),
                    ("302 лева", "триста и два лева"), ("-2 градуса", "минус два градуса")]
"""ИБЕ БАН, https://ibl.bas.bg/ezikovispravki/vaprosi/chislitelni-imena-sheyset-i-shestdeset-7-klas-7-i-klas-vii-klas-39-oto-2014-a-5/2209:
"осемдесет и една хиляди триста и два лева"; ИБЕ БАН, https://ibl.bas.bg/pishi_pravilno/ne-edna-i-dve-greshki/: "един
стол", "два – за мъжки род: два телефона"."""


@pytest.mark.parametrize(("text", "spoken"), BULGARIAN_COUNTS)
def test_a_bulgarian_count_is_masculine(text, spoken):
    assert language_file("bg") is None
    assert normalize(text, "bg-BG") == spoken


@pytest.mark.parametrize(("text", "spoken", "gender"), [("2 лева", "два лева", "masculine"),
                                                       ("2,5 лева", "две цяло и пет лева", "neuter")])
def test_a_bulgarian_number_asks_numtag_for_its_gender(text, spoken, gender, monkeypatch):
    """The reading does not depend on the gender that numtag writes by default."""
    normalize(text, "bg-BG")  # core_language spells the minus word with no gender, once in a process
    genders = []

    def spell(*args, **kwargs):
        genders.append(kwargs["gender"])
        return numtag_spell(*args, **kwargs)

    numtag_spell = numtag.spell
    monkeypatch.setattr(numtag, "spell", spell)
    assert normalize(text, "bg-BG") == spoken
    assert set(genders) == {gender}


BULGARIAN_DECIMALS = [("1,5", "едно цяло и пет"), ("2,5", "две цяло и пет"), ("2,5 лева", "две цяло и пет лева"),
                      ("-1,5", "минус едно цяло и пет")]
"""P. Kancheva, «Числително име», Medical University Sofia, 2016,
https://deos.mu-sofia.bg/sector_bulgarian_programs/materiali/grammar/7%20numerale.pdf:
"1.25 - едно цяло и двадесет и пет", "2.365 - две цяло и триста шестдесет и пет"."""


@pytest.mark.parametrize(("text", "spoken"), BULGARIAN_DECIMALS)
def test_the_whole_part_of_a_bulgarian_decimal_is_neuter(text, spoken):
    assert normalize(text, "bg-BG") == spoken


SLOVENE_COUNTS = [("2 stola", "dva stola"), ("102 stola", "sto dva stola"), ("-2", "minus dva"), ("3", "tri"),
                  ("4", "štiri"), ("22", "dvaindvajset")]
"""Lektorsko društvo Slovenije, "Količine in števniki" (https://www.lektorsko-drustvo.si/wp-content/uploads/2022/02/19-jp-Kolicine-in-stevniki1.pdf):
"en stol, dva stola, trije stoli". Of a number with no noun: "zborno pravilno štejemo: nič, ena, dve, tri, štiri", and
"pogovorno štetje nič/nula, ena, dva, tri, štiri" is the colloquial count. The row "-2" has the colloquial form."""


@pytest.mark.parametrize(("text", "spoken"), SLOVENE_COUNTS)
def test_a_slovene_two_keeps_dva(text, spoken):
    assert language_file("sl") is None
    assert normalize(text, "sl-SI") == spoken


@pytest.fixture
def numtag_with_dva(monkeypatch):
    """The installed numtag, with "dva" in the variant names of the Slovene cardinal, as numtag#937 adds it."""
    capabilities = numtag.capabilities

    def with_dva(code):
        found = copy.deepcopy(capabilities(code))
        if code == "sl":
            found["forms"]["cardinal"]["names"] = ["dva"]
        return found

    monkeypatch.setattr(numtag, "capabilities", with_dva)
    spellers.numtag_forms.cache_clear()
    spellers.count_variant.cache_clear()
    yield
    spellers.numtag_forms.cache_clear()
    spellers.count_variant.cache_clear()


@pytest.mark.parametrize(("text", "gender", "variants"), [("2 stola", None, {"dva"}), ("-2", None, {"dva"}),
                                                          ("2", GrammaticalGender.FEMININE, {None})])
def test_a_slovene_count_asks_numtag_for_dva_only_with_no_gender(text, gender, variants, numtag_with_dva, monkeypatch):
    """The test records the variant of each call, because numtag 4.33.2a1 refuses "dva"."""
    request = resolve("sl-SI", NormalizationParams())
    speller = core_language("sl").spellers[Form.CARDINAL]
    asked = []

    def spell(*args, variant=None, **kwargs):
        asked.append(variant)
        return numtag_spell(*args, **kwargs)

    numtag_spell = numtag.spell
    monkeypatch.setattr(numtag, "spell", spell)
    if gender:
        assert speller.cardinal(text, Features(gender=gender), request) == "dve"
    else:
        normalize(text, "sl-SI")
    assert set(asked) == variants


def test_every_language_that_numtag_writes_and_has_no_file_names_numtag():
    codes = sorted(code for code in NUMTAG_CODES if language_file(code) is None)
    assert {"az", "cs", "et", "fa", "fi", "fy", "he", "hu", "ms", "mwr", "ne", "pl", "sv"} <= set(codes)
    for code in codes:
        assert "numtag" in distributions(code)
    assert revision("ms") == "t2s2:" + ";".join(
        f"{name}=={importlib.metadata.version(name)}" for name in (*CORE, "numtag", "chronologia"))


RBNF_CODES = sorted(code for code in rbnf_locales() if "_" not in code and language_file(code) is None
                    and code not in NUMTAG_CODES)
"""The languages that read through RBNF with the installed numtag."""


def test_a_language_that_numtag_does_not_write_reads_through_rbnf():
    assert RBNF_CODES
    for code in RBNF_CODES:
        assert "numtag" not in distributions(code)
        assert type(core_language(code).spellers[Form.CARDINAL]) is spellers.RbnfSpeller
        assert normalize("7", code) != "7"


def test_vietnamese_reads_the_same_words_through_each_writer():
    """The words of CLDR `vi` `spellout-cardinal`: "1000: ←← nghìn[ →→];", "100: ←← trăm[ →→];", "90: ←← mươi"."""
    assert language_file("vi") is None
    assert ("numtag" in distributions("vi")) == ("vi" in NUMTAG_CODES)
    assert normalize("1999", "vi") == "một nghìn chín trăm chín mươi chín"


WELSH = [("999", "naw cant a naw deg naw" if "cy" in NUMTAG_CODES else "naw cant naw deg naw"),
         ("1000", "un mil"), ("1984", "un mil naw cant wyth deg pedwar"),
         ("2026", "dau mil dau ddeg chwech"), ("-1984", "minws un mil naw cant wyth deg pedwar"),
         ("1984.5", "un mil naw cant wyth deg pedwar pwynt pump")]
"""CLDR RBNF `cy`, `spellout-cardinal-masculine`, read by hand: "1: un;", "2: dau;", "4: pedwar;", "5: pump;",
"6: chwech;", "9: naw;", "20: dau ddeg[ →→];", then a count before "deg", "cant" and "mil", "x.x: ←← pwynt →→;" and
"-x: minws →→;". The Welsh writer of numtag joins the hundreds to the rest with "a"."""


@pytest.mark.parametrize(("text", "spoken"), WELSH)
def test_a_welsh_number_reads_on_both_sides_of_999(text, spoken):
    """A numtag writer of Welsh that stops at 999 leaves the larger numbers to RBNF."""
    assert normalize(text, "cy-GB") == spoken


@pytest.fixture
def swedish_to_999(monkeypatch):
    """The installed numtag, with a Swedish writer that stops at 999. `spell` takes no larger number."""
    capabilities, numtag_spell = numtag.capabilities, numtag.spell

    def short(code):
        found = copy.deepcopy(capabilities(code))
        if code == "sv":
            found["forms"]["cardinal"]["maximum"] = "999"
        return found

    def spell(value, *args, **kwargs):
        assert abs(float(value)) < 1000
        return numtag_spell(value, *args, **kwargs)

    monkeypatch.setattr(numtag, "capabilities", short)
    monkeypatch.setattr(numtag, "spell", spell)
    spellers.numtag_forms.cache_clear()
    core_language.cache_clear()
    yield
    spellers.numtag_forms.cache_clear()
    core_language.cache_clear()


@pytest.mark.parametrize("number", ["999", "1000", "1984", "2026", "-2026", "-999", "1984.5", "-1984.5", "999.5"])
def test_a_number_above_the_maximum_of_numtag_reads_through_rbnf(number, swedish_to_999):
    speller = core_language("sv").spellers[Form.DECIMAL if "." in number else Form.CARDINAL]
    request = resolve("sv-SE", NormalizationParams())
    integer, _, fraction = number.lstrip("-").partition(".")
    name = ("negative_" if number[0] == "-" else "") + ("decimal" if fraction else "cardinal")
    spoken = getattr(speller, name)(integer, *([fraction] if fraction else []), Features(), request)
    if int(integer) > 999:
        engine = RbnfEngine.for_language("sv")
        rule_set = "spellout-numbering" if fraction else next(
            name for name in spellers.CARDINAL_RULE_SETS if name in engine.rulesets)
        assert spoken == engine.format_number(Decimal(number), ruleset_names=[rule_set]).text
    else:
        assert spoken == numtag.spell(number, "sv", **({"decimals": "digits"} if fraction else {}))[0].text


def test_the_core_drops_the_comma_that_a_writer_puts_between_words(monkeypatch):
    """A comma is written style and no word: a TTS voice reads it as a pause. The core drops it from the RBNF words too."""
    numtag_spell = numtag.spell

    def spell(value, *args, **kwargs):
        found = numtag_spell(value, *args, **kwargs)
        return [replace(found[0], text="tre tusen, fem hundra")] if value == "3500" else found

    monkeypatch.setattr(numtag, "spell", spell)
    assert normalize("3500", "sv") == "tre tusen fem hundra"


def test_a_number_above_the_maximum_of_numtag_stays_as_written():
    above = "12345678901234567890"
    assert int(above) > int(numtag.capabilities("cs")["forms"]["cardinal"]["maximum"])
    assert normalize(above, "cs") == above
    assert distributions("cs") == (*CORE, "numtag", "chronologia")


def test_a_number_above_the_maximum_without_a_parser_stays_as_written():
    maximum = numtag.capabilities("mwr")["forms"]["cardinal"]["maximum"]
    assert normalize(maximum + "0", "mwr") == maximum + "0"


def test_a_say_as_ordinal_reads_through_numtag():
    """The ordinal of numtag, where the parser reads 101 as "al sutălea primul"."""
    assert normalize("101", "ro", say_as=SayAs(interpret_as="ordinal")) == "al o sută unulea"


DECIMALS_WITH_ZEROS = [
    ("sv", "1,50", "ett komma fem noll"),
    ("sv", "0,05", "noll komma noll fem"),
    ("sv", "-1,50", "minus ett komma fem noll"),
    ("pl", "2,10", "dwa przecinek jeden zero"),
    ("tr", "3,10", "üç virgül bir sıfır"),
    ("tr", "1,05", "bir virgül sıfır beş"),
    ("it", "1,80", "uno virgola otto zero"),
    ("it", "2,00", "due virgola zero zero"),
]


@pytest.mark.parametrize(("lang", "text", "spoken"), DECIMALS_WITH_ZEROS)
def test_a_decimal_reads_the_zeros_that_are_written(lang, text, spoken):
    assert normalize(text, lang) == spoken


@pytest.mark.parametrize(("lang", "text"), [("sv", "2,00"), ("pl", "2,00"), ("tr", "3,00"), ("sv", "-2,00"),
                                            ("tr", "-3,00")])
def test_a_decimal_of_a_fraction_of_zeros_stays_as_written_in_a_language_with_no_file(lang, text):
    assert language_file(lang) is None
    assert normalize(text, lang) == text


HEBREW = [("5", "חמש"), ("-5", "מינוס חמש"), ("3.5", "שלוש נקודה חמש"), ("2024", "אלפיים עשרים וארבע")]
"""The feminine words of numtag, which Hebrew counts with when no noun follows."""


@pytest.mark.parametrize(("text", "spoken"), HEBREW)
def test_hebrew_reads_cardinals_decimals_and_years_through_numtag(text, spoken):
    assert distributions("he-IL") == (*CORE, "numtag")
    assert normalize(text, "he") == spoken


@pytest.mark.parametrize(("number", "ordinal"), [("3", "שלישי"), ("11", "אחד עשר"), ("21", "עשרים ואחד"),
                                                 ("100", "מאה")])
def test_hebrew_reads_an_ordinal_through_rbnf(number, ordinal):
    """numtag writes the Hebrew ordinals 1 to 10 only; the words are RBNF `spellout-ordinal-masculine` of CLDR he."""
    assert normalize(number, "he", say_as=SayAs(interpret_as="ordinal")) == ordinal


@pytest.mark.skipif("mt" not in numtag.writer_languages(), reason="numtag has no Maltese writer")
@pytest.mark.parametrize(("text", "spoken"), [
    ("sitt sigħat: 6 sigħat", "sitt sigħat: sitt sigħat"),
    ("5 minuti", "ħames minuti"),
    ("-5 minuti", "minus ħames minuti"),
    ("2 snin", "żewġ snin"),
    ("14 sena", "erbatax-il sena"),
    ("100 siegħa", "mitt siegħa"),
    ("48 siegħa", "tmienja u erbgħin siegħa"),
    ("22 sena", "tnejn u għoxrin sena"),
    ("1 siegħa", "wieħed siegħa"),
    ("It-temp 7 illum", "It-temp sebgħa illum"),
    ("Hemm 5.", "Hemm ħamsa."),
    ("14-il sena", "erbatax-il sena"),
    ("Il-paragrafu 5, sena wara", "Il-paragrafu ħamsa, sena wara"),
    ("5 - minuti", "ħamsa - minuti"),
    ("5 g\u0307img\u0127at", "ħames g\u0307img\u0127at"),
])
def test_a_maltese_number_before_a_noun_takes_the_attributive_form(text, spoken):
    """English Wiktionary: siegħa, "minn sitt sigħat" and "tmienja u erbgħin siegħa" (Laws of Malta, chapter 68,
    article 6); sena, "l’erbatax il sena"; ħdax, "ħdax-il", the attributive form; ħamsa, "The absolute form is used
    without a following noun". `mitt` is the form of CLDR mt.xml %spellout-cardinal-masculine. The row of 1 pins the
    masculine, because the core reads no gender."""
    assert normalize(text, "mt-MT") == spoken
    assert normalize(spoken, "mt-MT") == spoken


@pytest.mark.parametrize("tag", ["sr-Latn", "sr-Latn-RS", "sr-Latn-BA", "sr-Latn-ME", "sr-ME"])
def test_a_serbian_tag_in_latin_script_reads_latin_words(tag):
    """CLDR 49 likelySubtags.xml: sr_ME is sr_Latn_ME."""
    assert normalize("1999", tag) == "hiljadu devetsto devedeset i devet"
    assert normalize("1999", "sr-BA") == "хиљаду деветсто деведесет и девет"
    assert normalize("2026", tag, say_as=SayAs(interpret_as="digits")) == "dva nula dva šest"
    assert normalize("2026", tag, say_as=SayAs(interpret_as="characters")) == "dva nula dva šest"
