"""Italian: 1 before a conjunction of `kept_links` agrees with the noun after the next number, and with no noun it
reads "uno", the form of the numeral with no noun after it."""
import pytest

from text2spoken import normalize

CASES = [
    ("Costa da 1 e 2 centesimi.", "Costa da uno e due centesimi."),
    ("Ne prendo 1 o 2.", "Ne prendo uno o due."),
    ("Ne prendo 1 oppure 2.", "Ne prendo uno oppure due."),
    ("Non ne voglio né 1 né 2.", "Non ne voglio né uno né due."),
    ("Ha messo in campo 1 e anche lui.", "Ha messo in campo uno e anche lui."),
    ("Ne ho visto 1, e poi basta.", "Ne ho visto uno, e poi basta."),
    ("Arrivano tra 1 e 2 ore.", "Arrivano tra una e due ore."),
    ("Ci vogliono tra 1 e 3 anni.", "Ci vogliono tra uno e tre anni."),
    ("Costa 1 euro e basta.", "Costa un euro e basta."),
    ("Ne ho una e basta.", "Ne ho una e basta."),
    ("Ha tra 1 e 2 follower.", "Ha tra 1 e due follower."),
    ("Ne ho visto 1 o 2 specie.", "Ne ho visto una o due specie."),
    ("Ho visto 1 e 2 specie di uccelli.", "Ho visto una e due specie di uccelli."),
    ("Ci vediamo alle ore 1 e 15.", "Ci vediamo alle ore 1 e quindici."),
    ("Prendi 1/2 oppure 3/4.", "Prendi 1/2 oppure tre quarti."),
    ("Scegli tra il 1 e il 2 di marzo.", "Scegli tra il 1 e il due di marzo."),
]


@pytest.mark.parametrize(("text", "expected"), CASES, ids=[c[0] for c in CASES])
def test_one_before_link(text, expected):
    assert normalize(text, "it-IT") == expected
