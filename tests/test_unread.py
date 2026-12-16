"""`unread` lists the runs that `normalize` leaves as written, with their offsets in the input."""
import logging
import unicodedata

import pytest

from text2spoken import (ArgumentTypeError, FrozenMap, InvalidParameterError, NormalizationParams,
                         UnsupportedParameterError, UnreadRun, normalize, unread)

LOG_NAME = "text2spoken"

CASES = [
    ("Il codice è A4 e 5 mele.", "it-IT", [(12, 14, "A4")]),
    ("A4 e B2", "it-IT", [(0, 2, "A4"), (5, 7, "B2")]),
    ("Room B12 and 3 cats", "en-US", [(5, 8, "B12")]),
    ("ab 12 cd", "xx", [(3, 5, "12")]),
    ("你好 A4", "zh", [(3, 5, "A4")]),
    ("音声 123", "ja", []),
    ("", "en-US", []),
    ("Hello world", "en-US", []),
    ("Ho 3 mele e 2 pere.", "it-IT", []),
    ("[[A4 1]] B2", "it-IT", [(9, 11, "B2")]),
    ("😀 1️⃣ A4 x2", "it-IT", [(6, 8, "A4"), (9, 11, "x2")]),
    ("a  A4\n\nB2 `A4`", "it-IT", [(3, 5, "A4"), (7, 9, "B2"), (10, 14, "`A4`")]),
]


@pytest.mark.parametrize(("text", "lang", "expected"), CASES)
def test_the_runs_with_their_offsets(text, lang, expected):
    assert unread(text, lang) == tuple(UnreadRun(*run) for run in expected)


OFFSET_INPUTS = [
    ("A4", "it-IT"), ("  A4", "it-IT"), ("\tA4 \n B2", "it-IT"), ("è A4", "it-IT"), ("é A4", "it-IT"),
    ("è A4", "it-IT"), ("café B2", "it-IT"), ("café B2", "it-IT"), ("3 A4", "it-IT"),
    ("Il 12 marzo, A4 e 3D", "it-IT"), ("[[x]] A4", "it-IT"), ("[[x]] A4 [[y]] B2", "it-IT"),
    ("[[ A4 ]]", "it-IT"), ("[[A4", "it-IT"), ("😀😀 A4", "it-IT"), ("👨‍👩‍👧 B2", "it-IT"),
    ("1️⃣ B2", "it-IT"), ("€ 12 000 A4", "it-IT"), ("10 000 mele e B2", "it-IT"),
    ("Room B12", "en-US"), ("two B2 and 12 B3", "en-US"), (" B12 and C3", "en-US"),
    ("Room B12 [[A1]] C3", "en-US"), ("Café B12", "en-US"), ("Café B12 and 1 C4", "en-US"),
    ("Sala B12 e 3", "pt-PT"), ("Salle B12 et C3", "fr-FR"), ("Raum B12 und C3", "de-DE"),
    ("Sala B12 y C3", "es-ES"), ("ab 12 cd", "xx"), ("你好 A4 世界 B2", "zh"), ("音声 A4 と B2", "ja"),
    ("a b 12 c", "xx"), ("12\n34 A4", "it-IT"),
]


@pytest.mark.parametrize(("text", "lang"), OFFSET_INPUTS)
def test_the_offsets_cut_the_input_text(text, lang):
    runs = unread(text, lang)
    assert runs == tuple(sorted(runs, key=lambda run: run.start))
    for run in runs:
        assert 0 <= run.start < run.end <= len(text)
        assert text[run.start:run.end] == run.text
        assert not any(char.isspace() for char in run.text)


def test_the_offsets_count_the_input_not_its_normal_form():
    composed, decomposed = "café B2", "café B2"
    assert unicodedata.normalize("NFC", decomposed) == composed
    assert unread(composed, "it-IT") == (UnreadRun(5, 7, "B2"),)
    assert unread(decomposed, "it-IT") == (UnreadRun(6, 8, "B2"),)
    assert unread("3 A4", "it-IT") == (UnreadRun(2, 4, "A4"),)


def test_script_languages_move_the_offsets_to_the_input():
    params = NormalizationParams(script_languages=FrozenMap({"Hani": "zh"}))
    text = "Room B2 你好 A4 ok 12"
    runs = unread(text, "en-US", params)
    assert [(run.start, run.end, run.text) for run in runs] == [(6, 7, "2"), (11, 13, "A4")]
    assert all(text[run.start:run.end] == run.text for run in runs)


STRICT_INPUTS = [text for text, lang in OFFSET_INPUTS if lang == "it-IT" and unread(text, lang)] + [
    "Il codice è A4 e 5 mele.", "A4 e B2", "10 000 mele e B2"]


@pytest.mark.parametrize("text", STRICT_INPUTS)
def test_the_runs_are_the_ones_that_strict_mode_reports(text):
    with pytest.raises(UnsupportedParameterError) as raised:
        normalize(text, "it-IT", NormalizationParams(strict=True))
    assert tuple(run.text for run in unread(text, "it-IT")) == raised.value.unread


@pytest.mark.parametrize(("text", "lang"), [("Room B12 and 3 cats", "en-US"), ("你好 A4", "zh")])
def test_the_runs_are_the_ones_that_strict_mode_reports_in_other_languages(text, lang):
    with pytest.raises(UnsupportedParameterError) as raised:
        normalize(text, lang, NormalizationParams(strict=True))
    assert tuple(run.text for run in unread(text, lang)) == raised.value.unread


def test_strict_params_raise_no_error():
    assert unread("A4 e B2", "it-IT", NormalizationParams(strict=True)) == (UnreadRun(0, 2, "A4"), UnreadRun(5, 7, "B2"))


def test_unread_logs_no_warning(caplog):
    with caplog.at_level(logging.DEBUG, logger=LOG_NAME):
        unread("A4 e B2", "it-IT")
    assert caplog.records == []
    with caplog.at_level(logging.WARNING, logger=LOG_NAME):
        normalize("A4 e B2", "it-IT")
    assert [record.getMessage() for record in caplog.records] == [
        "unread written form 'A4' for it-IT", "unread written form 'B2' for it-IT"]


def test_nothing_unread_gives_an_empty_tuple():
    assert unread("Il treno parte alle 10:30.", "it-IT") == ()
    assert unread("", "it-IT") == ()


def test_an_option_that_reads_the_token_removes_the_run():
    params = NormalizationParams(letter_code="names")
    assert unread("Il formato A4 e 5 mele.", "it-IT") == (UnreadRun(11, 13, "A4"),)
    assert unread("Il formato A4 e 5 mele.", "it-IT", params) == ()


def test_the_arguments_are_checked_as_normalize_checks_them():
    with pytest.raises(ArgumentTypeError):
        unread(3, "it-IT")
    with pytest.raises(ArgumentTypeError):
        unread("A4", 3)
    with pytest.raises(ArgumentTypeError):
        unread("A4", "it-IT", {"strict": True})
    with pytest.raises(InvalidParameterError):
        unread("A4", "zzzz-")
