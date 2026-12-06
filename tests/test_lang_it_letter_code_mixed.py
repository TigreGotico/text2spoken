"""`letter_code` for Italian: a token of single letters and digit runs reads as letter names and numbers."""
import pytest

from text2spoken import NormalizationParams, normalize

NAMES = NormalizationParams(letter_code="names")
LETTERS = NormalizationParams(letter_code="letters")

# (written, reading with "names", reading with "letters")
SHAPES = [
    ("a9", "a nove", "a nove"),
    ("9a", "nove a", "nove a"),
    ("a9a", "a nove a", "a nove a"),
    ("a9a9", "a nove a nove", "a nove a nove"),
    ("9a9", "nove a nove", "nove a nove"),
    ("B2B", "bi due bi", "b due b"),
    ("3D", "tre di", "tre d"),
    ("H1N1", "acca uno enne uno", "h uno n uno"),
    ("4K", "quattro cappa", "quattro k"),
    ("A4", "a quattro", "a quattro"),
    ("b800", "bi ottocento", "b ottocento"),
    ("T12", "ti dodici", "t dodici"),
    ("T02", "ti zero due", "t zero due"),
    ("t2", "ti due", "t due"),
    ("1a", "uno a", "uno a"),
    ("2a", "due a", "due a"),
    ("D3", "di tre", "d tre"),
    ("L123", "elle centoventitré", "l centoventitré"),
    ("B2B3", "bi due bi tre", "b due b tre"),
    ("3D4", "tre di quattro", "tre d quattro"),
]


@pytest.mark.parametrize(("written", "names", "letters"), SHAPES)
def test_a_token_reads_as_names_and_numbers(written, names, letters):
    assert normalize(written, "it-IT", NAMES) == names
    assert normalize(written, "it-IT", LETTERS) == letters


@pytest.mark.parametrize(("written", "names"), [(w, n) for w, n, _ in SHAPES])
def test_the_default_leaves_the_token_as_written(written, names):
    assert normalize(written, "it-IT") == written
    assert normalize(written, "it-IT", NormalizationParams(letter_code="written")) == written


@pytest.mark.parametrize(("lower", "upper"), [("t2", "T2"), ("3d", "3D"), ("b800", "B800"), ("h1n1", "H1N1"),
                                              ("4k", "4K"), ("a4", "A4")])
def test_both_cases_read_the_same(lower, upper):
    for params in (NAMES, LETTERS):
        assert normalize(lower, "it-IT", params) == normalize(upper, "it-IT", params)


@pytest.mark.parametrize(("written", "spoken"), [
    ("formato A4 e schermo 4K", "formato a quattro e schermo quattro cappa"),
    ("stampa 3D del modello B2B", "stampa tre di del modello bi due bi"),
    ("la stanza B12 al piano 3", "la stanza bi dodici al piano tre"),
    ("Aula T2, ore 9.", "Aula ti due, ore nove."),
    ("(B2)", "(bi due)"),
    ("B2.", "bi due."),
    ("A4 B2", "a quattro bi due"),
    ("L4-L5", "elle quattro elle cinque"),
    ("l5 s1", "elle cinque esse uno"),
    ("L4,5", "elle quattro cinque"),
])
def test_a_token_inside_a_sentence(written, spoken):
    assert normalize(written, "it-IT", NAMES) == spoken


STAYS = [
    "USB3x", "CO2", "km2", "mp3", "2nd", "10am", "VI3", "XIV",
    "5m", "3g", "2l", "10h", "5 m", "1,5 m", "1º", "2ª", "15h30", "3x2", "3×2", "3x2 mm", "3 x 2",
    "10:30", "le 15.30", "12/05/2026", "€5", "50%", "tel. 02 1234 5678", "Versione 2.3.1 pronta.",
    "Chiama il 112 subito.", "Il pacco pesa 2,5 kg e costa 12 euro.", "Il 25/12/2026 è Natale.",
    "mail a.b2@example.it", "scrivi a b2@example.it", "https://example.it/b2", "www.b2.it", "colore #A4C3F0",
    "#B2", "foo_b2", "b2_foo", "A4,5", "L4,555", "B2.5", "T12:30", "Mancano 5 km all'arrivo.",
    "Ho comprato 3 mele e 2 pere.", "Il treno parte alle 10:30 dal binario 5.",
]


@pytest.mark.parametrize("written", STAYS)
def test_a_token_that_another_reading_owns_reads_as_by_default(written):
    default = normalize(written, "it-IT")
    assert normalize(written, "it-IT", NAMES) == default
    assert normalize(written, "it-IT", LETTERS) == default


def test_a_token_with_two_letters_in_a_row_stays_as_written():
    for written in ("USB3x", "CO2", "km2", "mp3", "2nd", "10am"):
        assert normalize(written, "it-IT", NAMES) == written
        assert normalize(written, "it-IT", LETTERS) == written
