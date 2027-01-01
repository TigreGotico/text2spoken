"""The options `unit_names` and `label_numbers` of English, both off by default."""
import pytest

from text2spoken import NormalizationParams, effective_params, normalize, supports

SHORT = NormalizationParams(label_numbers="short")
EVERYDAY = NormalizationParams(unit_names="everyday")

LABELS = [
    # (tag, written, default, short). Short readings: Wikipedia, "English numerals": "One-oh-one", "One-ten" and
    # "Three-ninety-four" in American English, "One-one-oh" and "One-five-two" for a British bus.
    ("en-US", "Room 101 or 110.", "Room one hundred one or one hundred ten.", "Room one oh one or one ten."),
    ("en-US", "Flight 394.", "Flight three hundred ninety-four.", "Flight three ninety-four."),
    ("en-US", "Take Hwy 101 north.", "Take Highway one hundred one north.", "Take Highway one oh one north."),
    ("en-US", "Room 200.", "Room two hundred.", "Room two hundred."),
    ("en-GB", "Take bus 110 or 152.", "Take bus one hundred and ten or one hundred and fifty-two.",
     "Take bus one one oh or one five two."),
    ("en-GB", "Room 101.", "Room one hundred and one.", "Room one hundred and one."),
]
COUNTS = ["They are building 250 homes.", "On the flight 189 people died.", "A highway 120 miles from Denver.",
          "Flight 370 landed."]
"""A noun, a unit or a verb after the number: the number is no label."""


@pytest.mark.parametrize("tag,written,default,short", LABELS)
def test_label_numbers(tag: str, written: str, default: str, short: str) -> None:
    assert normalize(written, tag) == default
    assert normalize(written, tag, SHORT) == short


@pytest.mark.parametrize("written", COUNTS)
def test_a_number_before_a_word_in_lowercase_is_no_label(written: str) -> None:
    assert normalize(written, "en-US", SHORT) == normalize(written, "en-US")


@pytest.mark.parametrize("tag", ["en-US", "en-GB"])
def test_a_height(tag: str) -> None:
    assert normalize("He is 6'2\".", tag) == "He is six feet two inches."
    assert normalize("He is 6'2\".", tag, EVERYDAY) == "He is six foot two."


def test_the_options_are_off_by_default() -> None:
    assert supports("en-US").options["label_numbers"] == frozenset({"cardinal", "short"})
    params = effective_params("en-US")
    assert (params.label_numbers, params.unit_names) == ("cardinal", "full")
    assert "label_numbers" in supports("fr-FR").not_applicable
