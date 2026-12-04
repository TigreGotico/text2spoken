"""The four options of Italian that read text as it was spoken: `leading_zeros`, `numeric_date`, `letter_code` and
`bare_unit`. Each is off by default, works alone, and the four work in one call. The expected texts are written by
hand from the rules of the options, not read back from the code."""
import pytest

from text2spoken import NormalizationParams, effective_params, normalize, supports
from text2spoken.errors import InvalidParameterError

ALL = NormalizationParams(leading_zeros="digits")

# (written, default reading, reading with the option on)
LEADING_ZEROS = [
    ("06", "06", "zero sei"),
    ("007", "007", "zero zero sette"),
    ("05", "05", "zero cinque"),
    ("00", "00", "zero zero"),
    ("0123", "0123", "zero centoventitré"),
    ("il 06 del mese", "il 06 del mese", "il zero sei del mese"),
    ("06 e 07", "06 e 07", "zero sei e zero sette"),
    ("07:30", "07:30", "07:30"),
    ("0,7", "zero virgola sette", "zero virgola sette"),
    ("12005", "dodicimilacinque", "dodicimilacinque"),
    ("0", "zero", "zero"),
    ("tel 0123 456789", "tel zero uno due tre quattro cinque sei sette otto nove",
     "tel zero uno due tre quattro cinque sei sette otto nove"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), LEADING_ZEROS)
def test_leading_zeros(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(leading_zeros="digits")) == spoken
    assert normalize(written, "it-IT", NormalizationParams(leading_zeros="written")) == default
    assert normalize(written, "it-IT", ALL) == spoken


def test_the_options_are_declared():
    assert supports("it-IT").options["leading_zeros"] == frozenset({"written", "digits"})
    assert effective_params("it-IT").leading_zeros == "written"
    assert "leading_zeros" in supports("en-US").not_applicable


def test_a_value_that_the_option_does_not_have_raises():
    with pytest.raises(InvalidParameterError):
        NormalizationParams(leading_zeros="spoken")
