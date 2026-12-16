"""`punct2words` and `words2punct`: the marks of a text as the words of a dictation, and back. The expected texts
are written by hand from the `punctuation_names` table of Italian, not read back from the code."""
import pytest

from text2spoken import NormalizationParams, normalize, punct2words, words2punct
from text2spoken.errors import ArgumentTypeError, UnsupportedParameterError

ON = NormalizationParams(punctuation="spoken")
NAMES = ["punto e virgola", "punto interrogativo", "punto esclamativo", "puntini di sospensione", "aperta parentesi",
         "chiusa parentesi", "due punti", "a capo", "trattino", "virgola", "barra", "punto"]

WORDS = [
    ("Ciao, come stai? Bene (credo).",
     "Ciao virgola come stai punto interrogativo Bene aperta parentesi credo chiusa parentesi punto"),
    ("Costa 3,5 euro, non di più.", "Costa 3,5 euro virgola non di più punto"),
    ("Arriva alle 15.30. Poi parte.", "Arriva alle 15.30 punto Poi parte punto"),
    ("Prima riga\nSeconda riga", "Prima riga a capo Seconda riga"),
    ("Il dott. Rossi arriva; poi parte.", "Il dott. Rossi arriva punto e virgola poi parte punto"),
    ("Parto il 14 marzo 2024.", "Parto il 14 marzo 2024 punto"),
    ("Il 12/03/2024 piove.", "Il 12/03/2024 piove punto"),
    ("Pesa 1.200 g, forse.", "Pesa 1.200 g virgola forse punto"),
    ("e/o", "e barra o"),
    ("Sì - disse - va bene.", "Sì trattino disse trattino va bene punto"),
    ("Aspetta... forse.", "Aspetta puntini di sospensione forse punto"),
    ("Ok?!", "Ok punto interrogativo punto esclamativo"),
    ("Mi serve: pane, latte.", "Mi serve due punti pane virgola latte punto"),
]

ROUND_TRIPS = [
    "Ciao, come stai? Bene (credo).", "Costa 3,5 euro, non di più.", "Arriva alle 15.30. Poi parte.",
    "Prima riga\nSeconda riga\nTerza riga", "Il gatto dorme; il cane gioca.", "Parto il 14 marzo 2024.",
    "Sì - disse - va bene.", "Aspetta... forse.", "Ok?!", "Mi serve: pane, latte, uova.", "Vuoi pane e/o latte?",
    "Che bello!", "Domani piove (forse) e fa freddo.", "Il bus parte alle 9:45, non prima.", "Arrivo.\nPoi parto.",
    "Compro 2 mele, 3 pere e 4 fichi.", "La stanza (grande) è libera; l'altra (piccola) no.",
    "Chi è? Sono io!", "Una riga\n(tra parentesi)\nuna riga finale", "Pesa 12,5 kg.", "Ho letto a/b e c/d.",
    "Leggo, scrivo, studio.", "Piove... ma esco.", "Era tardi - molto tardi - e buio.", "Fine.\n",
]


@pytest.mark.parametrize("written,spoken", WORDS)
def test_punct2words_changes_only_the_marks(written, spoken):
    assert punct2words(written, "it") == spoken


def test_punct2words_takes_a_full_tag():
    assert punct2words("Ciao, come stai?", "it-IT") == "Ciao virgola come stai punto interrogativo"


SENTENCES = [
    "Ciao, come stai?", "Arrivo alle 15.30; poi parto.", "Il dott. Rossi arriva.", "Costa 12 euro, non di più.",
    "Parto il 14 marzo 2024.", "Sì - disse - va bene.", "Aspetta... forse.", "Prima riga\nSeconda riga.",
    "Ok?!", "Compro pane, latte e uova.", "Mi serve: pane (fresco) e latte.", "e/o", "Il 12/03/2024 piove.",
    "Pesa 1.200 g, forse.", "frutta, verdura, ecc.", "Vitamina B12. Poi basta.", "a dx. e a sx. regolare.",
    "Che bello!", "Domani piove (forse).", "Chi è? Sono io!", "Leggo, scrivo, studio.", "Alle 9:45 parte il bus.",
    "Una riga\n\nUn'altra riga.", "L'amico (quello alto) arriva.", "Aspetta… forse", "Era tardi - molto - e buio.",
    "Vado a Roma, poi a Milano.", "Il prezzo è 5 €, ok.", "Fine.", "Arriva il 3 maggio; parte il 5.",
]


def commands(text):
    """The command phrases of a text, found by a scan with the longest name first."""
    words = text.split()
    found = []
    at = 0
    while at < len(words):
        for size in (3, 2, 1):
            phrase = " ".join(words[at:at + size])
            if phrase in NAMES:
                found.append(phrase)
                at += size
                break
        else:
            at += 1
    return found


@pytest.mark.parametrize("text", SENTENCES)
def test_punct2words_makes_the_marks_decision_of_normalize(text):
    assert commands(punct2words(text, "it")) == commands(normalize(text, "it", ON))
    assert commands(punct2words(text, "it"))


def test_a_number_a_date_a_time_and_an_abbreviation_stay_as_written():
    assert punct2words("Il dott. Rossi, nato il 3/5/1980, arriva alle 15.30 con 2,5 kg.", "it") == \
        "Il dott. Rossi virgola nato il 3/5/1980 virgola arriva alle 15.30 con 2,5 kg punto"


def test_punct2words_reads_a_sentence_final_abbreviation_stop():
    assert punct2words("frutta, verdura, ecc.", "it") == "frutta virgola verdura virgola ecc. punto"


def test_punct2words_with_no_marks_gives_the_text():
    assert punct2words("Ciao come stai", "it") == "Ciao come stai"
    assert punct2words("", "it") == ""


def test_words2punct_with_no_command_words_gives_the_text():
    assert words2punct("Ciao come stai", "it") == "Ciao come stai"
    assert words2punct("  Ciao,  come\tstai?\n", "it") == "  Ciao,  come\tstai?\n"
    assert words2punct("", "it") == ""


@pytest.mark.parametrize("spoken,written", [
    ("ciao virgola come stai", "ciao, come stai"),
    ("ok punto", "ok."),
    ("uno punto e virgola due", "uno; due"),
    ("uno due punti due", "uno: due"),
    ("che bello punto esclamativo", "che bello!"),
    ("chi e punto interrogativo", "chi e?"),
    ("ok puntini di sospensione forse", "ok... forse"),
    ("ok aperta parentesi si chiusa parentesi punto", "ok (si)."),
    ("aperta parentesi si chiusa parentesi", "(si)"),
    ("e barra o", "e/o"),
    ("barra", "/"),
    ("uno barra due barra tre", "uno/due/tre"),
    ("a trattino b", "a - b"),
    ("riga a capo riga", "riga\nriga"),
    ("riga a capo", "riga\n"),
    ("a capo riga", "\nriga"),
    ("riga punto a capo riga", "riga.\nriga"),
    ("ok punto interrogativo punto esclamativo", "ok?!"),
    ("ok punto punto punto", "ok..."),
    ("Punto", "."),
    ("PUNTO E VIRGOLA", ";"),
    ("Ciao A Capo Bene", "Ciao\nBene"),
])
def test_words2punct_spacing(spoken, written):
    assert words2punct(spoken, "it") == written


@pytest.mark.parametrize("spoken,written", [
    ("riga uno punto\nriga due", "riga uno.\nriga due"),
    ("riga uno virgola\nriga due", "riga uno,\nriga due"),
    ("riga uno punto\n\nriga due", "riga uno.\n\nriga due"),
    ("riga uno punto \t\n riga due", "riga uno.\nriga due"),
    ("riga uno punto esclamativo\nriga due", "riga uno!\nriga due"),
    ("riga uno punto riga due", "riga uno. riga due"),
    ("riga uno\nriga due punto riga tre", "riga uno\nriga due. riga tre"),
    ("riga uno punto   riga due", "riga uno. riga due"),
    ("riga uno punto\r\nriga due", "riga uno.\r\nriga due"),
    ("riga uno punto \r\n\r\nriga due", "riga uno.\r\n\r\nriga due"),
    ("riga uno punto\n\r\n riga due", "riga uno.\n\r\nriga due"),
])
def test_words2punct_keeps_a_line_break_after_a_mark(spoken, written):
    assert words2punct(spoken, "it") == written


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="issue #1044: due punti before a word that makes it a count reads as a colon")
def test_words2punct_due_punti_as_a_count():
    assert words2punct("abbiamo due punti in classifica", "it") == "abbiamo due punti in classifica"


def test_words2punct_takes_the_longest_name_first():
    assert words2punct("a punto e virgola b punto c", "it") == "a; b. c"
    assert words2punct("a punto interrogativo b", "it") == "a? b"


def test_words2punct_matches_whole_words_only():
    assert words2punct("puntone punto, virgolato", "it") == "puntone punto, virgolato"
    assert words2punct("a capo,", "it") == "a capo,"



@pytest.mark.parametrize("text", [
    "tre virgola cinque", "ho 3 virgola 5 euro", "uno virgola due tre e basta", "cento e tre virgola cinque",
])
def test_a_decimal_virgola_stays_as_words(text):
    assert words2punct(text, "it") == text


def test_a_virgola_beside_a_number_that_is_no_decimal_is_a_mark():
    assert words2punct("ho venti virgola poi dieci", "it") == "ho venti, poi dieci"
    assert words2punct("tre virgola cinque virgola ok", "it") == "tre virgola cinque, ok"


def test_the_word_punto_is_a_mark_even_as_a_noun():
    assert words2punct("il punto di vista", "it") == "il. di vista"


def test_names_replace_the_words_of_a_mark_in_both_directions():
    names = {"(": "apri tonda", ")": "chiudi tonda"}
    assert punct2words("ok (si).", "it", names) == "ok apri tonda si chiudi tonda punto"
    assert words2punct("ok apri tonda si chiudi tonda punto", "it", names) == "ok (si)."
    assert words2punct("ok aperta parentesi si", "it", names) == "ok aperta parentesi si"
    assert punct2words("a\nb", "it", {"\n": "nuova riga"}) == "a nuova riga b"
    assert words2punct("a Nuova Riga b", "it", {"\n": "nuova riga"}) == "a\nb"


def test_names_add_a_mark_that_the_table_has_not():
    assert punct2words("a; b", "it", {";": "semicolon"}) == "a semicolon b"
    assert words2punct("a semicolon b", "it", {";": "semicolon"}) == "a; b"
    assert words2punct("a punto e virgola b", "it", {";": "semicolon"}) == "a. e, b"
    assert words2punct("a punto e virgola b", "it", {"@": "chiocciola"}) == "a; b"
    assert words2punct("a chiocciola b", "it", {"@": "chiocciola"}) == "a @ b"


@pytest.mark.parametrize("text", ROUND_TRIPS)
def test_the_round_trip_gives_the_text(text):
    assert words2punct(punct2words(text, "it"), "it") == text


def test_an_ellipsis_character_comes_back_as_three_full_stops():
    assert punct2words("Aspetta… forse", "it") == "Aspetta puntini di sospensione forse"
    assert words2punct("Aspetta puntini di sospensione forse", "it") == "Aspetta... forse"


def test_a_dash_character_comes_back_as_a_hyphen():
    assert words2punct(punct2words("Sì – disse – va bene", "it"), "it") == "Sì - disse - va bene"


@pytest.mark.parametrize("function", [punct2words, words2punct])
def test_a_language_with_no_table_raises(function):
    with pytest.raises(UnsupportedParameterError, match="punctuation_names"):
        function("Hello, world.", "en")


@pytest.mark.parametrize("function", [punct2words, words2punct])
def test_the_arguments_are_checked(function):
    with pytest.raises(TypeError):
        function(5, "it")


@pytest.mark.parametrize("names, kind", [([(",", "pausa")], "list"), ([], "list"), ("", "str"), ((), "tuple"),
                                         (0, "int")])
@pytest.mark.parametrize("helper", [punct2words, words2punct])
def test_names_that_is_not_a_map_is_refused(helper, names, kind):
    with pytest.raises(ArgumentTypeError, match=f"names must be dict, not {kind}"):
        helper("ciao", "it", names=names)


@pytest.mark.parametrize("helper", [punct2words, words2punct])
def test_empty_names_reads_as_no_names(helper):
    assert helper("ciao, mondo virgola", "it", names={}) == helper("ciao, mondo virgola", "it")
