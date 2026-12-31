"""The public contract that other libraries read: the `t2s2:` prefix of `revision(lang)`, the order of
`distributions(lang)` and the fields of `Support` (docs/api.md, sections "revision" and "supports").

phoonnx keeps the revision with its phoneme caches and reads `supports(lang).tag`, `.code` and `.forms`; scriptconv
reads the same records. A change to a name, a type or an order here breaks those callers. A new field of `Support`
does not break them, so the tests allow it."""
import dataclasses
import re
import typing

import pytest

from text2spoken import Support, distributions, revision, supports
from text2spoken.params import Animacy, Form, FrozenMap, GrammaticalGender

CORE = ("text2spoken", "linguatag", "quebra-frases", "unicode-rbnf")

SUPPORT_FIELDS = {
    "tag": str,
    "code": str,
    "forms": frozenset[Form],
    "genders": frozenset[GrammaticalGender],
    "animacies": frozenset[Animacy],
    "noun_classes": frozenset[str],
    "numeral_systems": frozenset[str],
    "options": FrozenMap,
    "not_applicable": frozenset[str],
    "context_words": bool,
}

TAGS = ["pt-PT", "pt", "pt-BR", "en-US", "de-DE", "ar-SA", "ru-RU", "ja-JP", "tdt", "pl-PL", "vi-VN", "fy-NL"]

REVISION = re.compile(r"t2s2:[A-Za-z0-9._-]+==[^;=\s]+(;[A-Za-z0-9._-]+==[^;=\s]+)*")


@pytest.mark.parametrize("lang", TAGS)
def test_the_revision_starts_with_t2s2_and_lists_each_distribution_in_order(lang):
    value = revision(lang)
    assert value.startswith("t2s2:")
    assert REVISION.fullmatch(value), value
    names = tuple(pair.split("==")[0] for pair in value.removeprefix("t2s2:").split(";"))
    assert names == distributions(lang)


@pytest.mark.parametrize("lang", TAGS)
def test_distributions_give_text2spoken_then_the_core_then_the_writers(lang):
    names = distributions(lang)
    assert names[0] == "text2spoken"
    assert names[:len(CORE)] == CORE
    assert not set(names[len(CORE):]) & set(CORE)
    assert len(names) == len(set(names))


def test_the_writers_of_pt_pt_come_after_the_core():
    assert distributions("pt-PT") == (*CORE, "numtag", "chronologia")


def test_support_is_a_frozen_dataclass():
    assert dataclasses.is_dataclass(Support)
    assert Support.__dataclass_params__.frozen


def test_support_keeps_each_field_with_its_type():
    hints = typing.get_type_hints(Support)
    missing = SUPPORT_FIELDS.keys() - hints.keys()
    assert not missing, f"Support lost the fields {sorted(missing)}"
    changed = {name: hints[name] for name, kind in SUPPORT_FIELDS.items() if hints[name] != kind}
    assert not changed, f"Support changed the types of {changed}"


@pytest.mark.parametrize("lang", TAGS)
def test_the_values_of_supports_have_the_types_of_the_fields(lang):
    record = supports(lang)
    for name, kind in SUPPORT_FIELDS.items():
        value = getattr(record, name)
        origin = typing.get_origin(kind)
        if origin is None:
            assert isinstance(value, kind), (name, value)
        else:
            assert isinstance(value, origin), (name, value)
            (member,) = typing.get_args(kind)
            assert all(isinstance(item, member) for item in value), (name, value)
