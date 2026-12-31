"""German: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Am 1.,2. und 3. Mai.', 'de-DE', 'Am ersten,zweiten und dritten Mai.', id="139-ordinal-list",
                 marks=known("139", "the last ordinal of a list loses the case of the first")),
    pytest.param('Das kostet 0,0 Mio. €.', 'de-DE', 'Das kostet null Komma null Millionen Euro.', id="140-mio-euro",
                 marks=known("140", "Mio. and the euro sign stay as written")),
    pytest.param('Jetzt kostet es 1 €.', 'de-DE', 'Jetzt kostet es einen Euro.', id="530-kostet-es",
                 marks=known("530", "a subject between kostet and the price gives the nominative")),
    pytest.param('Habererweg 52 85570 Markt Schwaben', 'de-DE', 'Habererweg zweiundfünfzig fünfundachtzigtausendfünfhundertsiebzig Markt Schwaben', id="588-house-postcode",
                 marks=known("588", "a house number and a postcode stay as written")),
    pytest.param('Eisenbahnstraße 68 79098 Freiburg', 'de-AT', 'Eisenbahnstraße achtundsechzig neunundsiebzigtausendachtundneunzig Freiburg', id="588-house-postcode-at",
                 marks=known("588", "a house number and a postcode stay as written")),
    pytest.param('Das kostet 1,50 Euro.', 'de-DE', 'Das kostet einen Euro fünfzig.', id="875-euro-word",
                 marks=known("875", "a decimal before the word Euro reads digit by digit")),
    pytest.param('Er wurde 1955 geboren.', 'de-DE', 'Er wurde neunzehnhundertfünfundfünfzig geboren.', id="901-geboren",
                 marks=known("901", "a participle after the number does not make a year")),
    pytest.param('Gestorben 1832.', 'de-DE', 'Gestorben achtzehnhundertzweiunddreißig.', id="901-gestorben-capital",
                 marks=known("901", "a capital date verb at the start of a sentence does not match")),
    pytest.param('Der Kurs fiel 1500.', 'de-DE', 'Der Kurs fiel eintausendfünfhundert.', id="901-fiel-1500",
                 marks=known("901", "an amount after fiel reads as a year")),
    pytest.param('Die Temperatur fiel 1200.', 'de-DE', 'Die Temperatur fiel eintausendzweihundert.', id="901-fiel-1200",
                 marks=known("901", "an amount after fiel reads as a year")),
    pytest.param('Am 5. Mai und 6. Juni kam er.', 'de-DE', 'Am fünften Mai und sechsten Juni kam er.', id="968-month-pair",
                 marks=known("968", "the second date of a pair loses its declension after a month name")),
    pytest.param('Ich nehme 1 l.', 'de-DE', 'Ich nehme einen Liter.', id="1012-nehme-l",
                 marks=known("1012", "a unit after a verb reads in the nominative")),
    pytest.param('Gib 1 cl dazu.', 'de-DE', 'Gib einen Zentiliter dazu.', id="1012-gib-cl",
                 marks=known("1012", "a unit after a verb stays as written")),
    pytest.param('Touristeninformation: www.visitberlin.de, +49 (0) 30', 'de-DE',
                 'Touristeninformation: www.visitberlin.de, +49 (0) 30', id='587-1',
                 marks=known('587', 'a phone number with a bracketed zero reads in part')),
]

IDEMPOTENT = [
    pytest.param('53(1) 090 07 6785 5288 088am', 'de-AT', id="471-glued-run"),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected


@pytest.mark.parametrize("text, tag", IDEMPOTENT)
def test_second_pass_is_unchanged(text, tag):
    first = normalize(text, tag)
    assert normalize(first, tag) == first
