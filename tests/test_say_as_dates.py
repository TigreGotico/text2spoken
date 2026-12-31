"""Say-as `date` in a language with no `DATE` reading of its file (design section 17.5), over the language tags of
`test_say_as_languages`.

The tags of `CHRONOLOGIA` compare with `chronologia.spoken.spoken_date`, which the test calls directly. The tags of
`DATES` compare with the CLDR 49 `long` date pattern, or with the pattern of `data/date_readings.json` where that file
cites a source. The test writes each pattern by hand as a template, with the November and February names of the CLDR file
`ca-gregorian.json`, and reads the numbers through numtag or unicode_rbnf. Czech and Ukrainian decline
the ordinal of the day or the year, so their rows are the readings of the cited sources (`CITED`, `CITED_UK`). No expected value comes from text2spoken."""
import json
import re
import warnings
from importlib.resources import files

import pytest
from chronologia.spoken import spoken_date
from numtag import spell, writer_languages
from unicode_rbnf import RbnfEngine

from text2spoken import NormalizationParams, ParameterNotHonouredWarning, SayAs, UnsupportedParameterError, normalize
from text2spoken.core.dates import date_readings, long_date

from tests.test_say_as_languages import TAGS


def rbnf(tag: str, number: int, rule_set: str) -> str:
    language = tag.split("-")[0]
    return RbnfEngine.for_language(language).format_number(number, ruleset_names=[rule_set]).text_by_ruleset[rule_set]


def words(text: str) -> str:
    """The words of a number, with no comma: the writers and RBNF write a comma between the parts of some numbers,
    which text2spoken does not read."""
    return " ".join(text.replace(",", " ").split())


def numtag_writer(tag: str):
    return lambda number: spell(str(number), tag)[0].text


def ca_order(number: int) -> str:
    """A Catalan day or year takes u, not un (the sources of `test_a_catalan_day_and_year_take_u`)."""
    return re.sub("un$", "u", spell(str(number), "ca-ES")[0].text)


def rule_set(tag: str, name: str):
    return lambda number: words(rbnf(tag, number, name))


SWAHILI = {1: "moja", 2: "mbili", 9: "tisa", 11: "kumi na moja", 2000: "elfu mbili",
           2026: "elfu mbili na ishirini na sita" if "sw" in writer_languages() else "elfu mbili ishirini na sita"}
"""The Swahili numbers of the rows. Wikipedia ya Kiswahili, "Ugaidi Kusini kwa Sahara", writes "elfu mbili na sita (2006)"
and "elfu mbili na kumi na moja (2011)": "na" joins the rest to the thousand, and numtag writes it. The CLDR rule
"1000: elfu ←←[, →→];" of a numtag with no Swahili writer has no "na"."""


TAMIL = {1: "ஒன்று", 2: "இரண்டு", 9: "ஒன்பது", 11: "பதினொன்று", 2000: "இரண்டாயிரம்", 2026: "இரண்டாயிரத்து இருபத்தாறு"}
"""The Tamil numbers of the rows. English Wiktionary, Module:number list/data/ta: 1, 2, 9 and 11. M. S. Andronov, A
Grammar of Modern and Classical Tamil, 2nd ed. 1989: § 48, p. 86, "iraNTaayiram" (2000); § 48, p. 85, 21 to 99 join
the ten and the unit with "-tt-", as "eNpattaaRu" (86), so 26 is "இருபத்தாறு"; § 49, p. 88, the thousand before a
smaller part has its oblique form, "eNNaayirattu ezhunuuRRu aRupattaintu" (8765)."""


DATES = {
    "ca-ES": ("{d} {MMMM} del {y}", "de novembre", "de febrer", ca_order),
    "gl-ES": ("{d} de {MMMM} de {y}", "novembro", "febreiro", numtag_writer("gl-ES")),
    "tr-TR": ("{d} {MMMM} {y}", "Kasım", "Şubat", numtag_writer("tr-TR")),
    "da-DK": ("{d.} {MMMM} {y}", "november", "februar", rule_set("da-DK", "spellout-numbering")),
    "fi-FI": ("{d.} {MMMM} {y}", "marraskuuta", "helmikuuta", numtag_writer("fi-FI")),
    "et-EE": ("{d.} {MMMM} {y}", "november", "veebruar", numtag_writer("et-EE")),
    "ja-JP": ("{y}年{M}月{d}日", "11月", "2月", rule_set("ja-JP", "spellout-cardinal")),
    "ko-KR": ("{y}년 {MMMM} {d}일", "11월", "2월", rule_set("ko-KR", "spellout-numbering")),
    "hi-IN": ("{d} {MMMM} {y}", "नवंबर", "फ़रवरी", rule_set("hi-IN", "spellout-cardinal")),
    "sw-KE": ("{d} {MMMM} {y}", "Novemba", "Februari", SWAHILI.__getitem__),
    "oc-FR": ("{d} {MMMM} de {y}", "de novembre", "de febrièr", numtag_writer("oc-FR")),
    "vi-VN": ("{d} {MMMM}, {y}", "tháng 11", "tháng 2", rule_set("vi-VN", "spellout-cardinal")),
    "id-ID": ("{d} {MMMM} {y}", "November", "Februari", numtag_writer("id-ID")),
    "cy-GB": ("{d} {MMMM} {y}", "Tachwedd", "Chwefror", rule_set("cy-GB", "spellout-cardinal-masculine")),
    "ta-IN": ("{d} {MMMM}, {y}", "நவம்பர்", "பிப்ரவரி", TAMIL.__getitem__),
}
"""Each tag that reads the CLDR `long` date pattern: the pattern as a template, where `{d.}` is the ordinal day of
`d.`, the November and the February names, and the cardinal of the language, by which the file of the language reads
its numbers. Polish reads the day as the nominative ordinal (Adam Wolański, Poradnia Językowa PWN, "Odczytywanie
daty zapisanej cyfrowo": "Który dziś jest? podajemy liczebnik oznaczający dzień w formie mianownikowej"). Occitan reads `d MMMM 'de' y`, the draft pattern of CLDR main `oc.xml` and the order of glibc
`oc_FR` `date_fmt`."""

ORDINAL_DAYS = {
    "da-DK": lambda number: rbnf("da-DK", number, "spellout-ordinal-common"),
    "fi-FI": lambda number: spell(str(number), "fi-FI", form="ordinal")[0].text,
    "et-EE": lambda number: spell(str(number), "et-EE", form="ordinal")[0].text,
}
"""The ordinal of a day that the pattern writes `d.`, through the ordinal speller of the language."""

CITED = (
    ("cs-CZ", "2010-09-28", "dvacátého osmého září dva tisíce deset"),
    *(("cs-CZ", f"2026-{month:02}-{day:02}", f"{words} dva tisíce dvacet šest") for day, month, words in (
        (1, 1, "prvního ledna"), (14, 2, "čtrnáctého února"), (5, 3, "pátého března"),
        (23, 4, "dvacátého třetího dubna"), (8, 5, "osmého května"), (30, 6, "třicátého června"),
        (6, 7, "šestého července"), (31, 8, "třicátého prvního srpna"), (28, 9, "dvacátého osmého září"),
        (2, 10, "druhého října"), (17, 11, "sedmnáctého listopadu"), (24, 12, "dvacátého čtvrtého prosince"))),
)
"""Dates that decline the ordinal, with the reading of the source. Czech: Czech Online, "Čeština jako cizí jazyk pro
specifické účely", table "The date": "The ordinal numeral indicating the day and the name of the month are used in
the genitive singular masculine/neutral form", with the twelve days and months of the rows, and "28. 9. 2010 =
dvacátého osmého září dva tisíce deset"; the year of the other rows is the cardinal of numtag, as the source
reads it."""

CITED_UK = (
    ("1967-03-07", "сьоме березня тисяча девʼятсот шістдесят сьомого року"),
    ("1967-04-15", "пʼятнадцяте квітня тисяча девʼятсот шістдесят сьомого року"),
    ("1967-09-26", "двадцять шосте вересня тисяча девʼятсот шістдесят сьомого року"),
    ("1967-12-31", "тридцять перше грудня тисяча девʼятсот шістдесят сьомого року"),
    ("1991-08-24", "двадцять четверте серпня тисяча девʼятсот девʼяносто першого року"),
)
"""Ukrainian dates with the reading of the source: Ivanna Voitsekhovych, Ukrainian Lessons, "How to Write Dates in
Ukrainian": the neuter ordinal day "сьоме березня", "п’ятнадцяте квітня", "двадцять шосте вересня", "тридцять перше
грудня", "Двадцять четверте серпня 1991 року", and the year "тисяча дев’ятсот шістдесят сьомого року". The genitive
"першого" of the last row is the table of МійКлас, "Відмінювання та правопис порядкових числівників": "перший —
першого". The rows write the apostrophe as U+02BC, the modifier letter that numtag writes; the source prints U+2019."""

CITED_IS = (
    ("1944-06-17", "sautjándi júní nítján hundruð fjörutíu og fjögur"),
    ("1971-05-01", "fyrsti maí nítján hundruð sjötíu og eitt"),
    ("2021-11-02", "annar nóvember tvö þúsund tuttugu og eitt"),
    ("2026-11-09", "níundi nóvember tvö þúsund tuttugu og sex"),
)
"""Icelandic dates in the CLDR pattern `d. MMMM y`. Jón Friðjónsson, A Course in Modern Icelandic, 1978: § 9.6, p. 122,
"When expressed in Arabic numerals the ordinal numbers are indicated with a period", and p. 123 has "fyrsti", "annar",
"níundi" and "sautjándi"; § 9.7, p. 123, the masculine nominative "fyrsti", which agrees with "dagur", as in "Öskudagur
er fyrsti dagur langaföstu" (Tatoeba 10616939); § 9.9, p. 125, "The neuter gender is always used, however: … b) When
denoting years", with 1971 "nítján hundruð sjötíu og eitt" and 1944 "nítján hundruð fjörutíu og fjögur"."""

NO_DATE = frozenset({"yo-NG", "ha-NG", "tw", "bn-IN"})
"""Tags with no reading of a say-as date. They read no numbers."""

FILES = frozenset({"en-US", "pt-PT", "de-DE", "fr-FR", "es-ES", "it-IT", "ru-RU", "eu-ES", "el-GR", "ar", "apc",
                   "zh-CN"})
"""Tags whose language file reads a date of its own; `apc` reads through the `ar` file."""

CHRONOLOGIA = frozenset({"nl-NL", "pl-PL", "sv-SE", "ro-RO", "hu-HU", "fa-IR", "he-IL"})
"""Tags that read through `chronologia.spoken`."""

assert set(TAGS) == set(DATES) | {tag for tag, _, _ in CITED} | {"uk-UA", "is-IS"} | NO_DATE | FILES | CHRONOLOGIA


def expected(tag: str, day: int, month: int, year: int) -> str:
    template, november, february, cardinal = DATES[tag]
    name = {11: november, 2: february}[month]
    month_name = "".join(cardinal(int(part)) if part.isdigit() else part
                         for part in re.split("([0-9]+)", name))
    ordinal = ORDINAL_DAYS.get(tag)
    return (template.replace("{d.}", ordinal(day) if ordinal else "").replace("{d}", cardinal(day))
            .replace("{MMMM}", month_name).replace("{M}", cardinal(month)).replace("{y}", cardinal(year)))


def say(text: str, tag: str, params: NormalizationParams | None = None, **fields) -> str:
    return normalize(text, tag, params, say_as=SayAs(interpret_as="date", **fields))


@pytest.mark.parametrize("tag", sorted(DATES))
@pytest.mark.parametrize("text,fields,day,month,year", [("2026-11-09", {}, 9, 11, 2026),
                                                         ("01/02/2000", {"format": "dmy"}, 1, 2, 2000),
                                                         ("02/01/2000", {"format": "mdy"}, 1, 2, 2000)])
def test_a_date_reads_the_cldr_long_pattern(tag, text, fields, day, month, year):
    """W3C Note, section 3.1: the date reads in the order of the format. The `long` pattern names the month, as a
    speaker does, and writes no day of the week, which the text does not hold."""
    spoken = say(text, tag, **fields)
    assert spoken == " ".join(expected(tag, day, month, year).split())
    assert normalize(spoken, tag) == spoken


@pytest.mark.parametrize("tag,text,spoken", CITED)
def test_a_date_reads_the_case_of_the_cited_source(tag, text, spoken):
    assert say(text, tag) == spoken
    assert normalize(spoken, tag) == spoken


@pytest.mark.parametrize("text,spoken", CITED_UK)
def test_a_ukrainian_date_reads_the_case_of_the_cited_source(text, spoken):
    assert say(text, "uk-UA") == spoken


@pytest.mark.parametrize("text,spoken", CITED_IS)
def test_an_icelandic_date_reads_a_nominative_day_and_a_neuter_year(text, spoken):
    assert say(text, "is-IS") == spoken
    assert normalize(spoken, "is-IS") == spoken


@pytest.mark.parametrize("text,spoken", [("1967-03-07", "siedmeho marca"), ("2026-11-09", "deviateho novembra"),
                                         ("1978-12-31", "tridsiateho prvého decembra")])
def test_a_slovak_date_reads_the_day_in_the_genitive(text, spoken):
    """Pravidlá slovenského pravopisu, JÚĽŠ SAV, 3rd ed. 2000, the full stop, point 5: «1. januára 1993 (prvého
    januára 1993), 1. január 1993 (prvý január 1993)». Dvonč et al., Morfológia slovenského jazyka (1966), p. 342:
    «7. mája — siedmeho mája», and in a compound ordinal both the ten and the unit
    decline: «roku tisíc deväťsto šesťdesiateho prvého». The test checks the day and the month only: numtag writes the year as one word,
    "tisícdeväťstošesťdesiatsedem", and CLDR sk.xml `spellout-numbering-year` writes "tisíc deväťsto šesťdesiatsedem"."""
    assert say(text, "sk-SK").startswith(spoken + " ")


def test_a_slovak_date_reads_the_genitive_month_of_cldr_and_the_year():
    """CLDR 49 `sk` writes the long date `d. MMMM y` with the genitive month name "marca". The year is a cardinal
    (Dvonč et al. 1966, p. 331), and Pravidlá slovenského pravopisu (2000) writes its hundreds and thousands as one
    word: "Číslovky označujúce stovky a tisícky sa píšu spolu"."""
    assert say("1967-03-07", "sk-SK").endswith(" marca tisícdeväťstošesťdesiatsedem")


@pytest.mark.parametrize("tag,text,spoken", [
    ("hr-HR", "1978-05-01", "prvog svibnja tisuću devetsto sedamdeset osme"),
    ("sl-SI", "2002-02-08", "osmega februarja dva tisoč dve"),
    ("sl-SI", "2002-03-05", "petega marca dva tisoč dve"),
    ("bg-BG", "2026-01-01", "първи януари две хиляди двайсет и шеста година"),
])
def test_a_croatian_slovene_or_bulgarian_date_reads_the_day_as_an_ordinal(tag, text, spoken):
    """Croatian: Milan Moguš, "Kako se čitaju datumi", Jezik, p. 120: «prvog svibnja tisuću devet stotina sedamdeset
    osme»; numtag writes "devetsto" for «devet stotina». Slovene: SSKJ², «osmega februarja», «petega marca», and
    Lektorsko društvo Slovenije, "Količine in števniki" (2014), of the year 2002: «dva tisoč dve». Bulgarian: Речник
    на българския език, «Първи януари»; CLDR `bg` writes the long date `d MMMM y 'г'.`, the year with "година"."""
    assert say(text, tag) == spoken


@pytest.mark.parametrize("tag,text,fields,spoken", [
    ("fa-IR", "1999-12-31", {}, "سی و یکم دسامبر هزار و نهصد و نود و نه"),
    ("fa-IR", "2026-11-09", {}, "نهم نوامبر دو هزار و بیست و شش"),
    ("fa-IR", "01/02/2000", {"format": "dmy"}, "اول فوریهٔ دو هزار"),
    ("fa-IR", "02/01/2000", {"format": "mdy"}, "اول فوریهٔ دو هزار"),
    ("he-IL", "2026-04-22", {}, "עשרים ושניים באפריל אלפיים עשרים ושש"),
    ("he-IL", "2026-11-09", {}, "תשעה בנובמבר אלפיים עשרים ושש"),
    ("he-IL", "01/02/2000", {"format": "dmy"}, "אחד בפברואר אלפיים"),
    ("he-IL", "02/01/2000", {"format": "mdy"}, "אחד בפברואר אלפיים"),
    ("az-AZ", "2017-09-25", {}, "iyirmi beş sentyabr iki min on yeddi"),
])
def test_a_persian_hebrew_or_azerbaijani_date_reads_the_words_of_the_grammars(tag, text, fields, spoken):
    """Persian: Mace, Persian Grammar (2003), p. 180, "We express dates with the ordinal numbers", «سی و یکم دسامبر
    سال هزار و نه صد و نود و نه»; the reading leaves out «سال», the word for year. P. 172 gives «اول» for the first.
    CLDR 47 `fa` writes the month before a year as «فوریهٔ». Hebrew: Elon.io, "Dates in the Gregorian and Hebrew
    Calendars", the day is a masculine cardinal with no article and the month takes ב: «לתשעה בינואר», and 22 באפריל
    2026 reads "esrím ushnáyim be'apríl alpáyim esrím vashésh". Azerbaijani: Yoshimura and Guliyeva, Azerbaijani
    Grammar Textbook (2022), p. 29: «iyirmi beş sentyabr iki min on yeddi»."""
    assert say(text, tag, **fields) == spoken
    assert normalize(spoken, tag) == spoken


def test_a_west_frisian_date_reads_the_day_as_an_ordinal():
    """Wurdboek fan de Fryske taal, "datum": «de 10de Desimber 1905». The caller writes the article."""
    assert say("1905-12-10", "fy-NL").startswith("tsiende Desimber ")


@pytest.mark.parametrize("text,spoken", [("1", "prvý"), ("7", "siedmy"), ("22", "dvadsiaty druhý"), ("105", "stopiaty")])
def test_a_slovak_ordinal_reads_the_words_of_the_orthography_rules(text, spoken):
    """Pravidlá slovenského pravopisu, JÚĽŠ SAV, 3rd ed. 2000, the full stop, point 5: «1. (prvý), 22. (dvadsiaty
    druhý), 105. (stopiaty)» and «7. § (siedmy paragraf)»."""
    assert normalize(text, "sk-SK", say_as=SayAs(interpret_as="ordinal")) == spoken


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="issue #1107: pl dates read through chronologia differ from the cited rows")
@pytest.mark.parametrize("text,spoken", [("2023-06-30", "trzydziesty czerwca"), ("2026-11-09", "dziewiąty listopada")])
def test_a_polish_date_reads_the_day_in_the_nominative(text, spoken):
    """Adam Wolański, Poradnia Językowa PWN, "Odczytywanie daty zapisanej cyfrowo": "– Który dziś jest? – 30.06.2023 r.
    (= trzydziesty czerwca [...])". The second row is the issue's date, in the same form."""
    assert say(text, "pl-PL").startswith(spoken + " ")


@pytest.mark.parametrize("text,spoken", [
    ("2026-03-15", "kétezerhuszonhat március tizenötödike"),
    ("1999-08-01", "ezerkilencszázkilencvenkilenc augusztus elseje")])
def test_a_hungarian_date_reads_the_day_as_the_ordinal_with_its_ending(text, spoken):
    """e-nyelv.hu, "március 15.", accepts the cardinal and the ordinal: "Akár tőszámnévként (március tizenöt), akár
    sorszámnévként (március tizenötödike) olvassuk ki". chronologia writes the ordinal. A magyar helyesírás szabályai,
    12th ed., point 298, gives the first day: "elseje, elsején, elsejéig". Point 291 a): "Kétezren felül (kivéve az évszámokat) [...] kötőjelet teszünk" and, of a year,
    "kétezertizennégy májusában"."""
    assert say(text, "hu-HU") == spoken


def test_each_cited_reading_names_the_pattern_of_its_dates_file():
    """An entry of `date_readings.json` applies only while CLDR writes the pattern that it names, so a CLDR update
    that changes the pattern shows here."""
    for locale, reading in date_readings().items():
        stored = json.loads((files("text2spoken") / "data" / "cldr" / f"{locale}.dates.json").read_text("utf-8"))
        assert reading["written"] == stored["long"], locale
        assert long_date(locale) is not None, locale


@pytest.mark.parametrize("tag", sorted(CHRONOLOGIA))
@pytest.mark.parametrize("text,fields,day,month,year", [("2026-11-09", {}, 9, 11, 2026),
                                                         ("01/02/2000", {"format": "dmy"}, 1, 2, 2000)])
def test_a_date_reads_through_chronologia(tag, text, fields, day, month, year):
    assert say(text, tag, **fields) == spoken_date(tag, day=day, month=month, year=year)


@pytest.mark.parametrize(("text", "spoken"), [
    ("01/05/2024", "u de maig del dos mil vint-i-quatre"),
    ("21/06/2024", "vint-i-u de juny del dos mil vint-i-quatre"),
    ("31/12/2024", "trenta-u de desembre del dos mil vint-i-quatre"),
    ("01/05/2001", "u de maig del dos mil u"),
    ("12/05/1931", "dotze de maig del mil nou-cents trenta-u"),
    ("11/05/2011", "onze de maig del dos mil onze"),
])
def test_a_catalan_day_and_year_take_u(text, spoken):
    """CPNL, "6. Els numerals" (https://www.cpnl.cat/gramatica/24/6-els-numerals): "Quan fem servir els cardinals per
    indicar l’ordre [...] diem u i no un", "Comencen l’u de juny". IEC, Manual d'estil, chapter XII, section 2.2.1.3: u
    "amb valor ordinal"; section 4.2.1 a): "Els dies i els anys en les datacions" are order numbers."""
    assert normalize(text, "ca-ES", say_as=SayAs(interpret_as="date", format="dmy")) == spoken


@pytest.mark.parametrize(("text", "spoken"), [
    ("De l'1 al 21 de juny.", "De l'u al vint-i-u de juny."),
    ("Els dies 1, 11 i 21 de maig.", "Els dies u, onze i vint-i-u de maig."),
    ("De l'1 fins a l'11 de juny.", "De l'u fins a l'onze de juny."),
    ("El dia 1 del mes.", "El dia u del mes."),
    ("El dia 21 (dijous).", "El dia vint-i-u (dijous)."),
    ("El dia 21 va arribar.", "El dia vint-i-u va arribar."),
    ("L'any 2001 es van fundar.", "L'any dos mil u es van fundar."),
])
def test_a_catalan_day_or_year_in_a_sentence_takes_u(text, spoken):
    """The sources of `test_a_catalan_day_and_year_take_u`."""
    assert normalize(text, "ca-ES") == spoken


@pytest.mark.parametrize(("text", "spoken"), [
    ("Cada dia 21 persones.", "Cada dia vint-i-una persones."),
    ("Tinc 21 llibres.", "Tinc vint-i-un llibres."),
    ("En té 21 de vells.", "En té vint-i-un de vells."),
    ("El dia 21 persones van venir.", "El dia vint-i-una persones van venir."),
    ("Costa 2001 euros.", "Costa dos mil un euros."),
    ("Pren al dia 1 pastilla.", "Pren al dia una pastilla."),
    ("Fuma al dia 21 cigarrets.", "Fuma al dia vint-i-un cigarrets."),
    ("El dia 21 alumnes van venir.", "El dia vint-i-un alumnes van venir."),
    ("Al maig, 2001 alumnes van aprovar.", "Al maig, dos mil un alumnes van aprovar."),
    ("El març 1001 soldats van morir.", "El març mil un soldats van morir."),
    ("L'any 2001 alumnes es van matricular.", "L'any dos mil un alumnes es van matricular."),
    ("Va acabar al desembre. 1001 cotxes.", "Va acabar al desembre. mil un cotxes."),
    ("Va arribar el dia. 21 cotxes.", "Va arribar el dia. vint-i-un cotxes."),
    ("El dia 21 mil persones van sortir.", "El dia vint-i-un mil persones van sortir."),
    ("EL DIA 21 PERSONES", "EL DIA vint-i-un PERSONES"),
    ("La COVID19 de març.", "La COVID19 de març."),
    ("El vol DC10 de juny.", "El vol DC10 de juny."),
    ("El hashtag #21 de juny.", "El hashtag #21 de juny."),
])
def test_a_catalan_quantity_is_no_day(text, spoken):
    """The same page: "un, una" for quantity, "Hi ha trenta-una persones"."""
    assert normalize(text, "ca-ES") == spoken


