"""Dutch readings outside the sentence rows: text with a line break or a tab, which a row of tests/data/nl.tsv
cannot hold."""
import pytest

from text2spoken import SayAs, normalize


@pytest.mark.parametrize("gap", ["\n", "\r\n", "\t"])
def test_a_line_break_or_a_tab_after_the_year_words_gives_a_count(gap):
    """A year needs one space, one no-break space or one narrow no-break space after `in het jaar`, so the number
    reads as the count of row nl-161."""
    text = f"In het jaar{gap}1450 kwamen er mensen."
    assert normalize(text, "nl-NL") == f"In het jaar{gap}duizend vierhonderdvijftig kwamen er mensen."


@pytest.mark.parametrize(("text", "expected"), [
    ("14:30", "veertien uur dertig"),
    ("14.30 uur", "veertien uur dertig"),
    ("09:00", "negen uur"),
    ("00:05", "nul uur vijf"),
])
def test_a_say_as_time_reads_the_hour_uur_and_the_minutes(text, expected):
    """Taaladvies.net, "Kloktijden": "16.50 uur als 'zestien uur vijftig'"."""
    assert normalize(text, "nl-NL", say_as=SayAs(interpret_as="time")) == expected
