"""Basque: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('XIX. m.', 'eu-ES', {}, 'hemeretzigarren mendea', id='147-roman-century',
                 marks=known('147', 'a Roman numeral with a full stop before m. stays as written')),
    pytest.param('II. mundu gerran', 'eu-ES', {}, 'bigarren mundu gerran', id='147-roman-war',
                 marks=known('147', 'a Roman numeral with a full stop before mundu gerra stays as written')),
    pytest.param('15 lagun', 'eu-x-lapurdi', {}, 'hamabortz lagun', id='262-lapurdi-1',
                 marks=known('262', 'no lect reads the Lapurdian number 5 as bortz')),
    pytest.param('5', 'eu-x-lapurdi', {}, 'bortz', id='262-lapurdi-2',
                 marks=known('262', 'no lect reads the Lapurdian number 5 as bortz')),
    pytest.param('500', 'eu-x-lapurdi', {}, 'bortzehun', id='262-lapurdi-3',
                 marks=known('262', 'no lect reads the Lapurdian number 5 as bortz')),
    pytest.param('16garren postua', 'eu', {}, 'hamaseigarren postua', id='263-garren-16',
                 marks=known('263', 'a digit with the -garren suffix stays as written')),
    pytest.param('1garren', 'eu', {}, 'lehenengo', id='263-garren-1',
                 marks=known('263', 'a digit with the -garren suffix stays as written')),
    pytest.param('2.5 kilo', 'eu', {}, 'bi koma bost kilo', id='264-point-decimal',
                 marks=known('264', 'a decimal written with a point stays as written')),
    pytest.param('h.d. hori', 'eu', {}, 'hau da hori', id='265-abbr-1',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('kap. 3', 'eu', {}, 'kapitulua hiru', id='265-abbr-2',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('lib. 2', 'eu', {}, 'liburua bi', id='265-abbr-3',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('orr. 5', 'eu', {}, 'orrialdeak bost', id='265-abbr-4',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('ETAB.', 'eu', {}, 'eta abar.', id='265-abbr-5',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('Jn. Agirre etorri da.', 'eu', {}, 'Jauna Agirre etorri da.', id='265-abbr-6',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('Adib. etxea handia da.', 'eu', {}, 'Adibidez etxea handia da.', id='265-abbr-7',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('Zk. 5', 'eu', {}, 'Zenbakia bost', id='265-abbr-8',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('Hurr. orrialdean', 'eu', {}, 'Hurrengoak orrialdean', id='265-abbr-9',
                 marks=known('265', 'a listed abbreviation stays as written')),
    pytest.param('Karlos V erregea', 'eu', {}, 'Karlos bosgarrena erregea', id='266-roman-name',
                 marks=known('266', 'a bare Roman numeral after a name stays as written')),
    pytest.param('Olaizola II', 'eu', {}, 'Olaizola bigarrena', id='266-roman-name-2',
                 marks=known('266', 'a bare Roman numeral after a name stays as written')),
    pytest.param('€5eko ogia', 'eu', {}, 'bost euroko ogia', id='268-currency-before',
                 marks=known('268', 'a currency symbol before a number with a case ending stays as written')),
    pytest.param('5 g', 'eu', {}, 'bost gramo', id='269-unit-1',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('2 mg', 'eu', {}, 'bi miligramo', id='269-unit-2',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('5 ml', 'eu', {}, 'bost mililitro', id='269-unit-3',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('2 cl', 'eu', {}, 'bi zentilitro', id='269-unit-4',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('3 dm', 'eu', {}, 'hiru dezimetro', id='269-unit-5',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('3 t', 'eu', {}, 'hiru tona', id='269-unit-6',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('3 h', 'eu', {}, 'hiru ordu', id='269-unit-7',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('1 g-ko', 'eu', {}, 'gramo bateko', id='269-unit-8',
                 marks=known('269', 'a unit symbol stays as written after a number')),
    pytest.param('100dik gora', 'eu', {}, 'ehundik gora', id='273-glued-case',
                 marks=known('273', 'a case ending glued to digits stays as written')),
    pytest.param('1,000,000', 'eu', {}, 'milioi bat', id='338-commas',
                 marks=known('338', 'a number grouped by commas stays as written')),
    pytest.param('15-I-2024', 'eu', {}, 'bi mila eta hogeita lauko urtarrilaren hamabosta', id='340-roman-month-dash',
                 marks=known('340', 'a day-first date with a Roman month reads the day and keeps the month')),
    pytest.param('7/III/1995', 'eu', {}, 'mila bederatziehun eta laurogeita hamabosteko martxoaren zazpia', id='340-roman-month-slash',
                 marks=known('340', 'a day-first date with a Roman month reads the day and keeps the month')),
    pytest.param('12:15 dira', 'eu-ES', {}, 'hamabiak eta hamabost dira', id='267-1',
                 marks=known('267', 'a clock time before dira reads laurden for the quarter')),
]

@pytest.mark.parametrize("text, tag, kw, expected", CASES)
def test_open_issue(text, tag, kw, expected):
    assert normalize(text, tag, **kw) == expected