def test_a_dutch_date_with_no_markup_reads_as_day_month_year():
    """Onze Taal, "Datumnotatie": "In het Nederlands is de volgorde dag, maand, jaar"."""
    assert normalize("Op 09-11-2026 begint het.", "nl-NL") == "Op negen november tweeduizend zesentwintig begint het."


@pytest.mark.parametrize("tag", sorted(NO_DATE))
def test_a_language_with_no_date_reading_gives_the_plain_reading(tag):
    with pytest.warns(ParameterNotHonouredWarning, match="date"):
        assert say("2026-11-09", tag) == normalize("2026-11-09", tag)
    with pytest.raises(UnsupportedParameterError):
        say("2026-11-09", tag, NormalizationParams(strict=True))


def test_the_languages_with_no_date_reading_are_exactly_the_listed_ones():
    declining = set()
    for tag in TAGS:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            say("2026-11-09", tag)
        if any("reads no say-as" in str(w.message) for w in caught):
            declining.add(tag)
    assert declining == NO_DATE


@pytest.fixture
def readings(monkeypatch):
    """A copy of `date_readings.json` that a test may change, as a data edit would."""
    import text2spoken.core.dates as dates
    copy = json.loads(json.dumps(date_readings()))
    monkeypatch.setattr(dates, "date_readings", lambda: copy)
    long_date.cache_clear()
    yield copy
    long_date.cache_clear()


@pytest.fixture
def uk_cldr_date(monkeypatch):
    """Ukrainian dates through the CLDR pattern and the endings of `date_readings.json`, as when chronologia has no
    Ukrainian spoken date: the endings table has no other language that reaches it."""
    from text2spoken.core import language, parsers

    spoken = parsers.spoken_date

    def no_uk(tag, **fields):
        if tag.startswith("uk"):
            raise parsers.UnsupportedForm(tag, "date", "no Ukrainian spoken date")
        return spoken(tag, **fields)

    monkeypatch.setattr(parsers, "spoken_date", no_uk)
    language.core_language.cache_clear()
    yield
    language.core_language.cache_clear()


def test_an_ordinal_with_no_date_form_stays_as_written(readings, uk_cldr_date, caplog):
    """Design section 10: a reading that cannot be made declines, leaves the written form and logs one WARNING."""
    readings["uk"]["day"]["endings"] = [["ий", "е"]]
    with caplog.at_level("WARNING"):
        assert say("2026-11-03", "uk-UA") == "2026-11-03"
    assert [r.levelname for r in caplog.records if "третій" in r.getMessage()] == ["WARNING"]


def test_a_cardinal_entry_reads_the_day_as_a_cardinal(readings, uk_cldr_date):
    readings["uk"]["day"] = {"reading": "cardinal"}
    assert say("2026-11-09", "uk-UA").startswith(f"{rule_set('uk-UA', 'spellout-cardinal-neuter')(9)} листопада ")


def test_a_hungarian_number_over_2000_that_is_no_year_keeps_its_hyphen():
    """A magyar helyesírás szabályai, 12th ed., point 291 a): "Kétezren felül (kivéve az évszámokat) [...]
    kötőjelet teszünk", so the cardinal 2026 reads "kétezer-huszonhat" while the year reads "kétezerhuszonhat"."""
    assert normalize("2026", "hu-HU") == "kétezer-huszonhat"


@pytest.mark.parametrize("text,spoken", [("2150-01-01", "één januari tweeduizend honderdvijftig"),
                                         ("1998-03-12", "twaalf maart negentienhonderdachtennegentig")])
def test_a_dutch_date_reads_the_year_form_from_1100_to_2099(text, spoken):
    """docs/languages/nl.md: a year from 1100 to 2099 reads in the year form, and any other year as a cardinal."""
    assert say(text, "nl-NL") == spoken


@pytest.mark.parametrize("strict", [False, True])
@pytest.mark.parametrize("fields", [None, {}], ids=["plain", "say-as"])
def test_the_date_order_changes_nothing_in_dutch(fields, strict):
    """docs/languages/nl.md: `date_order` changes nothing, so `12-03-2024` stays 12 March."""
    params = NormalizationParams(date_order="MDY", strict=strict)
    spoken = normalize("12-03-2024", "nl-NL", params) if fields is None else say("12-03-2024", "nl-NL", params)
    assert spoken == "twaalf maart tweeduizend vierentwintig"

