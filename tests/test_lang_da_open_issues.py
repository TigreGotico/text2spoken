"""Danish: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('i 1972. men', 'da-DK', 'i nitten hundrede og tooghalvfjerds. men', id="906-year-before-full-stop"),
    pytest.param('Vi mødes den 2. april.', 'da-DK', 'Vi mødes den anden april.', id="929-date-2-april",
                 marks=known("929", "a day ordinal before a month name stays as written")),
    pytest.param('Han kom den 5. maj.', 'da-DK', 'Han kom den femte maj.', id="929-date-5-maj",
                 marks=known("929", "a day ordinal before a month name stays as written")),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected
