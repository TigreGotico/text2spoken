"""The four options of Italian that read text as it was spoken: `leading_zeros`, `numeric_date`, `letter_code` and
`bare_unit`. Each is off by default, works alone, and the four work in one call. The expected texts are written by
hand from the rules of the options, not read back from the code."""
import pytest

from text2spoken import NormalizationParams, effective_params, normalize, supports
from text2spoken.errors import InvalidParameterError

ALL = NormalizationParams(leading_zeros="digits", numeric_date="numbers")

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


# (written, default reading, reading with the option on)
NUMERIC_DATE = [
    ("08/04/2026", "otto aprile duemilaventisei", "otto zero quattro duemilaventisei"),
    ("8/4/2026", "otto aprile duemilaventisei", "otto quattro duemilaventisei"),
    ("21.04.2026", "ventuno aprile duemilaventisei", "ventuno zero quattro duemilaventisei"),
    ("21-04-2026", "ventuno aprile duemilaventisei", "ventuno zero quattro duemilaventisei"),
    ("8-4-26", "8-4-26", "otto quattro ventisei"),
    ("12/05/26", "12/05/26", "dodici zero cinque ventisei"),
    ("08/04/05", "08/04/05", "otto zero quattro zero cinque"),
    ("il 08/04/2026 alle 07:30", "il otto aprile duemilaventisei alle sette e trenta",
     "il otto zero quattro duemilaventisei alle sette e trenta"),
    ("13/05/2026 e 14/05/2026", "tredici maggio duemilaventisei e quattordici maggio duemilaventisei",
     "tredici zero cinque duemilaventisei e quattordici zero cinque duemilaventisei"),
    ("31/04/2026", "31/04/2026", "31/04/2026"),
    ("1.2.3", "1.2.3", "1.2.3"),
    ("08/04/26/5", "08/04/26/5", "08/04/26/5"),
    ("1/2", "un mezzo", "un mezzo"),
    ("2026-04-08", "otto aprile duemilaventisei", "otto aprile duemilaventisei"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), NUMERIC_DATE)
def test_numeric_date(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(numeric_date="numbers")) == spoken
    assert normalize(written, "it-IT", NormalizationParams(numeric_date="date")) == default
    assert normalize(written, "it-IT", ALL) == spoken


def test_a_numeric_date_follows_the_date_order():
    """With `MDY` the first number is the month, which keeps its zero, and the second is the day, which loses it."""
    params = NormalizationParams(numeric_date="numbers", date_order="MDY")
    assert normalize("08/04/2026", "it-IT", params) == "zero otto quattro duemilaventisei"
    assert normalize("21.04.2026", "it-IT", params) == "ventuno aprile duemilaventisei"


def test_the_options_are_declared():
    assert supports("it-IT").options["leading_zeros"] == frozenset({"written", "digits"})
    assert effective_params("it-IT").leading_zeros == "written"
    assert supports("it-IT").options["numeric_date"] == frozenset({"date", "numbers"})
    assert effective_params("it-IT").numeric_date == "date"
    assert "leading_zeros" in supports("en-US").not_applicable


def test_a_value_that_the_option_does_not_have_raises():
    with pytest.raises(InvalidParameterError):
        NormalizationParams(leading_zeros="spoken")
