"""The shared `OrdinalMark` recognizer: a whole number that an ordinal mark follows."""
import ast
from importlib.resources import files

import pytest

from text2spoken import normalize

PAIRS = [
    ("ca-ES", "1r", "primer"), ("ca-ES", "2a", "segona"), ("ca-ES", "5è", "cinquè"),
    ("en-US", "1st", "first"), ("en-US", "22nd", "twenty-second"), ("en-US", "2rd", "2rd"),
    ("es-ES", "1.º", "primero"), ("es-ES", "2.ª", "segunda"), ("es-ES", "1º", "1º"),
    ("it-IT", "1º", "primo"), ("it-IT", "2ª", "seconda"), ("it-IT", "3°", "3°"),
    ("nl-NL", "1e", "eerste"), ("nl-NL", "3de", "derde"), ("nl-NL", "21ste", "eenentwintigste"),
]


@pytest.mark.parametrize(("tag", "written", "spoken"), PAIRS)
def test_core_recognizer_reads_the_mark(tag, written, spoken):
    assert normalize(written, tag) == spoken


OWN_CLASS = {
    "da": ("Ordinal", "a full stop and a lowercase word that is no month name, with no mark"),
    "de": ("Ordinal", "a full stop after a determiner, with no mark"),
    "eu": ("BasqueOrdinal", "a full stop and a follower word or case ending, with no mark table"),
    "fr": ("Ordinal", "the mark table is grouped by kind, and each kind limits the number"),
    "gl": ("Ordinal", "a mark after any number, with no word boundary; the kept ordinal shares the scan"),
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
