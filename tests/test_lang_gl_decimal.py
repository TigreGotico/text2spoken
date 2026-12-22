"""Galician: a decimal with a word on either side reads "coma"; a bare one of two or more digits reads the Xunta way."""
import pytest

from text2spoken import normalize

CASES = [
    ("de 1,25 a 3,50", "de un coma vinte e cinco a tres coma cincuenta"),
    ("3,50 e 1,25", "tres coma cincuenta e un coma vinte e cinco"),
    ("O valor é 3,50", "O valor é tres coma cincuenta"),
    ("3,50", "tres unidades e cincuenta centésimas"),
]


@pytest.mark.parametrize("text, expected", CASES)
def test_decimal_with_a_word_around(text, expected):
    assert normalize(text, "gl-ES") == expected
