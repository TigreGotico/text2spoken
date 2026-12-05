"""Dutch: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Leopold II', 'nl-NL', 'Leopold de Tweede', id="141-leopold",
                 marks=known("141", "a Roman numeral after a name stays as written")),
    pytest.param('Het kost € 020 123 456.', 'nl-NL', 'Het kost € 020 123 456.', id="142-leading-zero-group"),
    pytest.param('Hij is dr. Hij werkt.', 'nl-NL', 'Hij is doctor. Hij werkt.', id="528-title-end",
                 marks=known("528", "a title at the end of a sentence loses the full stop")),
    pytest.param('Zij is dr. En hij is ir. Ik ga.', 'nl-NL', 'Zij is doctor. En hij is ingenieur. Ik ga.', id="528-titles-end",
                 marks=known("528", "a title at the end of a sentence loses the full stop")),
    pytest.param('Het is 3.30 procent.', 'nl-NL', 'Het is drie komma drie nul procent.', id="879-procent",
                 marks=known("879", "a number before procent reads as a clock time")),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected
