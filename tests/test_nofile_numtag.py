"""A language with no file reads cardinals through numtag where `numtag.writer_languages()` lists it."""
import importlib.metadata

import numtag
import pytest

from text2spoken import SayAs, distributions, normalize, revision
from text2spoken.core.language import language_file

CORE = ("text2spoken", "linguatag", "quebra-frases", "unicode-rbnf")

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
]


@pytest.mark.parametrize(("lang", "text", "spoken"), READINGS)
def test_a_language_with_no_file_reads_cardinals_through_numtag(lang, text, spoken):
    assert language_file(lang) is None
    assert normalize(text, lang) == spoken


def test_every_language_that_numtag_writes_and_has_no_file_names_numtag():
    codes = sorted({code.split("-")[0] for code in numtag.writer_languages()
                    if language_file(code.split("-")[0]) is None})
    assert {"cs", "ms", "mwr", "ne", "pl", "sv"} <= set(codes)
    for code in codes:
        assert "numtag" in distributions(code)
    assert revision("ms") == "t2s2:" + ";".join(
        f"{name}=={importlib.metadata.version(name)}" for name in (*CORE, "numtag"))


def test_a_language_that_numtag_does_not_write_keeps_the_parser():
    assert "hu" not in numtag.writer_languages()
    assert language_file("hu") is None
    assert distributions("hu") == (*CORE, "ovos-number-parser")
    assert normalize("1999", "hu") == "ezerkilencszázkilencvenkilenc"


def test_a_number_above_the_maximum_of_numtag_reads_through_the_parser():
    above = "12345678901234567890"
    assert int(above) > int(numtag.capabilities("cs")["forms"]["cardinal"]["maximum"])
    assert normalize(above, "cs").startswith("dvanáct trilionů tři sta čtyřicet pět")
    assert "ovos-number-parser" in distributions("cs")


def test_a_number_above_the_maximum_without_a_parser_stays_as_written():
    maximum = numtag.capabilities("mwr")["forms"]["cardinal"]["maximum"]
    assert normalize(maximum + "0", "mwr") == maximum + "0"


def test_a_say_as_ordinal_reads_through_numtag():
    """The ordinal of numtag, where the parser reads 101 as "al sutălea primul"."""
    assert normalize("101", "ro", say_as=SayAs(interpret_as="ordinal")) == "al o sută unulea"
