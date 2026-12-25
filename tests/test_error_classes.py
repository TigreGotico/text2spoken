"""Each public error class, raised through the public API (docs/errors.md)."""
import pytest

import text2spoken
from text2spoken import (ArgumentTypeError, Features, FrozenMap, GrammaticalGender, InvalidLexiconError,
                         InvalidParameterError, NormalizationParams, TokenizerError, UnsupportedParameterError,
                         analyze, normalize, punct2words, render)
from text2spoken.errors import DeclinedReading

STRICT = NormalizationParams(strict=True)
NEUTER = NormalizationParams(default_gender=FrozenMap({"pt": GrammaticalGender.NEUTER}))
BAD_LEXICON = NormalizationParams(lexicon=FrozenMap({"en": FrozenMap({"A": "3"})}))
TWELVE_HOUR = NormalizationParams(clock="12h", strict=True)
HUGE = "Hay 1000000000000000000000000000000000000000001 granos."

CASES = {
    "ArgumentTypeError": (lambda: normalize(5, "en"), "text must be str, not int"),
    "InvalidParameterError": (lambda: NormalizationParams(date_order="mdy"),
                              "date_order must be one of ['DMY', 'MDY', 'YMD'] or None, not 'mdy'"),
    "InvalidParameterError tag": (lambda: normalize("1", "not a tag!"), "not a BCP 47 language tag: 'not a tag!'"),
    "TokenizerError": (lambda: normalize("x y", "en", tokenizer=lambda text, tag: 5),
                       "a tokenizer must return a sequence of Token values, not int"),
    "UnsupportedParameterError hint": (lambda: render(analyze("I have 3 cats.", "en", STRICT), {0: Features()}),
                                       "no span starts at offset 0"),
    "UnsupportedParameterError": (lambda: normalize("Às 14:30.", "pt-PT", TWELVE_HOUR),
                                  "'pt-PT' cannot produce clock='12h'; '24h' applies"),
    "InvalidLexiconError": (lambda: normalize("x", "en", BAD_LEXICON),
                            "the lexicon value '3' of 'A' holds '3', which the cardinal recognizer reads, "
                            "so a second pass would change it"),
    "UnsupportedParameterError gender": (lambda: normalize("Comprei 1.", "pt-PT", NEUTER),
                                         "'pt-PT' does not define 'neuter'; it defines ['feminine', 'masculine']"),
    "UnsupportedParameterError unread": (lambda: normalize("The run took 1:23:45.", "en-GB", STRICT),
                                         "unread: ['1:23:45.']"),
}


@pytest.mark.parametrize("name", CASES)
def test_the_call_raises_exactly_its_class(name):
    call, message = CASES[name]
    cls = getattr(text2spoken, name.split()[0])
    with pytest.raises(cls) as raised:
        call()
    assert type(raised.value) is cls
    assert str(raised.value) == message


def test_a_language_with_no_punctuation_table_raises_the_unsupported_parameter_error():
    with pytest.raises(UnsupportedParameterError) as raised:
        punct2words("a, b", "en")
    assert type(raised.value) is UnsupportedParameterError
    assert str(raised.value) == "'en' has no punctuation_names table"


def test_a_declined_reading_reaches_the_caller_as_the_cause_of_the_unread_error():
    with pytest.raises(UnsupportedParameterError) as raised:
        normalize(HUGE, "es-ES", STRICT)
    assert type(raised.value) is UnsupportedParameterError
    assert raised.value.unread == ("1000000000000000000000000000000000000000001",)
    assert type(raised.value.__cause__) is DeclinedReading


def test_each_public_error_class_has_a_case():
    public = {name for name in text2spoken.__all__
              if isinstance(getattr(text2spoken, name), type) and issubclass(getattr(text2spoken, name), Exception)
              and not issubclass(getattr(text2spoken, name), Warning)}
    assert public == {name.split()[0] for name in CASES} | {"Text2SpokenError"}
