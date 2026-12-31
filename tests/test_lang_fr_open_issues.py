"""French: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param("Il mesure 1,6 km.", "fr-CA", "Il mesure un kilomètre six.", id="973-km-between-parts",
                 marks=known("973", "a decimal before a unit keeps virgule and a singular unit")),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected
