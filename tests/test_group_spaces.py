"""A thin space or a figure space between two digits reads as a narrow no-break space reads (design.md#design-4-3)."""
import pytest

from tests.conftest import language_names
from text2spoken import normalize, unread

NARROW = "\u202f"
TEXTS = ["10@000", "10@000 euro", "10@000-20@000 euro", "1@250@000,50", "1@000,5 kg", "-1@000", "36@524/2",
         "0,264@7", "1@2@3", "2,5@3", "12@000 m"]


@pytest.mark.filterwarnings("ignore")
@pytest.mark.parametrize("space", ["\u2009", "\u2007"], ids=["thin", "figure"])
@pytest.mark.parametrize("code", language_names())
def test_reads_as_a_narrow_no_break_space(code, space):
    for text in TEXTS:
        narrow, other = text.replace("@", NARROW), text.replace("@", space)
        assert normalize(other, code) == normalize(narrow, code).replace(NARROW, space), text
        assert [run.text for run in unread(other, code)] \
            == [run.text.replace(NARROW, space) for run in unread(narrow, code)], text


@pytest.mark.parametrize("space", ["\u2009", "\u2007"], ids=["thin", "figure"])
def test_a_unit_after_the_space_keeps_its_reading(space):
    assert normalize(f"10{space}kg", "fr-FR") == f"dix{space}kg"
