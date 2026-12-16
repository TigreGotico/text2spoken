"""Arabic readings that need params or hints, which a row of tests/data cannot give. Each expected value comes from
the cited source, never from a run of the code."""
import random
import re
import tomllib
from pathlib import Path

import pytest
from packaging.requirements import Requirement

from text2spoken import Features, NormalizationParams, SayAs, analyze, effective_params, normalize, render
from text2spoken.core.language import resolve
from text2spoken.errors import DeclinedReading
from text2spoken.lang.ar import LECT_REGIONS, SERVES, SPELLER
from text2spoken.params import FrozenMap, GrammaticalGender

MASCULINE, FEMININE = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE


def test_the_colloquial_register_reads_every_number_oblique():
    # Ryding 2005, p. 343, note 11: spoken Arabic reduces the tens to the genitive-accusative form in -iina.
    params = NormalizationParams(register="colloquial")
    assert normalize("الطقس 20% جميل", "ar", params) == "الطقس عشرين في المئة جميل"


def test_default_gender_counts_a_feminine_noun():
    # Ryding 2005, p. 334: three before a feminine noun is thalaath.
    params = NormalizationParams(default_gender=FrozenMap({"ar": GrammaticalGender.FEMININE}))
    assert normalize("العدد 3", "ar", params) == "العدد ثلاث"


def test_a_hint_gives_the_gender_of_the_counted_noun():
    # Ryding 2005, p. 334: three before a feminine noun is thalaath.
    assert render(analyze("العدد 3", "ar"), {6: Features(gender=GrammaticalGender.FEMININE)}) == "العدد ثلاث"


# Wright 1896, sections 328-330: the ordinal of 21 is "al-haadii wa-l-'ishruuna" in the nominative, "-iina" in the
# genitive.
ORDINALS = [
    (MASCULINE, "nominative", 3, "الثالث"), (MASCULINE, "nominative", 21, "الحادي والعشرون"),
    (MASCULINE, "nominative", 99, "التاسع والتسعون"), (MASCULINE, "oblique", 3, "الثالث"),
    (MASCULINE, "oblique", 21, "الحادي والعشرين"), (MASCULINE, "oblique", 99, "التاسع والتسعين"),
    (FEMININE, "nominative", 3, "الثالثة"), (FEMININE, "nominative", 21, "الحادية والعشرون"),
    (FEMININE, "nominative", 99, "التاسعة والتسعون"), (FEMININE, "oblique", 3, "الثالثة"),
    (FEMININE, "oblique", 21, "الحادية والعشرين"), (FEMININE, "oblique", 99, "التاسعة والتسعين"),
]


@pytest.mark.parametrize("gender, case, number, words", ORDINALS)
def test_an_ordinal_to_99_reads_in_both_genders_and_cases(gender, case, number, words):
    request = resolve("ar", NormalizationParams())
    assert SPELLER.ordinal(str(number), Features(gender=gender, case=case), request) == words


def test_an_ordinal_from_100_stays_as_written_and_a_lect_reads_the_ordinal_of_ar():
    colloquial = NormalizationParams(register="colloquial")
    assert normalize("القرن 21", "ar") == "القرن الحادي والعشرون"
    assert normalize("القرن 21", "ar", colloquial) == "القرن الحادي والعشرين"
    for tag in ("ar", "arz", "apc"):
        with pytest.raises(DeclinedReading):
            SPELLER.ordinal("100", Features(gender=MASCULINE), resolve(tag, colloquial))
    for tag in ("arz", "apc"):
        features = Features(gender=MASCULINE, case="oblique")
        assert SPELLER.ordinal("21", features, resolve(tag, colloquial)) == "الحادي والعشرين"


def test_the_colloquial_register_reads_a_rank_ordinal_and_a_construct_oblique():
    # The README lists this reading as a choice with no source: Ryding 2005, p. 343, note 11, gives the spoken
    # genitive-accusative for the tens only. The oblique forms are those of p. 359, l-Haadii wa-l-'ishriina in the
    # genitive, and p. 350, mi'ataa 'alf-in, with -ay in the oblique.
    params = NormalizationParams(register="colloquial")
    assert normalize("القرن 21", "ar", params) == "القرن الحادي والعشرين"
    assert normalize("سعرها 200,000 ريال", "ar", params) == "سعرها مئتي ألف ريال"


@pytest.mark.parametrize("code", SERVES)
def test_a_spoken_lect_reads_in_the_colloquial_register(code):
    # Ryding 2005, p. 166: "colloquial forms of Arabic do not have case marking". arb is Standard Arabic (ISO 639-3).
    assert effective_params(code).register == ("formal" if code == "arb" else "colloquial")


@pytest.mark.parametrize("tag", ["ar", "ar-001", "ar-EG", "ar-MA", "ar-SA"])
def test_standard_arabic_reads_in_the_formal_register(tag):
    assert effective_params(tag).register == "formal"


def test_each_lect_but_standard_arabic_has_a_region():
    assert set(LECT_REGIONS) == set(SERVES) - {"arb"}


@pytest.mark.parametrize("code", SERVES)
def test_the_writer_reads_each_lect(code):
    """numtag reads the number words of Modern Standard Arabic for each member of the macrolanguage `ara`."""
    spoken = normalize("الطقس 13 جميل 250 جدا", code)
    assert not any(char.isdigit() for char in spoken), spoken


# The rows of issue #166. A lect has no case marking (Ryding 2005, p. 166): the nominative endings -aan and -uun of
# اثنان, مئتان and ثلاثون never appear. Ryding 2005, p. 343, note 11, gives the spoken tens in -iina; p. 350 gives the
# oblique mi'atayn. numtag has no lexicon for acm and ayl, so they read these oblique words of Modern Standard Arabic.
LECTS_166 = ["acm", "acw", "aeb", "afb", "arq", "ars", "ary", "arz", "ayl"]
TEXTS_166 = ["الكتاب 7 الجديد 42 على 1234", "mama 7 ana 42 sule 1234"]
READINGS_166 = {
    "الكتاب 7 الجديد 42 على 1234": "الكتاب سبعة الجديد اثنين وأربعين على ألف ومئتين وأربعة وثلاثين",
    "mama 7 ana 42 sule 1234": "mama سبعة ana اثنين وأربعين sule ألف ومئتين وأربعة وثلاثين",
}
NOMINATIVE_ENDING = re.compile(r"(?:ان|ون)(?=\s|$)")


@pytest.mark.parametrize("tag", LECTS_166)
@pytest.mark.parametrize("text", TEXTS_166)
def test_a_lect_reads_its_numbers_without_case_endings(tag, text):
    spoken = normalize(text, tag)
    assert NOMINATIVE_ENDING.search(spoken) is None, spoken
    assert normalize(spoken, tag) == spoken


@pytest.mark.parametrize("tag", ["acm", "ayl"])
@pytest.mark.parametrize("text", TEXTS_166)
def test_a_lect_with_no_numtag_lexicon_reads_the_oblique_standard_words(tag, text):
    assert normalize(text, tag) == READINGS_166[text]


# Egyptian: Dirr 1904, pp. 24 and 26: etnén, mítén, telátín. Hijazi: Omar 1975, Saudi Arabic Basic Course, printed
# p. 68, Arabic column: «ثلثعش» 13, «ميتين» 200, «خمسين» 50.
EGYPTIAN_1234 = "ألف وميتين وأربعة وتلاتين"
HIJAZI_13_250 = "الطقس ثلثعش جميل ميتين وخمسين جدا"


def test_egyptian_reads_its_own_number_words():
    assert normalize("على 1234", "arz-EG") == f"على {EGYPTIAN_1234}"


def test_hijazi_reads_its_own_number_words():
    assert normalize("الطقس 13 جميل 250 جدا", "acw-SA") == HIJAZI_13_250


def test_one_lect_never_reads_the_cached_words_of_another():
    assert normalize("على 1234", "arz-EG") == f"على {EGYPTIAN_1234}"
    assert normalize("الطقس 13 جميل 250 جدا", "acw-SA") == HIJAZI_13_250
    # Omar 1975, printed pp. 59 and 68: «أربعة» 4, «ميتين» 200, «ثلاثين» 30, where Egyptian has تلاتين.
    assert normalize("على 1234", "acw-SA") == "على ألف وميتين وأربعة وثلاثين"
    # Ryding 2005, p. 350: the oblique mi'atayn after a preposition.
    assert normalize("على 1234", "ar") == "على ألف ومئتين وأربعة وثلاثين"


# The words of the table of English Wikipedia, "Levantine Arabic grammar", Numerals (revision 1368977674) are
# dialect words, which numtag writes for the Levantine tags `apc` and `ajp`.
LEVANTINE_CELLS = [("30", "تلاتين"), ("102", "مية وتنين"), ("200", "ميتين"), ("300", "تلتمية"), ("13", "تلتعش")]


@pytest.mark.parametrize(("digits", "words"), LEVANTINE_CELLS)
def test_levantine_reads_the_number_words_of_levantine(digits, words):
    assert normalize(f"الطقس {digits} جدا", "apc") == f"الطقس {words} جدا"


def test_levantine_reads_the_hundreds_and_the_year_in_levantine_words():
    assert normalize("الكتاب 7 الجديد 42 على 1234", "apc") == "الكتاب سبعة الجديد تنين وأربعين على ألف وميتين وأربعة وتلاتين"


def test_the_retired_south_levantine_code_reads_as_levantine():
    # ISO 639-3 change request 2022-006 merged ajp into apc (iso639-3.sil.org, code ajp).
    text = "الطقس 13 جميل 250 جدا 25/7/1930"
    assert normalize(text, "ajp") == normalize(text, "apc")


def test_a_lect_in_the_formal_register_reads_the_literary_words():
    # Ryding 2005, pp. 329 and 348: thalaathat-a 'ashar-a and mi'ataani, the nominative citation forms.
    params = NormalizationParams(register="formal")
    assert normalize("الطقس 13 جميل 250 جدا", "arz", params) == "الطقس ثلاثة عشر جميل مئتان وخمسون جدا"


@pytest.mark.parametrize("tag", ["ar-FR", "ar-TR", "ar-145"])
def test_a_region_with_no_cldr_locale_reads_as_ar_001(tag):
    # Under the CLDR 49 distance, these tags are as close to ar-IQ as to ar-AE, and a tie goes to the first variety.
    assert normalize("15/03/2024", tag) == normalize("15/03/2024", "ar-001") == "الخامس عشر من مارس ألفين وأربعة وعشرين"


def test_a_lect_tag_with_its_region_reads_as_the_bare_lect():
    for code, region in LECT_REGIONS.items():
        assert normalize("الطقس 13 جميل 250 جدا 25/7/1930", f"{code}-{region}") == \
            normalize("الطقس 13 جميل 250 جدا 25/7/1930", code)



ATOMS = (list("0123456789٠١٢٣٤٥٦٧٨٩") + list("#-+$%٪°/:.,;!?()×–−٫٬") + [" ", " ", "\t"]
         + ["الساعة", "في", "من", "إلى", "على", "عن", "حتى", "منذ", "ب", "بـ", "لـ", "و", "عام", "سنة", "سيارة",
            "سيارات", "ساعات", "دقائق", "سنوات", "كتاب", "الطابق", "بالمرتبة", "القرن", "الفئة", "مليون", "ريال",
            "ر.س", "ر. س", "د.إ", "ج.م", "ل.ل", "د.إ.\u200f", "SAR", "AED",
            "US$", "كم", "km", "صباحًا", "صباحا", "مساءً", "مساء", "مارس", "يونيو", "تموز",
            "تشرين الثاني", "غشت", "جويلية", "رقم", "سالب", "1/2", "2/3", "3/4", "14:30", "9:30", "0:15", "1:00",
            "12/03/2024", "13/13/2024", "16:9", "3:16", "1.5", "0.05", "200,000", "45,000", "١٢٫٥", "20-30",
            "10 × 20", "#decade", "الكعكة", "أشخاص", "طلاب", "جميل", "سؤال"])
TAGS = ["ar", "ar-001", "ar-EG", "ar-SA", "ar-MA", "ar-DZ", "ar-TN", "ar-IQ", "ar-LB", "ar-LY", "ar-MR", "arz",
        "ars-SA", "ary", "acw", "afb", "acm", "aeb", "ayl", "arq-DZ", "apd", "shu"]


@pytest.mark.parametrize("seed", range(4))
def test_random_arabic_text_never_raises_and_reads_the_same_on_a_second_pass(seed):
    """Design section 11, on random text built from the written forms, the tables and the varieties of ar.py."""
    rng = random.Random(seed)
    for _ in range(500):
        tag = rng.choice(TAGS)
        text = "".join(rng.choice(ATOMS) + rng.choice(["", " "]) for _ in range(rng.randint(1, 25)))
        once = normalize(text, tag)
        assert normalize(once, tag) == once, (tag, text, once)


SPEEDS_BEFORE_A_KEPT_NUMBER = [
    "السرعة القصوى 250 كم/س 2 باب", "السرعة القصوى 250 كم/س، 2 باب", "السرعة القصوى 250 كم/س - 2 باب",
    "تسير بسرعة 60 km/h 2 ساعة يوميا", "السرعة 120 km/h 2 سيارة", "السرعة 5 km/h 2 مرة", "السرعة 120 km/h 2 م",
    "السرعة 120 km/h 2 ليلا", "السرعة 120 km/h 2 والسرعة الدنيا 60", "السرعة 120 km/h 2 و 3",
    "السرعة 120 km/h 2 إلى 3", "السرعة 120 km/h 2، والوزن 5 kg", "المشي بسرعة 5 كم/س 2 إلى 3 مرات في الأسبوع",
    "امش بسرعة 6 km/h 2 إلى 3 ساعات يوميا", "سرعة الرياح 40 كم/س 2 ليلا", "السرعة القصوى 250 كم/س، 2 والوزن 1500 كغم",
    "السرعة 120 كم/س 2 ظهرا", "السرعة 120 كم/س 2 والنصف", "تسارع من 0 إلى 100 كم/س 2 إلى 3 ثوان أقل",
    "السرعة 120 km/h 2 بعد الظهر", "السرعة 120 km/h ٢ ليلا", "السرعة 120 km/h 02 م", "السرعة 120 km/h 1 ليلا",
    "السرعة القصوى مئتان وخمسون كيلومترا في الساعة، 2 باب", "سرعة الرياح أربعون كيلومترا في الساعة 2 ليلا",
    "السرعة مئة وعشرون كيلومترا في الساعة 2 إلى 3"]


def test_one_or_two_after_a_joined_fi_al_saaca_stays_as_written():
    """في with the joined و still makes 1 and 2 before a counted word stay as written."""
    assert normalize("وفي الساعة 2 م", "ar") == "وفي الساعة 2 م"


@pytest.mark.parametrize("text", SPEEDS_BEFORE_A_KEPT_NUMBER)
def test_a_number_kept_after_a_speed_stays_on_a_second_pass(text):
    """Design section 11. A speed reads في الساعة after its unit. A number that the first pass keeps as written,
    such as 2 before a word (Ryding 2005, p. 333), must not read as an hour on a second pass."""
    once = normalize(text, "ar")
    assert "الثانية" not in once
    assert normalize(once, "ar") == once


@pytest.mark.parametrize(("text", "spoken"), [
    ("الساعة 13 11", "الساعة 13 أحد عشر"), ("في الساعة 0 3", "في الساعة 0 ثلاثة"),
    ("الساعة 0 11 الصباح", "الساعة 0 أحد عشر الصباح"), ("وفي الساعة 13 2-3", "وفي الساعة 13 اثنان إلى ثلاثة"),
    ("الساعة 13 و3", "الساعة 13 وثلاثة"), ("حتى الساعة 13 قتيلا", "حتى الساعة 13 قتيلا"),
    ("الساعة 1 و30 دقيقة", "الساعة 1 وثلاثون دقيقة"), ("الساعة 2 و3 دقائق", "الساعة الثانية وثلاث دقائق")])
def test_an_hour_with_no_clock_reading_stays_as_written_whatever_follows(text, spoken):
    """Design section 11. 0, 1 and 13 have no clock reading here. A second pass reads the number after them as a
    word, so they stay as written before a number and before a word alike."""
    assert normalize(text, "ar") == spoken
    assert normalize(spoken, "ar") == spoken


def test_the_base_install_holds_no_number_parser():
    """ar.py reads numbers with numtag, which the base install holds (design section 12)."""
    project = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    names = {Requirement(line).name for line in project["dependencies"]}
    assert "numtag" in names
    assert "ovos-number-parser" not in names


@pytest.mark.parametrize("number", ["12", "13"])
def test_a_levantine_number_above_three_has_no_gender(number):
    """Wikipedia, "Levantine Arabic grammar" (oldid 1368977674), silver: "Numbers larger than 3 do not have gender"."""
    masculine = normalize(f"عندي {number} كتاب.", "apc")
    assert normalize(f"عندي {number} قطة.", "apc") == masculine.replace("كتاب", "قطة")


@pytest.mark.parametrize("text, expected", [
    ("العدد 1000000000000", "العدد ترليون"),
    ("العدد 2000000000000", "العدد ترليونان"),
])
def test_a_trillion_reads_through_numtag(text, expected):
    assert normalize(text, "ar") == expected


@pytest.mark.parametrize("number, features, words", [
    (2, Features(case="oblique"), "اثنين"),  # Wright 1896, vol. I, section 333: «اثْنَيْنِ اثْنَيْنِ»
    (2, Features(), "اثنان"),
    (300, Features(gender=FEMININE), "ثلاثمئة"),  # Wright 1896, vol. I, section 325, Rem. b: often one word
    (1305, Features(gender=MASCULINE), "ألف وثلاثمئة وخمسة"),
])
def test_a_cardinal_of_the_standard_register_reads_through_numtag(number, features, words):
    assert SPELLER.cardinal(str(number), features, resolve("ar", NormalizationParams())) == words


@pytest.mark.parametrize(("number", "spoken"), [("100", "100"), ("250", "250"), ("3", "الثالث")])
def test_a_say_as_ordinal_that_the_speller_declines_stays_as_written(number, spoken):
    assert normalize(number, "ar", say_as=SayAs(interpret_as="ordinal")) == spoken


def test_a_plain_hundred_still_reads_as_a_cardinal():
    assert normalize("الصفحة 100.", "ar") == "الصفحة مئة."
