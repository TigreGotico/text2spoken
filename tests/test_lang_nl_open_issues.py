"""Dutch: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. Each case guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


CASES = [
    pytest.param('Leopold II', 'nl-NL', 'Leopold de Tweede', id="141-leopold"),
    pytest.param('Het kost € 020 123 456.', 'nl-NL', 'Het kost € 020 123 456.', id="142-leading-zero-group"),
    pytest.param('Hij is dr. Hij werkt.', 'nl-NL', 'Hij is doctor. Hij werkt.', id="528-title-end"),
    pytest.param('Zij is dr. En hij is ir. Ik ga.', 'nl-NL', 'Zij is doctor. En hij is ingenieur. Ik ga.', id="528-titles-end"),
    pytest.param('Het is 3.30 procent.', 'nl-NL', 'Het is 3.30 procent.', id="879-procent"),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected
