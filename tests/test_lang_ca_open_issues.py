"""Catalan: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Dr. Avui fa.', 'ca-ES', 'Doctor Avui fa.', id="173-dr",
                 marks=known("173", "the title at the start of a sentence reads in lower case")),
    pytest.param('Aprox. 3 km', 'ca-ES', 'Aproximadament tres quilòmetres', id="427-aprox",
                 marks=known("427", "a capital Aprox. stays as written")),
    pytest.param('5 -3.5', 'ca-ES', '5 -3.5', id="428-range",
                 marks=known("428", "a number before a minus number reads and the minus number stays")),
    pytest.param('Vam veure 2 pel·lícules.', 'ca-ES', 'Vam veure dues pel·lícules.', id="892-punt-volat",
                 marks=known("892", "the punt volat stops the gender lookup")),
    pytest.param('1 mi/h', 'ca-ES', 'una milla per hora', id="1013-mi-h",
                 marks=known("1013", "the unit has no gender in the CLDR data")),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected
