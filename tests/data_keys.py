"""The data keys that the shared code of the core reads, and the shape that each key must have.

A language file gives these keys in `data` and `Variety.data`. The core reads each one with `data.get`, so a key
with a wrong name or a wrong shape turns a rule off with no error. Clause 6 of the contract checks the shape of
each key that a file gives. `test_contract.py` checks that this list holds every key that the core reads.
"""
from collections.abc import Callable

from text2spoken.core.numbers import SIGNS
from text2spoken.params import OPTIONS, Form, FrozenMap

Shape = Callable[[object, str], None]


def text(value, where: str) -> None:
    assert type(value) is str, f"{where}: {value!r} is not a string"


def word(value, where: str) -> None:
    assert type(value) is str and value, f"{where}: {value!r} is not a non-empty string"


def character(value, where: str) -> None:
    assert type(value) is str and len(value) == 1, f"{where}: {value!r} is not one character"


def lower(value, where: str) -> None:
    assert type(value) is str and value and value == value.lower(), f"{where}: {value!r} is not a lowercase string"


def lower_letter(value, where: str) -> None:
    assert type(value) is str and len(value) == 1 and value.isalpha() and value == value.lower(), \
        f"{where}: {value!r} is not one lowercase letter"


def capital_word(value, where: str) -> None:
    assert type(value) is str and value.isalpha() and value.isupper(), f"{where}: {value!r} is not a word in capitals"


def capitals(value, where: str) -> None:
    assert type(value) is str and len(value) >= 2 and all(c.isupper() for c in value), \
        f"{where}: {value!r} is not a run of two or more capital letters"


def digits(value, where: str) -> None:
    assert type(value) is str and value.isascii() and value.isdigit(), f"{where}: {value!r} is not ASCII digits"


def count(value, where: str) -> None:
    assert type(value) is int and value > 0, f"{where}: {value!r} is not a positive integer"


def rgb(value, where: str) -> None:
    assert type(value) is str and len(value) == 6 and all(c in "0123456789abcdef" for c in value), \
        f"{where}: {value!r} is not six lowercase hex digits"


def script(value, where: str) -> None:
    assert type(value) is str and len(value) == 4 and value.isalpha() and value.istitle(), \
        f"{where}: {value!r} is not an ISO 15924 script code such as 'Latn'"


def reading(value, where: str) -> None:
    assert value is None or type(value) is str, f"{where}: {value!r} is neither a string nor None"


def boolean(value, where: str) -> None:
    assert type(value) is bool, f"{where}: {value!r} is not true or false"


def anything(value, where: str) -> None:
    pass


def one_of(*values: str) -> Shape:
    def check(value, where: str) -> None:
        assert value in values, f"{where}: {value!r} is not one of {sorted(values)}"
    return check


def list_of(item: Shape, length: int | None = None, minimum: int = 0) -> Shape:
    def check(value, where: str) -> None:
        assert isinstance(value, tuple), f"{where}: {value!r} is not a list"
        assert length is None or len(value) == length, f"{where}: {len(value)} entries, not {length}"
        assert len(value) >= minimum, f"{where}: fewer than {minimum} entries"
        for index, entry in enumerate(value):
            item(entry, f"{where}[{index}]")
    return check


def map_of(key: Shape, value: Shape) -> Shape:
    def check(table, where: str) -> None:
        assert isinstance(table, FrozenMap), f"{where}: {table!r} is not an object"
        for name, entry in table.items():
            key(name, f"{where} key")
            value(entry, f"{where}.{name}")
    return check


def record(optional: dict[str, Shape] | None = None, **fields: Shape) -> Shape:
    """An object that holds at least these fields, and the optional fields in their shape when it holds them; the
    language file may add its own."""
    def check(table, where: str) -> None:
        assert isinstance(table, FrozenMap), f"{where}: {table!r} is not an object"
        for name, field in fields.items():
            assert name in table, f"{where}: no {name!r}"
            field(table[name], f"{where}.{name}")
        for name, field in (optional or {}).items():
            if name in table:
                field(table[name], f"{where}.{name}")
    return check


WORDS = list_of(word)

SHAPES: dict[str, Shape] = {
    "abbreviations": map_of(word, reading),
    "address_directions": map_of(lower, word),
    "address_position": one_of("first", "last"),
    "address_saints": map_of(lower, word),
    "address_states": WORDS,
    "address_suffixes": map_of(lower, word),
    "address_units": map_of(lower, word),
    "case_suffixes": WORDS,
    "roman_nouns_after": WORDS,
    "roman_feminine_nouns": WORDS,
    "roman_article_numerals": WORDS,
    "roman_nouns_before": WORDS,
    "roman_names": WORDS,
    "roman_ordinal_limit": count,
    "clock_marks": list_of(record(mark=word, seconds=boolean, needs=one_of("evidence", "day_period", "none"),
                                  optional={"closes_hour": boolean})),
    "color_words": WORDS,
    "colors": map_of(rgb, word),
    "currencies": map_of(word, record(optional={"symbols": list_of(word, minimum=1)})),
    "currency_symbols": WORDS,
    "day_periods": map_of(word, WORDS),
    "defaults": map_of(one_of(*OPTIONS), text),
    "digit_words": list_of(word, length=10),
    "decimal_break": character,
    "dimension_marks": WORDS,
    "elision_marks": list_of(character),
    "electronic_labels": map_of(word, one_of("word", "letters")),
    "electronic_schemes": map_of(word, one_of("read", "drop")),
    "electronic_symbols": map_of(character, word),
    "electronic_tlds": WORDS,
    "fraction_denominators": list_of(digits, minimum=1),
    "electronic_vowels": list_of(one_of(*"abcdefghijklmnopqrstuvwxyz"), minimum=1),
    "function_words": WORDS,
    "idioms": map_of(word, text),
    "leads": map_of(word, text),
    "letter_names": map_of(lower_letter, word),
    "letter_codas": list_of(lower),
    "letter_free_consonants": list_of(lower),
    "letter_label_nouns": WORDS,
    "letter_onsets": list_of(lower),
    "letter_runs": map_of(capitals, one_of("word", "letters")),
    "letter_words": list_of(capital_word),
    "letter_vowels": list_of(lower, minimum=1),
    "unnamed_letters": one_of("as_written"),
    "list_links": WORDS,
    "mixed_half": map_of(one_of("masculine", "feminine", "neuter", "common", "other"), word),
    "mixed_word": word,
    "number_abbreviations": map_of(word, reading),
    "number_gaps": list_of(text, minimum=1),
    "number_marks": map_of(script, list_of(record(decimal=word, group=text), minimum=1)),
    "operators": map_of(character, word),
    "patterns": map_of(word, word),
    "percent": record(signs=list_of(word, minimum=1), position=one_of("after", "before", "either"),
                      optional={"word": word}),
    "no_phone_shapes": WORDS,
    "phone_kept_shapes": WORDS,
    "phone_shapes": WORDS,
    "phone_unit_shapes": WORDS,
    "phone_words": WORDS,
    "proclitics": WORDS,
    "punctuation_names": map_of(word, word),
    "range_marks": WORDS,
    "range_word": text,
    "scales": map_of(word, text),
    "sentence_final": WORDS,
    "short_codes": list_of(digits),
    "sign_words": map_of(one_of(*SIGNS.values()), word),
    "symbols": map_of(word, one_of(*Form)),
    "symbol_names": map_of(character, word),
    "time_suffixes": WORDS,
    "time_after_words": WORDS,
    "time_leads": list_of(lower),
    "time_symbols": WORDS,
    "time_vetoes": WORDS,
    "time_words": WORDS,
    "titles": map_of(word, reading),
    "unit_symbols": WORDS,
    "unit_aliases": map_of(word, word),
    "extra_units": map_of(word, anything),
    "unjoined_symbols": list_of(capitals),
    "spaced_unit_symbols": WORDS,
    "number_word_units": WORDS,
    "unit_first_symbols": WORDS,
    "label_determiners": WORDS,
    "decimal_unit_symbols": WORDS,
    "units": map_of(word, anything),
    "year_words": WORDS,
    "year_links": WORDS,
}
"""Each key that the core reads, with its shape. A shape names only what the core reads: the value of a unit is
for the verbalizers of the file, so the core reads the unit names only."""

SYMBOL_KEYS = frozenset({"symbols", "units", "unit_symbols", "unit_aliases", "extra_units", "operators", "currencies",
                         "currency_symbols", "symbol_names", "leads"})
"""The keys that the `SYMBOL` form reads: the tables that give a character to another form, which the form then does
not read, the names of the language file for a character, and the leads, before which a name takes a space. The
`EMOJI` form reads the same keys, because it shares the spacing of `SYMBOL`, and a name of either form touches the
other."""

READERS: dict[str, frozenset[str]] = {
    "lexicon": frozenset(),
    "cardinal": frozenset({"number_marks", "leads", "sign_words", "symbols", "proclitics", "case_suffixes"}),
    "decimal": frozenset({"number_marks", "symbols", "proclitics", "case_suffixes"}),
    "fraction": frozenset({"number_marks", "symbols", "units", "unit_symbols", "unit_aliases", "extra_units", "number_gaps",
                            "proclitics", "case_suffixes", "currencies", "currency_symbols", "fraction_denominators"}),
    "idiom": frozenset({"idioms", "proclitics", "case_suffixes"}),
    "range": frozenset({"number_marks", "range_marks", "symbols", "proclitics", "case_suffixes"}),
    "date_numeric": frozenset({"symbols", "proclitics", "case_suffixes"}),
    "time_clock": frozenset({"range_word", "range_marks", "clock_marks", "time_words", "day_periods", "time_suffixes",
                            "time_vetoes", "time_leads", "time_after_words"}),
    "percent": frozenset({"number_marks", "number_gaps", "percent", "range_word", "range_marks", "proclitics",
                        "case_suffixes"}),
    "money": frozenset({"number_marks", "number_gaps", "currencies", "currency_symbols", "scales", "range_word",
                      "range_marks", "proclitics", "case_suffixes"}),
    "percent_range": frozenset({"number_marks", "number_gaps", "percent", "scales", "range_marks", "range_word", "proclitics",
                                "case_suffixes"}),
    "money_range": frozenset({"number_marks", "number_gaps", "currencies", "currency_symbols", "scales", "percent",
                            "range_marks", "range_word", "proclitics", "case_suffixes"}),
    "kept_money": frozenset({"number_marks", "number_gaps", "proclitics", "case_suffixes", "symbols", "symbol_names",
                           "currencies", "currency_symbols"}),
    "measure": frozenset({"number_marks", "number_gaps", "elision_marks", "symbols", "units", "unit_symbols",
                        "unit_aliases", "extra_units", "unjoined_symbols", "spaced_unit_symbols", "decimal_unit_symbols", "dimension_marks", "range_marks", "proclitics", "case_suffixes"}),
    "telephone": frozenset({"phone_words", "clock_marks", "day_periods", "phone_shapes", "phone_unit_shapes",
                          "phone_kept_shapes", "no_phone_shapes", "short_codes", "list_links", "operators", "symbols",
                          "proclitics", "case_suffixes", "function_words", "time_suffixes", "time_symbols",
                          "patterns", "digit_words"}) | SYMBOL_KEYS,
    "expression": frozenset({"number_marks", "operators", "patterns", "symbols"}),
    "word_measure": frozenset({"number_word_units", "unit_symbols", "unit_aliases", "extra_units",
                              "unjoined_symbols", "decimal_unit_symbols", "units", "number_marks", "elision_marks",
                              "symbols"}),
    "unit_first_measure": frozenset({"unit_first_symbols", "label_determiners", "number_marks", "symbols"}),
    "year": frozenset({"year_words", "year_links", "function_words", "range_marks", "range_word", "number_marks",
                       "units", "unit_symbols", "unit_aliases", "extra_units", "operators", "dimension_marks"}),
    "color": frozenset({"color_words"}),
    "electronic": frozenset({"electronic_schemes", "electronic_tlds"}),
    "abbreviation": frozenset({"titles", "number_abbreviations", "abbreviations", "sentence_final", "electronic_tlds",
                              "electronic_schemes"}),
    "space_groups": frozenset(),
    "roman": frozenset({"roman_nouns_after", "roman_feminine_nouns", "roman_article_numerals",
                         "roman_nouns_before", "roman_names",
                         "roman_ordinal_limit", "list_links"}),
    "letters": frozenset({"letter_names", "letter_vowels", "letter_onsets", "letter_codas", "letter_free_consonants",
                          "letter_runs", "letter_words", "letter_label_nouns"}),
    "symbol": SYMBOL_KEYS,
    "emoji": SYMBOL_KEYS,
    "say_as_address": frozenset({"address_directions", "address_position", "address_saints", "address_states",
                                 "address_suffixes", "address_units"}),
    "say_as_characters": frozenset({"letter_names", "unnamed_letters"}),
    "speak_cardinal": frozenset({"digit_words", "sign_words", "leads"}),
    "speak_lexicon": frozenset(),
    "speak_electronic": frozenset({"electronic_symbols", "letter_names", "electronic_vowels", "electronic_labels",
                                   "electronic_schemes", "digit_words", "symbol_names"}),
    "speak_letters": frozenset({"letter_names", "digit_words", "letter_vowels", "letter_onsets", "letter_codas",
                                "letter_free_consonants", "letter_runs"}),
    "speak_decimal": frozenset({"sign_words"}),
    "speak_fraction": frozenset({"sign_words", "mixed_half", "mixed_word"}),
    "speak_ordinal": frozenset(),
    "speak_roman": frozenset(),
    "speak_range": frozenset({"range_word"}),
    "speak_percent": frozenset({"percent", "sign_words", "range_word"}),
    "speak_expression": frozenset({"operators", "sign_words"}),
    "speak_telephone": frozenset({"digit_words", "sign_words"}),
    "speak_abbreviation": frozenset({"titles", "abbreviations", "number_abbreviations"}),
    "speak_idiom": frozenset({"idioms"}),
    "speak_color": frozenset({"colors", "digit_words"}),
    "render": frozenset({"symbols", "punctuation_names", "decimal_break", "digit_words"}),
    "effective_params": frozenset({"defaults"}),
}
"""The keys that each shared recognizer reads, by its name in `SHARED`. Then the keys that each shared verbalizer
reads, by its name in the core, and the keys of the unread check of `render` and of the option defaults of
`effective_params`. The telephone reader reads `patterns`, `time_suffixes` and `time_symbols` for the clock marks
that end a run. `speak_electronic` also reads the keys of the `symbol`
reader, with a default for each, to find the `SYMBOL` name of a character in an address. The telephone reader reads
them to find a character that `SYMBOL` reads between a phone word and the digits, and `digit_words`, to find whether
a `1` reads as a function word."""

THROUGH_SYMBOL = dict.fromkeys(("cardinal", "decimal", "fraction"), SYMBOL_KEYS - {"leads"})
"""The keys that `reads_symbol` reads for these shared recognizers, in a file that uses `SYMBOL`, to find whether
`SYMBOL` reads a currency sign next to a number. A file with no `SYMBOL` needs none of these keys for them."""
THROUGH_ABBREVIATION = {"telephone": READERS["abbreviation"]}
"""The keys that the telephone reader reads through the `abbreviation` reader, in a file that uses it, to judge an
abbreviation between a phone word and the digits by its reading. A file with no `abbreviation` needs none of them."""
PHONE_SHAPE_KEYS = ("phone_shapes", "phone_unit_shapes", "phone_kept_shapes", "no_phone_shapes")
"""The tables of regexes that the shared telephone recognizer compiles."""

OPTIONAL = frozenset({
    "proclitics", "case_suffixes", "time_suffixes", "time_vetoes", "time_leads", "time_after_words", "time_symbols", "range_marks", "range_word", "day_periods",
    "electronic_labels",
    "unnamed_letters", "letter_runs", "letter_free_consonants", "letter_words", "letter_label_nouns", "unjoined_symbols",
    "decimal_unit_symbols", "unit_aliases", "extra_units", "spaced_unit_symbols",
    "symbol_names", "function_words", "electronic_tlds", "electronic_schemes",
    "colors", "number_gaps", "elision_marks", "mixed_half", "mixed_word", "fraction_denominators", "decimal_break",
})
"""Keys whose absence means that the language has none, so a file that uses their reader may leave them out.
Design section 4.2 lets a language have no range word: "A language that marks a range with case endings has no
range word", and "With no range word the default leaves the pair as written"."""

ALTERNATIVES = (frozenset({"units", "unit_symbols"}), frozenset({"currencies", "currency_symbols"}))
"""Keys of which a file gives at least one: its own unit table, or the unit symbols that it reads from CLDR, and its
own currency table, or the currency symbols that it reads from CLDR."""
