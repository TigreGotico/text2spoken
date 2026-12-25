"""The four options of Italian that read text as it was spoken: `leading_zeros`, `numeric_date`, `letter_code` and
`bare_unit`. Each is off by default, works alone, and the four work in one call. The expected texts are written by
hand from the rules of the options, not read back from the code."""
import pytest

from dataclasses import replace

from text2spoken import NormalizationParams, effective_params, normalize, supports
from text2spoken.core import language as loader
from text2spoken.errors import InvalidParameterError
from text2spoken.params import FrozenMap

ALL = NormalizationParams(leading_zeros="digits", numeric_date="numbers",
                          letter_code="names", decimal_fraction="number")

# (written, default reading, reading with the option on)
LEADING_ZEROS = [
    ("06", "06", "zero sei"),
    ("007", "007", "zero zero sette"),
    ("05", "05", "zero cinque"),
    ("00", "00", "zero zero"),
    ("0123", "0123", "zero centoventitré"),
    ("il 06 del mese", "il 06 del mese", "il zero sei del mese"),
    ("06 e 07", "06 e 07", "zero sei e zero sette"),
    ("07:30", "07:30", "07:30"),
    ("0,7", "zero virgola sette", "zero virgola sette"),
    ("12005", "dodicimilacinque", "dodicimilacinque"),
    ("0", "zero", "zero"),
    ("tel 0123 456789", "tel zero uno due tre quattro cinque sei sette otto nove",
     "tel zero uno due tre quattro cinque sei sette otto nove"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), LEADING_ZEROS)
def test_leading_zeros(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(leading_zeros="digits")) == spoken
    assert normalize(written, "it-IT", NormalizationParams(leading_zeros="written")) == default
    assert normalize(written, "it-IT", ALL) == spoken


# (written, default reading, reading with the option on)
NUMERIC_DATE = [
    ("08/04/2026", "otto aprile duemilaventisei", "otto zero quattro duemilaventisei"),
    ("8/4/2026", "otto aprile duemilaventisei", "otto quattro duemilaventisei"),
    ("21.04.2026", "ventuno aprile duemilaventisei", "ventuno zero quattro duemilaventisei"),
    ("21-04-2026", "ventuno aprile duemilaventisei", "ventuno zero quattro duemilaventisei"),
    ("8-4-26", "8-4-26", "otto quattro ventisei"),
    ("12/05/26", "12/05/26", "dodici zero cinque ventisei"),
    ("08/04/05", "08/04/05", "otto zero quattro zero cinque"),
    ("il 08/04/2026 alle 07:30", "il otto aprile duemilaventisei alle sette e trenta",
     "il otto zero quattro duemilaventisei alle sette e trenta"),
    ("13/05/2026 e 14/05/2026", "tredici maggio duemilaventisei e quattordici maggio duemilaventisei",
     "tredici zero cinque duemilaventisei e quattordici zero cinque duemilaventisei"),
    ("31/04/2026", "31/04/2026", "31/04/2026"),
    ("1.2.3", "1.2.3", "1.2.3"),
    ("08/04/26/5", "08/04/26/5", "08/04/26/5"),
    ("1/2", "un mezzo", "un mezzo"),
    ("08.04.2026", "otto aprile duemilaventisei", "otto zero quattro duemilaventisei"),
    ("dell'11-11-2023", "dell'undici novembre duemilaventitré", "dell'undici undici duemilaventitré"),
    ("dall'8/4/2026", "dall'otto aprile duemilaventisei", "dall'otto quattro duemilaventisei"),
    ("2026-04-08", "otto aprile duemilaventisei", "otto aprile duemilaventisei"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), NUMERIC_DATE)
def test_numeric_date(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(numeric_date="numbers")) == spoken
    assert normalize(written, "it-IT", NormalizationParams(numeric_date="date")) == default
    assert normalize(written, "it-IT", ALL) == spoken


# (written, default reading, reading with `numeric_date="numbers"`)
SPOKEN_DATE_SHAPES = [
    ("in data 09 6 2026.", "in data 09 6 2026.", "in data nove sei duemilaventisei."),
    ("del 14 07 2026, invariato", "del 14 07 2026, invariato", "del quattordici zero sette duemilaventisei, invariato"),
    ("al 12 5 2026", "al 12 5 2026", "al dodici cinque duemilaventisei"),
    ("10 20 2026", "10 20 2026", "10 20 2026"),
    ("32 01 2026", "32 01 2026", "32 01 2026"),
    ("tel 02 6 2026", "tel 02 6 2026", "tel 02 6 2026"),
    ("pagina 12 5 2026", "pagina 12 5 2026", "pagina 12 5 2026"),
    ("del 03/2026, non", "del 03/2026, non", "del zero tre duemilaventisei, non"),
    ("12/2025", "12/2025", "dodici duemilaventicinque"),
    ("03-2026", "03-2026", "zero tre duemilaventisei"),
    ("03.2026", "03.2026", "zero tre duemilaventisei"),
    ("13/2026", "13/2026", "13/2026"),
    ("1/2000", "1/2000", "1/2000"),
    ("del 20-7 scorso", "del 20-7 scorso", "del venti sette scorso"),
    ("01/06", "un sesto", "uno zero sei"),
    ("il 3/12", "il 3/12", "il tre dodici"),
    ("dall'8/4", "dall'8/4", "dall'otto quattro"),
    ("in data 20/7", "in data 20/7", "in data venti sette"),
    ("giorno 3.12", "giorno 3.12", "giorno tre dodici"),
    ("dal 20-7 al 3/8", "dal 20-7 al 3/8", "dal venti sette al tre otto"),
    ("2-3 volte", "due tre volte", "due tre volte"),
    ("del 5-6 volte", "del 5-6 volte", "del 5-6 volte"),
    ("vinto 3-1", "vinto tre uno", "vinto tre uno"),
    ("3/4 di litro", "tre quarti di litro", "tre quarti di litro"),
    ("il 3/4 di litro", "il 3/4 di litro", "il 3/4 di litro"),
    ("sono le 3/4", "sono le tre quarti", "sono le tre quarti"),
    ("1,5", "uno virgola cinque", "uno virgola cinque"),
    ("24/7", "24/7", "24/7"),
    ("il 24/7", "il 24/7", "il 24/7"),
    ("del 2-3 giugno", "del 2-3 giugno", "del 2-3 giugno"),
    ("dal 2-3 giugno al 5", "dal 2-3 giugno al cinque", "dal 2-3 giugno al cinque"),
    ("dose del 5-10 mg", "dose del cinque dieci milligrammi", "dose del cinque dieci milligrammi"),
    ("del 5-10 milligrammi", "del cinque dieci milligrammi", "del cinque dieci milligrammi"),
    ("il 10-12 per cento", "il 10-12 per cento", "il 10-12 per cento"),
    ("il 10-12%", "il 10-12%", "il 10-12%"),
    ("il 10-12 anni", "il dieci dodici anni", "il dieci dodici anni"),
    ("il 3/4 kg", "il 3/4 kg", "il 3/4 kg"),
    ("il 20-7", "il 20-7", "il 20-7"),
    ("il 3-12", "il 3-12", "il 3-12"),
    ("in data 3-12", "in data 3-12", "in data tre dodici"),
    ("il 3/4 è una frazione", "il 3/4 è una frazione", "il tre quattro è una frazione"),
    ("alle 08.04", "alle otto e quattro", "alle otto e quattro"),
    ("ore 08.04", "ore otto e quattro", "ore otto e quattro"),
    ("alle 9.03", "alle nove e tre", "alle nove e tre"),
    ("alle 01.05", "all'una e cinque", "all'una e cinque"),
    ("dalle 09.05 alle 10.30", "dalle nove e cinque alle dieci e trenta", "dalle nove e cinque alle dieci e trenta"),
    ("Chiamare il 02 6 2026 23", "Chiamare il zero due sei due zero due sei due tre", "Chiamare il zero due sei due zero due sei due tre"),
    ("IBAN 12 3 2025 0001", "IBAN 12 3 2025 0001", "IBAN 12 3 2025 0001"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), SPOKEN_DATE_SHAPES)
