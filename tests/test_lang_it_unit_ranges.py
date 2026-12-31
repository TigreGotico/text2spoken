"""Italian: a tight range before a unit, and a decimal with a point under `decimal_fraction="number"`. The expected
texts are written by hand from the rules of the readings, not read back from the code."""
import pytest

from text2spoken import NormalizationParams, normalize

NUMBER = NormalizationParams(decimal_fraction="number")
SPOKEN = NormalizationParams(punctuation="spoken")
ALL = NormalizationParams(leading_zeros="digits", numeric_date="numbers", decimal_fraction="number",
                          punctuation="spoken")

RANGES = [
    ("un tubo di 2-3 mm", "un tubo di due tre millimetri"),
    ("un tubo di 2–3 mm", "un tubo di due tre millimetri"),
    ("dose del 5-10 mg", "dose del cinque dieci milligrammi"),
    ("corri 3-4 km", "corri tre quattro chilometri"),
    ("servono 1-2 kg di farina", "servono uno due chilogrammi di farina"),
    ("un tubo di 0-1 mm", "un tubo di zero un millimetro"),
    ("un tubo di 1,5-2 mm", "un tubo di uno virgola cinque due millimetri"),
    ("un tubo di 1,5-2,5 mm", "un tubo di uno virgola cinque due virgola cinque millimetri"),
    ("la corsa dura 20-30 min", "la corsa dura venti trenta minuti"),
    ("servono 2-3 ore", "servono due tre ore"),
]

UNCHANGED_RANGES = [
    "un tubo di 2-3-4 mm",
    "il tubo 2-3mm",
    "il tubo a2-3 mm",
    "il tubo 2-3a mm",
    "del 2-3 giugno",
    "il 2-3 giugno",
    "da 5 -3 gradi",
    "un tubo di -2-3 mm",
]


BARE_RANGES = [
    ("Dal 2012-2014 visse a Roma.", "Dal duemiladodici duemilaquattordici visse a Roma."),
    ("Ne vende 400-900 al mese.", "Ne vende quattrocento novecento al mese."),
    ("Ne vuole 35-40.", "Ne vuole trentacinque quaranta."),
    ("Ne prendo 3-4, poi basta.", "Ne prendo tre quattro, poi basta."),
    ("La partita finì 5-0.", "La partita finì cinque zero."),
    ("Lo 0-0 finale.", "Lo zero zero finale."),
    ("finì 2-3", "finì due tre"),
    ("un tubo di 2–3", "un tubo di due tre"),
    ("ha comprato 2-3 mele", "ha comprato due tre mele"),
    ("Le pagine 5-10.", "Le pagine cinque dieci."),
]

KEPT_BARE = [
    ("Fa -5 gradi.", "Fa meno cinque gradi."),
    ("Chiama il 333-1234567.", "Chiama il tre tre tre uno due tre quattro cinque sei sette."),
    ("Il 12-03-2020 piove.", "Il dodici marzo duemilaventi piove."),
    ("Lo 05-10 resta.", "Lo 05-10 resta."),
    ("Il codice 12345-6 resta.", "Il codice 12345-6 resta."),
    ("del 20-7", "del 20-7"),
    ("Il 2-3 giugno piove.", "Il 2-3 giugno piove."),
    ("il 1990-91-92", "il 1990-91-92"),
    ("Telefono 1990-2000.", "Telefono 1990-2000."),
    ("il 20-7", "il 20-7"),
    ("Tel. 333-1234.", "Tel. 333-1234."),
    ("cell. 340-1234", "cell. 340-1234"),
    ("Il mio numero è 333-1234.", "Il mio numero è 333-1234."),
    ("ISBN 978-88", "ISBN 978-88"),
    ("sabato 3-4", "sabato 3-4"),
    ("Tel.: 333-1234", "Tel.: 333-1234"),
    ("(tel. 333-1234)", "(tel. 333-1234)"),
    ("Codice: 12-14", "Codice: 12-14"),
    ("numero: 5-6", "numero: 5-6"),
]


@pytest.mark.parametrize(("written", "spoken"), BARE_RANGES)
def test_bare_range_reads_the_two_numbers(written, spoken):
    assert normalize(written, "it-IT") == spoken


@pytest.mark.parametrize(("written", "spoken"), KEPT_BARE)
def test_bare_range_keeps_other_readings(written, spoken):
    assert normalize(written, "it-IT") == spoken


@pytest.mark.parametrize(("written", "spoken"), RANGES)
def test_range_before_a_unit(written, spoken):
    assert normalize(written, "it-IT") == spoken
    assert normalize(written, "it-SM") == spoken
    assert normalize(written, "it-IT", ALL) == spoken


def test_range_before_a_unit_in_swiss_italian():
    assert normalize("un tubo di 2-3 mm", "it-CH") == "un tubo di due tre millimetri"


@pytest.mark.parametrize("written", UNCHANGED_RANGES)
def test_range_that_stays_as_written(written):
    expected = "da cinque meno tre gradi" if written == "da 5 -3 gradi" else written
    assert normalize(written, "it-IT") == expected
    assert normalize(written, "it-IT", ALL) == expected


def test_range_with_spaces_reads_as_before():
    assert normalize("un tubo di 2 - 3 mm", "it-IT") == "un tubo di due - tre millimetri"
    assert normalize("un tubo di 2 - 3 mm", "it-IT", SPOKEN) == "un tubo di due trattino tre millimetri"


def test_numeric_date_option_leaves_a_range_before_a_unit_to_the_unit():
    numbers = NormalizationParams(numeric_date="numbers")
    assert normalize("dose del 5-10 mg", "it-IT", numbers) == "dose del cinque dieci milligrammi"
    assert normalize("del 20-7", "it-IT", numbers) == "del venti sette"


def test_spoken_punctuation_keeps_the_final_stop_after_a_range():
    assert normalize("Serve un tubo di 2-3 mm.", "it-IT", SPOKEN) == "Serve un tubo di due tre millimetri punto"
    assert normalize("Serve un tubo di 2-3 mm.", "it-IT") == "Serve un tubo di due tre millimetri."
    assert normalize("Serve un tubo di 2-3 mm. Poi basta.", "it-IT", SPOKEN) == \
        "Serve un tubo di due tre millimetri punto Poi basta punto"


DOTS = [
    ("il valore è 3.4", "il valore è tre virgola quattro"),
    ("il valore è 3.4.", "il valore è tre virgola quattro."),
    ("il valore è 0.05", "il valore è zero virgola zero cinque"),
    ("il valore è 12.75", "il valore è dodici virgola settantacinque"),
    ("il valore è 3.4567", "il valore è tre virgola quattro cinque sei sette"),
    ("il tubo è lungo 3.4 mm", "il tubo è lungo tre virgola quattro millimetri"),
    ("(3.4)", "(tre virgola quattro)"),
]

KEPT_DOTS = [
    "il valore è 3.4",
    "1.2.3",
    "versione 2.3.1",
    "IP 192.168.1.1",
    "il codice è 08.30",
    "il 3.4",
    "3.4 Risultati",
    "pesa 3.4%",
    "costa 3.4 €",
    "il codice a3.4",
    "il codice 3.4a",
    "il codice 3.4.",
]


@pytest.mark.parametrize(("written", "spoken"), DOTS)
def test_dot_decimal_under_the_option(written, spoken):
    assert normalize(written, "it-IT", NUMBER) == spoken
    assert normalize(written, "it-SM", NUMBER) == spoken


def test_dot_decimal_is_the_comma_decimal():
    for written in ("0.05", "3.4", "12.75", "3.4567"):
        assert normalize(f"il valore è {written}", "it-IT", NUMBER) == \
            normalize(f"il valore è {written.replace('.', ',')}", "it-IT", NUMBER)


def test_dot_decimal_stays_as_written_by_default():
    for written in ("il valore è 3.4", "il valore è 0.05", "il tubo è lungo 3.4 mm"):
        assert normalize(written, "it-IT") == written
    assert normalize("il valore è 3,4", "it-IT") == "il valore è tre virgola quattro"


@pytest.mark.parametrize("written", [w for w in KEPT_DOTS if w not in ("il valore è 3.4", "il codice 3.4.")])
def test_dot_that_stays_as_written_under_the_option(written):
    assert normalize(written, "it-IT", NUMBER) == written


def test_three_digits_after_the_point_read_as_a_thousands_group():
    assert normalize("1.500 euro", "it-IT", NUMBER) == "millecinquecento euro"
    assert normalize("1.500 euro", "it-IT") == "millecinquecento euro"


def test_alle_clock_time_reads_as_a_time():
    assert normalize("alle 8.30", "it-IT", NUMBER) == "alle otto e trenta"


def test_swiss_decimal_point_reads_as_before():
    assert normalize("il valore è 3.4", "it-CH") == "il valore è tre virgola quattro"
    assert normalize("il valore è 3.4", "it-CH", NUMBER) == "il valore è tre virgola quattro"


@pytest.mark.parametrize("text, spoken", [
    ("il valore è 8.30", "il valore è otto virgola trenta"),
    ("pesa 3.45 kg", "pesa tre virgola quarantacinque chilogrammi"),
    ("lungo 12.25 metri", "lungo dodici virgola venticinque metri"),
    ("sono le 8.30", "sono le otto e trenta"),
    ("dalle 8.30 alle 12.25", "dalle otto e trenta alle dodici e venticinque"),
])
def test_a_pair_like_a_clock_time_is_a_time_only_after_a_time_word(text, spoken):
    assert normalize(text, "it-IT", NUMBER) == spoken


def test_a_group_before_a_space_and_a_digit_is_no_decimal():
    assert normalize("chiama lo 06.45 12 34", "it-IT", NUMBER) == "chiama lo 06.45 dodici trentaquattro"
