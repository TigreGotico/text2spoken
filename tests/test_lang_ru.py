"""Russian hints and the default gender. The expected words come from the cited grammar, not from a run."""
import pytest

from text2spoken import Features, FrozenMap, GrammaticalGender, NormalizationParams, analyze, normalize, render


def test_a_case_hint_reads_a_date_in_the_genitive():
    # Розенталь 1985 § 94: "выедет первого декабря".
    analysis = analyze("Он выедет 1 декабря.", "ru-RU")
    assert render(analysis, {10: Features(case="genitive")}) == "Он выедет первого декабря."


def test_a_gender_hint_wins_over_the_noun_after_the_number():
    # Грамматика-80 § 1368: "одна", "одно" are the forms of the feminine and the neuter.
    analysis = analyze("Это 1 мнение.", "ru-RU")
    assert render(analysis, {4: Features(gender=GrammaticalGender.FEMININE)}) == "Это одна мнение."


def test_the_default_gender_reads_a_number_with_no_noun():
    params = NormalizationParams(default_gender=FrozenMap({"ru": GrammaticalGender.FEMININE}))
    assert normalize("Итого: 2.", "ru-RU", params) == "Итого: две."
    assert normalize("Итого: 2.", "ru-RU") == "Итого: два."


@pytest.mark.parametrize("text", ["1 мая 2024,2 мая", "Было 1 мая 2024,2 мая", "Было 1 мая,2 мая",
                                  "«Сегодня 1 мая»,2 мая"])
def test_a_second_pass_reads_a_date_before_a_glued_mark_the_same_way(text):
    once = normalize(text, "ru-RU")
    assert normalize(once, "ru-RU") == once


def test_a_cardinal_of_30_digits_reads():
    # "сто" takes the genitive plural, and 10**27 is "октиллион" on the short scale (from memory, not fetched).
    assert normalize("1" + "0" * 29, "ru-RU") == "сто октиллионов"


@pytest.mark.parametrize("text, spoken", [
    ("2,50", "две целых пятьдесят сотых"),
    ("о 2,50", "о двух целых пятидесяти сотых"),
    ("12,30", "двенадцать целых тридцать сотых"),
    ("о 12,30", "о двенадцати целых тридцати сотых"),
])
def test_a_decimal_that_ends_in_zero_keeps_its_written_places(text, spoken):
    # The written places give the denominator: "50" is fifty hundredths, not five tenths.
    assert normalize(text, "ru-RU") == spoken


def test_an_oblique_cardinal_from_10_to_the_42_keeps_its_digits():
    # numtag#423: numtag gives the exponent of 10**42 and above in the wrong case.
    text = "о 1" + "0" * 42 + " книгах"
    assert normalize(text, "ru-RU") == text


def test_a_plural_ordinal_reads_the_numtag_plural():
    # Розенталь § 45, п. 3: "две пятых" (2/5).
    from text2spoken.core.language import resolve
    from text2spoken.core.spans import Features
    from text2spoken.lang.ru import SPELLER
    request = resolve("ru-RU", NormalizationParams())
    assert SPELLER.ordinal("5", Features(case="genitive", number="plural"), request) == "пятых"
    assert normalize("2/5", "ru-RU") == "две пятых"


# Grid of a number before a masculine noun of `ordinal_nouns` in a frame. The expected strings come from these
# rules of Russian, not from a run: a number whose plural category is one (1, 21, 101) takes the noun in the
# singular in every case and is the ordinary count (Грамматика-80 § 1366); other numbers before a singular noun
# in an oblique case name a place in a series ("на пятом этаже"); the preposition в, к or с before «второй»
# would be «во», «ко», «со», so that span stays as written; a nominative singular after 2 or more has no known
# reading, so it stays as written.
_COUNT = {  # nominative, genitive, dative
    1: ("один", "одного", "одному"), 21: ("двадцать один", "двадцати одного", "двадцати одному"),
    101: ("сто один", "ста одного", "ста одному"),
    2: ("два", None, None), 22: ("двадцать два", None, None), 5: ("пять", None, None),
    11: ("одиннадцать", None, None), 25: ("двадцать пять", None, None), 111: ("сто одиннадцать", None, None)}
_ORDINAL = {  # prepositional, genitive, dative
    1: ("первом", "первого", "первому"), 21: ("двадцать первом", "двадцать первого", "двадцать первому"),
    101: ("сто первом", "сто первого", "сто первому"),
    2: ("втором", "второго", "второму"), 22: ("двадцать втором", "двадцать второго", "двадцать второму"),
    5: ("пятом", "пятого", "пятому"), 11: ("одиннадцатом", "одиннадцатого", "одиннадцатому"),
    25: ("двадцать пятом", "двадцать пятого", "двадцать пятому"),
    111: ("сто одиннадцатом", "сто одиннадцатого", "сто одиннадцатому")}
_NOUNS = {  # nominative, genitive, dative, prepositional, genitive plural
    "год": ("год", "года", "году", "году", "лет"), "этаж": ("этаж", "этажа", "этажу", "этаже", "этажей"),
    "класс": ("класс", "класса", "классу", "классе", "классов")}
_ONE, _FEW = (1, 21, 101), (2, 22)
_PREPOSITIONAL = [("в", "год"), ("в", "класс"), ("на", "год"), ("на", "этаж")]
_GENITIVE = [(p, n) for p in ("до", "с") for n in _NOUNS] + [("в течение", "год")]
_DATIVE = [(p, n) for p in ("к", "по") for n in _NOUNS]
_CASE_INDEX = {"genitive": 1, "dative": 2}
# Left out because the right Russian is uncertain or outside the design: "с" before 101 and 111 needs «со ста»
# and «со сто» (the data knows «втор-» only); "в течение" with a number above 1 before a singular noun; "по" with
# a number above 1 (the dative after "по" may be a distributive count); "Это 5 год" (no such Russian).
_UNSURE = {("с", 101), ("с", 111)}


def _grid():
    for number in _COUNT:
        for preposition, noun in _PREPOSITIONAL:
            yield number, f"{preposition} {number} {_NOUNS[noun][3]}", preposition, noun, "prepositional"
        for preposition, noun in _GENITIVE:
            yield number, f"{preposition} {number} {_NOUNS[noun][1]}", preposition, noun, "genitive"
        for preposition, noun in _DATIVE:
            yield number, f"{preposition} {number} {_NOUNS[noun][2]}", preposition, noun, "dative"
        for noun in ("этаж", "класс"):
            yield number, f"Это {number} {_NOUNS[noun][0]}.", "", noun, "nominative"
        for noun in _NOUNS:
            count = _NOUNS[noun][0] if number in _ONE else _NOUNS[noun][1] if number in _FEW else _NOUNS[noun][4]
            yield number, f"через {number} {count}", "через", noun, "accusative"


def _expected(number, text, preposition, case):
    if case == "accusative":
        return f"через {_COUNT[number][0]} {text.split()[-1]}"
    if case == "nominative":
        return text.replace(str(number), _COUNT[number][0]) if number in _ONE else text
    if case == "prepositional":
        ordinal = _ORDINAL[number][0]
    elif number in _ONE:
        return text.replace(str(number), _COUNT[number][_CASE_INDEX[case]])
    else:
        ordinal = _ORDINAL[number][_CASE_INDEX[case]]
    if number == 2 and preposition in ("в", "к", "с"):
        return text
    return text.replace(str(number), ordinal)


_CELLS = [(number, text, preposition, case) for number, text, preposition, noun, case in _grid()
          if (preposition, number) not in _UNSURE
          and not (case in ("genitive", "dative") and number not in _ONE and preposition in ("по", "в течение"))]


@pytest.mark.parametrize("number, text, preposition, case", _CELLS)
def test_grid_of_numbers_before_ordinal_nouns(number, text, preposition, case):
    assert normalize(text, "ru-RU") == _expected(number, text, preposition, case)


def test_the_grid_holds_about_two_hundred_cells():
    assert 150 <= len(_CELLS) <= 250
