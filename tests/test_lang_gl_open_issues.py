"""Galician: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Dr. Hoxe fai.', 'gl-ES', 'Doutor Hoxe fai.', id="173-dr",
                 marks=known("173", "the title at the start of a sentence reads in lower case")),
    pytest.param('hoxe 12/03/2024 fai', 'gl-ES', 'hoxe 12 de marzo de 2024 fai', id="211-numeric-date",
                 marks=known("211", "a numeric date stays as written")),
    pytest.param('o 1º de maio', 'gl-ES', 'o primeiro de maio', id="211-ordinal-glued",
                 marks=known("211", "the ordinal mark º stays as written")),
    pytest.param('o 1.º de maio', 'gl-ES', 'o primeiro de maio', id="211-ordinal-dotted"),
    pytest.param('H1.º', 'gl-ES', 'H1.º', id="1096-letter-before"),
    pytest.param('Sala B2ª planta', 'gl-ES', 'Sala B2ª planta', id="1096-letter-before-in-sentence"),
    pytest.param('7/345 dos socios', 'gl-ES', 'sete trescentos corenta e cincoavos dos socios', id='824-1',
                 marks=known('824', 'a fraction with a denominator above 100 stays as written')),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected
