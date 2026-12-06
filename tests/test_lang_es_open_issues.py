"""Spanish: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Tomo 21, pág. 3', 'es-ES', 'Tomo veintiún, página tres', id="135-tomo",
                 marks=known("135", "a word after a comma sets the gender of the number")),
    pytest.param('(2001), vol.', 'es-ES', '(dos mil uno), volumen', id="135-uno-after-comma",
                 marks=known("135", "a word after a comma shortens uno")),
    pytest.param('Compré 3 vols.', 'es-ES', 'Compré tres volúmenes.', id="136-vols",
                 marks=known("136", "the plural abbreviation vols. stays as written")),
    pytest.param('Dígame, Ud. viene', 'es-ES', 'Dígame, usted viene', id="136-ud",
                 marks=known("136", "Ud. reads with a capital in the middle of a sentence")),
    pytest.param('a las 1:30', 'es-ES', 'a la una y treinta', id="137-una",
                 marks=known("137", "the article stays plural before una")),
    pytest.param('Mide 0,00000010 m.', 'es-ES', 'Mide cero coma cero cero cero cero cero cero uno cero metros.', id="138-trailing-zeros",
                 marks=known("138", "the last two digits read as the number diez")),
    pytest.param('Llego a las 9 pm.', 'es-ES', 'Llego a las nueve de la noche.', id="399-pm",
                 marks=known("399", "pm without full stops stays as written")),
    pytest.param('Litoral 2 0 0 2 2 9 0', 'es-ES', 'Litoral dos cero cero dos dos nueve cero', id="589-single-digits",
                 marks=known("589", "a row of single digits stays as written")),
    pytest.param('Santa Cruz 2 2 0 0 8 0 6', 'es-ES', 'Santa Cruz dos dos cero cero ocho cero seis', id="589-single-digits-2",
                 marks=known("589", "a row of single digits stays as written")),
    pytest.param('los siglos XIX y XX', 'es-ES', 'los siglos diecinueve y veinte', id="976-siglos"),
    pytest.param('Reinó Felipe IV. Después llegó', 'es-ES', 'Reinó Felipe cuarto. Después llegó', id="976-sentence-end",
                 marks=known("976", "a Roman numeral at a sentence end stays as written")),
    pytest.param('entre 2,25 y 3,50 euros', 'es-ES',
                 'entre dos euros con veinticinco céntimos y tres euros con cincuenta céntimos', id='887-1',
                 marks=known('887', 'only the number next to euros reads as money')),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected
