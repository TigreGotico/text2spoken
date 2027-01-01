"""A percent range and a money range take only a sign of their own: not the sign of the amount beside them, not one of two
signs, and not a part of a mixed number. The expected readings of a text that is no clear range are those of the single amounts."""
import pytest

from text2spoken import normalize

FRENCH = [
    ("5 € 10-20", "cinq euros dix à vingt"),
    ("5 $ 10-20 $", "cinq dollars dix à vingt dollars"),
    ("5 USD 10-20", "cinq dollars dix à vingt"),
    ("5 million € 10-20", "cinq millions d'euros dix à vingt"),
    ("cinq € 10-20", "cinq € 10-20"),
    ("$1-5 USD", "un dollar à cinq dollars"),
    ("$5-10 CAD", "cinq dollars à dix dollars canadiens"),
    ("CAD 5-10 $", "cinq dollars canadiens à dix dollars"),
    ("$5-10 €", "cinq dollars à dix euros"),
    ("$2-3½", "$2-3½"),
    ("10-20 %½", "10-20 %½"),
    ("10-20 % %", "10-20 % %"),
    ("10-20 € %", "10-20 € %"),
    # the sign belongs to the range
    ("USD 10-20", "dix à vingt dollars"),
    ("5 % 10-20 €", "cinq pour cent dix à vingt euros"),
    ("$10-20 €5", "dix à vingt dollars cinq euros"),
    # "mille" is a part of each number
    ("1-2 k€", "mille à deux mille euros"),
    ("$5-10k", "cinq mille à dix mille dollars"),
    ("999-1000 k€", "neuf cent quatre-vingt-dix-neuf mille à un million d'euros"),
    ("1000-2000 k€", "un million à deux millions d'euros"),
    ("1-2 Md€", "un à deux milliards d'euros"),
]
ENGLISH = [
    ("5 € 10-20", "five euros ten to twenty"),
    ("2 1/2 € 10-20", "two and a half € 10-20"),
    ("$1-5 USD", "one dollar to five dollars"),
    ("$5-10 CAD", "$5-10 CAD"),
    ("USD $5-10", "USD $5-10"),
    ("$5-10 M", "$5-10 M"),
    ("$2-3½", "$2-3½"),
    ("$2-3 1/2", "$2-3 one-half"),
    ("10-20 % %", "10-20 % %"),
    ("$10-20 T-shirts", "ten to twenty dollars T-shirts"),
    ("USD 10-20", "ten to twenty dollars"),
    ("$5-10k", "five to ten thousand dollars"),
    ("Buy 5 $10-20 shirts", "Buy five ten to twenty dollars shirts"),
]


@pytest.mark.parametrize(("tag", "text", "spoken"),
                         [("fr-FR", *case) for case in FRENCH] + [("en-US", *case) for case in ENGLISH])
def test_the_sign_belongs_to_the_range_or_to_the_amount_beside_it(tag: str, text: str, spoken: str) -> None:
    assert normalize(text, tag) == spoken
