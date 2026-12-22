"""A suffix glued to digits reads as one word with the number. The expected words come from Treccani: the grammar
entry "Aggettivi numerali ordinali" for `-esimo` and the Vocabolario entries "-enne", "ventenne", "trentenne" and
"diciottenne" for `-enne`. They are not read back from the code."""
import pytest

from text2spoken import normalize

CASES = [
    ("Un 25enne ha vinto la gara.", "Un venticinquenne ha vinto la gara."),
    ("una 21enne, ", "una ventunenne, "),
    ("due 18enni.", "due diciottenni."),
    ("un 28enne", "un ventottenne"),
    ("un 36enne", "un trentaseenne"),
    ("un 15enne", "un quindicenne"),
    ("la 39esima gara", "la trentanovesima gara"),
    ("il 26esimo giorno.", "il ventiseiesimo giorno."),
    ("il 23esimo, poi", "il ventitreesimo, poi"),
    ("i 21esimi", "i ventunesimi"),
    ("le 16esime.", "le sedicesime."),
    ("il 38esimo", "il trentottesimo"),
]

KEPT = ["un 23enne", "una 43enne.", "un 10enne", "un 120enne", "il 5esimo", "un 25enneX"]


@pytest.mark.parametrize("written,spoken", CASES)
def test_glued_suffix_reads_as_one_word(written, spoken):
    assert normalize(written, "it-IT") == spoken


@pytest.mark.parametrize("written", KEPT)
def test_glued_suffix_without_a_source_stays_as_written(written):
    assert normalize(written, "it-IT") == written