def test_numeric_date_shapes_of_speech(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(numeric_date="numbers")) == spoken
    assert normalize(written, "it-IT", NormalizationParams(numeric_date="date")) == default


def test_a_numeric_date_follows_the_date_order():
    """With `MDY` the first number is the month, which keeps its zero, and the second is the day, which loses it."""
    params = NormalizationParams(numeric_date="numbers", date_order="MDY")
    assert normalize("08/04/2026", "it-IT", params) == "zero otto quattro duemilaventisei"
    assert normalize("21.04.2026", "it-IT", params) == "ventuno aprile duemilaventisei"


# (written, default reading, reading with the option on)
LETTER_CODE = [
    ("L4", "L4", "elle quattro"),
    ("l4", "l4", "elle quattro"),
    ("D12", "D12", "di dodici"),
    ("C7", "C7", "ci sette"),
    ("T1", "T1", "ti uno"),
    ("S1", "S1", "esse uno"),
    ("L4-L5", "L4-L5", "elle quattro elle cinque"),
    ("l5 s1", "l5 s1", "elle cinque esse uno"),
    ("l4 l5", "l4 l5", "elle quattro elle cinque"),
    ("D1 D2 D3", "D1 D2 D3", "di uno di due di tre"),
    ("la L4 e la L5", "la L4 e la L5", "la elle quattro e la elle cinque"),
    ("L04", "L04", "elle zero quattro"),
    ("(L4)", "(L4)", "(elle quattro)"),
    ("A4", "A4", "a quattro"),
    ("L123", "L123", "elle centoventitré"),
    ("L4a", "L4a", "elle quattro a"),
    ("uno-L4", "uno-L4", "uno-elle quattro"),
    ("L4 - L5", "L4 - L5", "elle quattro elle cinque"),
    ("S8-S4", "S8-S4", "esse otto esse quattro"),
    ("C5-C6", "C5-C6", "ci cinque ci sei"),
    ("Tra L4-L5, poi C5-C6!", "Tra L4-L5, poi C5-C6!", "Tra elle quattro elle cinque, poi ci cinque ci sei!"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), LETTER_CODE)
def test_letter_code(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(letter_code="names")) == spoken
    assert normalize(written, "it-IT", NormalizationParams(letter_code="written")) == default
    assert normalize(written, "it-IT", ALL) == spoken


# (written, default reading, reading with the option on)
DECIMAL_FRACTION = [
    ("12,11", "dodici virgola uno uno", "dodici virgola undici"),
    ("370,100", "trecentosettanta virgola uno zero zero", "trecentosettanta virgola cento"),
    ("0,05", "zero virgola zero cinque", "zero virgola zero cinque"),
    ("0,007", "zero virgola zero zero sette", "zero virgola zero zero sette"),
    ("0,50", "zero virgola cinque zero", "zero virgola cinquanta"),
    ("2,5", "due virgola cinque", "due virgola cinque"),
    ("0,1234", "zero virgola uno due tre quattro", "zero virgola uno due tre quattro"),
    ("-12,11", "meno dodici virgola uno uno", "meno dodici virgola undici"),
    ("3,25%", "tre virgola due cinque per cento", "tre virgola venticinque per cento"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), DECIMAL_FRACTION)
def test_decimal_fraction(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(decimal_fraction="number")) == spoken
    assert normalize(written, "it-IT", NormalizationParams(decimal_fraction="digits")) == default
    assert normalize(written, "it-IT", ALL) == spoken


# (written, default reading, reading with `letter_code="names"`, reading with `letter_code="letters"`)
LETTER_CODE_LEVELS = [
    ("L4,5.", "L4,5.", "elle quattro cinque.", "l quattro cinque."),
    ("L4,55", "L4,55", "elle quattro cinquantacinque", "l quattro cinquantacinque"),
    ("D12,3", "D12,3", "di dodici tre", "d dodici tre"),
    ("L4,05", "L4,05", "elle quattro zero cinque", "l quattro zero cinque"),
    ("L4,5-L5", "L4,5-L5", "elle quattro cinque elle cinque", "l quattro cinque l cinque"),
    ("L4,555", "L4,555", "L4,555", "L4,555"),
    ("A4,5", "A4,5", "A4,5", "A4,5"),
    ("1,5", "uno virgola cinque", "uno virgola cinque", "uno virgola cinque"),
]


