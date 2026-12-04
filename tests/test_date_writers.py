"""The date and time writers that each tag reads through (`text2spoken.core.parsers`)."""
import sys

import pytest

from text2spoken import normalize
from text2spoken.core import parsers


@pytest.mark.parametrize("text, expected", [
    ("Nasceu a 1/3/2026.", "Nasceu a primeiro de março de dois mil e vinte e seis."),
    ("A reunião é às 13:30.", "A reunião é às treze e trinta."),
])
def test_a_pt_pt_date_and_time_read_through_chronologia(text, expected):
    """Cunha & Cintra p. 374 and AO1990 Base XIX, the sources of `locale/pt/spoken.json` of chronologia."""
    assert normalize(text, "pt-PT") == expected
    assert "chronologia.spoken" in sys.modules


def test_a_pt_br_date_reads_through_chronologia():
    """chronologia#1516: the pt-BR writers of `locale/pt/spoken.json`."""
    assert normalize("Nasceu em 1/3/2026.", "pt-BR") == "Nasceu em primeiro de março de dois mil e vinte e seis."
    assert "chronologia.spoken" in sys.modules


@pytest.mark.parametrize("tag", ["it-IT", "it-CH"])
def test_an_italian_date_and_time_read_through_chronologia(tag):
    assert tag in parsers.CHRONOLOGIA_TAGS
    assert parsers.date_distribution(tag) == "chronologia"
    assert normalize("È nato il 1/5/2024.", tag) == "È nato il primo maggio duemilaventiquattro."
    assert normalize("Alle 13:45 parte.", tag) == "Alle tredici e quarantacinque parte."
    assert "chronologia.spoken" in sys.modules


def test_an_italian_san_marino_date_reads_through_ovos_date_parser():
    assert parsers.date_distribution("it-SM") == "ovos-date-parser"
