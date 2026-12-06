"""The shared `OrdinalMark` recognizer: a whole number that an ordinal mark follows."""
import ast
from importlib.resources import files

import pytest

from text2spoken import normalize
from text2spoken.core.recognizers import _longest_first
from text2spoken.core.spans import Span
from text2spoken.params import Form, FrozenMap

PAIRS = [
    ("ca-ES", "1r", "primer"), ("ca-ES", "2a", "segona"), ("ca-ES", "5è", "cinquè"),
    ("en-US", "1st", "first"), ("en-US", "22nd", "twenty-second"), ("en-US", "2rd", "2rd"),
    ("es-ES", "1.º", "primero"), ("es-ES", "2.ª", "segunda"), ("es-ES", "1º", "1º"),
    ("gl-ES", "1.º", "primeiro"), ("gl-ES", "2ª", "segunda"),
    ("it-IT", "1º", "primo"), ("it-IT", "2ª", "seconda"), ("it-IT", "3°", "3°"),
    ("fr-FR", "1er", "premier"), ("fr-FR", "2nd", "second"), ("fr-FR", "3ème", "troisième"),
    ("nl-NL", "1e", "eerste"), ("nl-NL", "3de", "derde"), ("nl-NL", "21ste", "eenentwintigste"),
]


@pytest.mark.parametrize(("tag", "written", "spoken"), PAIRS)
def test_core_recognizer_reads_the_mark(tag, written, spoken):
    assert normalize(written, tag) == spoken


@pytest.mark.parametrize(("tag", "text"), [
    ("es-ES", "1.º5"), ("es-ES", "0.º7"), ("gl-ES", "1.º5"), ("gl-ES", "0.º7"), ("en-US", "1st5"),
])
def test_a_mark_with_a_word_character_after_it_stays_as_written(tag, text):
    assert normalize(text, tag) == text


OWN_CLASS = {
    "da": ("Ordinal", "a full stop and a lowercase word that is no month name, with no mark"),
    "de": ("Ordinal", "a full stop after a determiner, with no mark"),
    "eu": ("BasqueOrdinal", "a full stop and a follower word or case ending, with no mark table"),
    "pt": ("Ordinal", "a digit run in any digit script, with an optional full stop before the mark"),
    "ru": ("HyphenOrdinal", "digits in groups, a hyphen and a case ending, with no mark table"),
}
"""The language files that keep a recognizer class of the ordinal form, with the reason."""


def own_ordinal_classes():
    found = {}
    for entry in files("text2spoken.lang").iterdir():
        if not entry.name.endswith(".py") or entry.name.startswith("_"):
            continue
        for node in ast.parse(entry.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if (isinstance(item, ast.AnnAssign) and getattr(item.target, "id", "") == "form"
                            and item.value is not None and ast.unparse(item.value) == "Form.ORDINAL"):
                        found[entry.name[:-3]] = node.name
    return found


def test_language_files_hold_no_other_ordinal_recognizer_class():
    assert own_ordinal_classes() == {code: name for code, (name, _) in OWN_CLASS.items()}


def test_a_span_takes_the_fields_that_its_recognizer_left_out():
    cardinal = Span(0, 1, Form.CARDINAL, FrozenMap({"digits": "1", "sign": "", "lead": "", "script": "Latn"}))
    assert (cardinal.fields["prefix"], cardinal.fields["suffix"]) == ("", "")
    date = Span(0, 3, Form.DATE, FrozenMap({"day": "1", "month": "2"}))
    assert date.fields["written_order"] == "DMY"


def test_a_span_keeps_the_fields_that_its_recognizer_gave():
    cardinal = Span(0, 2, Form.CARDINAL, FrozenMap({"digits": "1", "sign": "", "lead": "", "script": "Latn",
                                                    "prefix": "n", "suffix": ""}))
    assert cardinal.fields["prefix"] == "n"
    date = Span(0, 3, Form.DATE, FrozenMap({"day": "1", "month": "2", "written_order": "MDY"}))
    assert date.fields["written_order"] == "MDY"


def test_a_mark_that_starts_another_mark_comes_after_it():
    assert _longest_first((("e", "ste"), ("ee",))) == ("ste", "ee", "e")