@pytest.mark.parametrize(("written", "default", "names", "letters"), LETTER_CODE_LEVELS)
def test_letter_code_with_a_comma(written, default, names, letters):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(letter_code="names")) == names
    assert normalize(written, "it-IT", NormalizationParams(letter_code="letters")) == letters
    assert normalize(written, "it-IT", ALL) == names


BARE_LETTER_CODE = [
    ("L4", "l quattro"),
    ("l4", "l quattro"),
    ("D12", "d dodici"),
    ("L4-L5", "l quattro l cinque"),
    ("S8 - S4", "s otto s quattro"),
    ("l5 s1", "l cinque s uno"),
    ("A4", "a quattro"),
]


@pytest.mark.parametrize(("written", "spoken"), BARE_LETTER_CODE)
def test_letter_code_letters(written, spoken):
    assert normalize(written, "it-IT", NormalizationParams(letter_code="letters")) == spoken
    assert normalize(written, "it-IT") == written


def test_the_options_are_declared():
    assert supports("it-IT").options["leading_zeros"] == frozenset({"written", "digits"})
    assert effective_params("it-IT").leading_zeros == "written"
    assert supports("it-IT").options["numeric_date"] == frozenset({"date", "numbers"})
    assert effective_params("it-IT").numeric_date == "date"
    assert supports("it-IT").options["letter_code"] == frozenset({"written", "names", "letters"})
    assert effective_params("it-IT").letter_code == "written"
    assert supports("it-IT").options["decimal_fraction"] == frozenset({"digits", "number"})
    assert effective_params("it-IT").decimal_fraction == "digits"
    assert "leading_zeros" in supports("en-US").not_applicable


def test_a_value_that_the_option_does_not_have_raises():
    with pytest.raises(InvalidParameterError):
        NormalizationParams(leading_zeros="spoken")


def test_a_table_entry_that_is_dropped_changes_the_reading(monkeypatch):
    """The tables of the options have no row of the gold set, because a row runs with no option."""
    spec = loader._registry()["it"]
    dropped = replace(spec, data=FrozenMap({**spec.data, "letter_code_letters": ("s", "c", "t", "d")}))
    monkeypatch.setattr(loader, "_registry", lambda: {"it": dropped})
    assert normalize("L4,5 S1,5", "it-IT", NormalizationParams(letter_code="names")) == "L4,5 esse uno cinque"


def test_the_four_options_in_one_call():
    written = "il 06 del mese, L4-L5 e l5 s1 il 08/04/2026, 12,11"
    assert normalize(written, "it-IT") == (
        "il 06 del mese, L4-L5 e l5 s1 il otto aprile duemilaventisei, dodici virgola uno uno")
    assert normalize(written, "it-IT", ALL) == (
        "il zero sei del mese, elle quattro elle cinque e elle cinque esse uno il otto zero quattro "
        "duemilaventisei, dodici virgola undici")


def test_a_unit_before_a_number_with_a_full_stop_is_the_same_reading_by_default():
    """`mm. 5` reads as `mm 5`, unless a number comes before the symbol, or no digit follows the stop."""
    assert normalize("spessore mm. 5", "it-IT") == "spessore millimetri cinque"
    assert normalize("in mm. 5 casi", "it-IT") == "in millimetri cinque casi"
    assert normalize("5 mm. 3 volte", "it-IT") == "cinque millimetri. tre volte"
    assert normalize("spessore mm.5", "it-IT") == "spessore mm.cinque"
    assert normalize("bordo in mm. Cinque", "it-IT") == "bordo in mm. Cinque"
    assert normalize("al mm. 5", "it-IT") == "al mm. cinque"
