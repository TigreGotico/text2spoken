"""Italian: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import NormalizationParams, normalize

SPOKEN = NormalizationParams(punctuation="spoken")
NUMBER = NormalizationParams(decimal_fraction="number")


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param("Il 3°piano.", None, "Il terzo piano.", id="1060-glued-mark",
                 marks=known("1060", "an ordinal mark glued to the next word stays as written")),
    pytest.param("Il 3°.", None, "Il terzo.", id="1060-sentence-end",
                 marks=known("1060", "an ordinal at the end of a sentence stays as written")),
    pytest.param("Il documento è S.d.", None, "Il documento è senza data.", id="1053-final-sd",
                 marks=known("1053", "the full stop after a sentence-final S.d. is lost")),
    pytest.param("(es. le mele)", None, "(esempio le mele)", id="1053-bracket",
                 marks=known("1053", "the word after a bracket gets a capital")),
    pytest.param("Es. le mele", None, "Esempio le mele", id="1053-capital-es",
                 marks=known("1053", "a capital Es. at the start of a text is not read")),
    pytest.param("cap. DI", None, "cap. DI", id="1053-cap-di",
                 marks=known("1053", "the roman guard accepts DI")),
    pytest.param("ad es. le mele", SPOKEN, "ad esempio le mele", id="1038-ad-es"),
    pytest.param("vedi fig. 3", SPOKEN, "vedi figura tre", id="1038-fig"),
    pytest.param("il vol. 2", SPOKEN, "il volume due", id="1038-vol"),
    pytest.param("vedi cap. 4 e par. 2", SPOKEN, "vedi capitolo quattro e paragrafo due", id="1038-cap-par"),
    pytest.param("Frutta, p.es. mele.", SPOKEN, "Frutta virgola per esempio mele punto", id="1038-pes"),
    pytest.param("Il contratto vale fino a 12/2026.", None, "Il contratto vale fino a dicembre duemilaventisei.",
                 id="1034-month-year",
                 marks=known("1034", "a month and year date stays as written")),
    pytest.param("Il 3/12/26 sono libero.", None, "Il tre dicembre duemilaventisei sono libero.",
                 id="1034-two-digit-year",
                 marks=known("1034", "a date with a two-digit year stays as written")),
    pytest.param("3/12/2026 è la data della riunione.", None,
                 "Tre dicembre duemilaventisei è la data della riunione.", id="1034-initial-capital",
                 marks=known("1034", "a date at the start of a sentence loses its capital")),
    pytest.param("Cinque mm di pioggia.", None, "Cinque millimetri di pioggia.", id="1031-capital",
                 marks=known("1031", "a unit after a number word at the start of a sentence loses the capital")),
    pytest.param("5 mL", None, "cinque millilitri", id="1014-capital-l"),
    pytest.param("60 ml/h", None, "sessanta millilitri all'ora", id="1014-per-hour"),
    pytest.param("10 ml/min", None, "dieci millilitri al minuto", id="1014-per-minute"),
    pytest.param("Capitolo IV", None, "Capitolo quarto", id="1004-capitolo"),
    pytest.param("Segmento VI e VIII", None, "Segmento sesto e ottavo", id="1004-segmento-pair",
                 marks=known("1004", "a roman numeral after segmento stays as written; the pair rule is #976")),
    pytest.param("l'1.45 metri", None, "l'1.45 metri", id="903-meters",
                 marks=known("903", "a dotted number with a unit after an elided article reads as a clock time")),
    pytest.param("dell'1.10 €", None, "dell'1.10 €", id="903-euro-sign",
                 marks=known("903", "a dotted number with a currency sign reads as a clock time")),
    pytest.param("l'1.59%", None, "l'1.59%", id="903-percent",
                 marks=known("903", "a dotted number with a percent sign reads as a clock time")),
    pytest.param("dell'1.00 euro", None, "dell'1.00 euro", id="903-euro-word",
                 marks=known("903", "a dotted number with a currency word reads as a clock time")),
    pytest.param("Versione 2.3 pronta", NUMBER, "Versione 2.3 pronta", id="1043-versione"),
    pytest.param("La versione 3.12 è pronta.", NUMBER, "La versione 3.12 è pronta.", id="1043-versione-lower"),
    pytest.param("Esce la release 4.5 domani.", NUMBER, "Esce la release 4.5 domani.", id="1043-release"),
    pytest.param("Costa € 3.50", NUMBER, "Costa tre euro e cinquanta centesimi", id="1043-sign-before",
                 marks=known("1043", "a point amount after a currency sign stays as written")),
    pytest.param("Costa 3.50 €", NUMBER, "Costa tre euro e cinquanta centesimi", id="1043-sign-after",
                 marks=known("1043", "a point amount before a currency sign stays as written")),
    pytest.param("Costa € 3,50", NUMBER, "Costa tre euro e cinquanta centesimi", id="1043-comma-money"),
    pytest.param("Il valore è 3.4", NUMBER, "Il valore è tre virgola quattro", id="1043-plain-decimal"),
    pytest.param("Una versione di prova pesa 2.5 kg", NUMBER, "Una versione di prova pesa due virgola cinque chilogrammi",
                 id="1043-versione-not-adjacent"),
    pytest.param("Versione 2,3 pronta", NUMBER, "Versione due virgola tre pronta", id="1043-versione-comma"),
    pytest.param("Usa Python 3.12", NUMBER, "Usa Python 3.12", id="1043-python",
                 marks=known("1043", "a version number after a product name reads as a decimal")),
    pytest.param("Arrivo 21.04.", NUMBER, "Arrivo ventuno zero quattro.", id="1043-day-month",
                 marks=known("1043", "a day and a month with a full stop and no cue word read as a decimal")),
    pytest.param("Vedi la 3.4 Titolo", NUMBER, "Vedi la 3.4 Titolo", id="1043-section-mid-line",
                 marks=known("1043", "a section number inside a line reads as a decimal")),
]


@pytest.mark.parametrize("text, params, expected", CASES)
def test_open_issue(text, params, expected):
    assert normalize(text, "it-IT", params) == expected


@pytest.mark.parametrize("text", ["Costa € 3.50", "Costa 3.50 €", "Costa €3.50"])
def test_a_point_amount_with_a_currency_sign_is_no_decimal(text):
    assert normalize(text, "it-IT", NUMBER) == text
