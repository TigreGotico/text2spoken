"""Dutch readings outside the sentence rows: text with a line break or a tab, which a row of tests/data/nl.tsv
cannot hold."""
import time

import pytest

from tests.contract import request_for
from text2spoken import Form, NormalizationParams, SayAs, effective_params, normalize
from text2spoken.core import language as loader

LETTERS = NormalizationParams().plus(Form.LETTERS)


@pytest.mark.parametrize("gap", ["\n", "\r\n", "\t"])
def test_a_line_break_or_a_tab_after_the_year_words_gives_a_count(gap):
    """A year needs one space, one no-break space or one narrow no-break space after `in het jaar`, so the number
    reads as the count of row nl-161."""
    text = f"In het jaar{gap}1450 kwamen er mensen."
    assert normalize(text, "nl-NL") == f"In het jaar{gap}duizend vierhonderdvijftig kwamen er mensen."


@pytest.mark.parametrize(("text", "expected"), [
    ("14:30", "veertien uur dertig"),
    ("14.30 uur", "veertien uur dertig"),
    ("09:00", "negen uur"),
    ("00:05", "nul uur vijf"),
])
def test_a_say_as_time_reads_the_hour_uur_and_the_minutes(text, expected):
    """Taaladvies.net, "Kloktijden": "16.50 uur als 'zestien uur vijftig'"."""
    assert normalize(text, "nl-NL", say_as=SayAs(interpret_as="time")) == expected


@pytest.mark.parametrize("text", ["om 1.15 euro", "om 2.50 per stuk", "om 2.50 kg"])
def test_an_amount_after_om_is_no_clock_time(text):
    """A currency word, a unit symbol or "per" after the number declines the clock time of the time word "om", so
    the amount stays as written."""
    assert normalize(text, "nl-NL") == text


def test_om_before_a_clock_time_still_reads_the_time():
    assert normalize("om 14.30 vertrekt de trein", "nl-NL") == "om veertien uur dertig vertrekt de trein"


@pytest.mark.parametrize(("letter", "name"), [
    ("A", "aa"), ("B", "bee"), ("C", "cee"), ("D", "dee"), ("E", "ee"), ("F", "ef"), ("G", "gee"), ("H", "haa"),
    ("I", "ie"), ("J", "jee"), ("K", "kaa"), ("L", "el"), ("M", "em"), ("N", "enn"), ("O", "oo"), ("P", "pee"),
    ("Q", "kuu"), ("R", "err"), ("S", "es"), ("T", "tee"), ("U", "uu"), ("V", "vee"), ("W", "wee"), ("X", "iks"),
    ("Y", "Griekse ij"), ("Z", "zet"),
])
def test_each_letter_reads_by_its_name(letter, name):
    """The Dutch Wiktionary pronunciation of each letter, in Dutch spelling: /a/, /be/, /se/, /de/, /e/, /ɛf/, /ɣe/,
    /ha/, /i/, /je/, /ka/, /ɛl/, /ɛm/, /ɛn/, /o/, /pe/, /ky/, /ɛr/, /ɛs/, /te/, /y/, /ve/, /we/, /ɪks/, "Griekse ij"
    and /zɛt/."""
    assert normalize(f"{letter}2", "nl-NL", LETTERS) == f"{name} twee"


@pytest.mark.parametrize(("text", "expected"), [
    ("de cao", "de cee aa oo"),
    ("de CAO", "de cee aa oo"),
    ("de VOF", "de vee oo ef"),
    ("DE TREIN VAN DE NS RIJDT NIET", "DE TREIN VAN DE enn es RIJDT NIET"),
    ("HIJ HEEFT ZELFS GEZEGD WAAR HIJ THUIS WOONT", "HIJ HEEFT ZELFS GEZEGD WAAR HIJ THUIS WOONT"),
    ("WORDT VRIENDSCHAP FANTASTISCH", "WORDT VRIENDSCHAP FANTASTISCH"),
    ("OK", "OK"),
    ("ok dan", "ok dan"),
    ("de EHBO", "de ee haa bee oo"),
    ("de ICT", "de ie cee tee"),
    ("de AOW", "de aa oo wee"),
    ("de URL", "de uu err el"),
    ("het ISS", "het ie es es"),
    ("het NAP", "het enn aa pee"),
    ("de WHO", "de wee haa oo"),
    ("HET HERFSTFEEST IS IN DE TUIN", "HET HERFSTFEEST IS IN DE TUIN"),
    ("de CIA", "de cee ie aa"),
    ("de WAO", "de wee aa oo"),
    ("de AEX", "de aa ee iks"),
    ("de HAVO", "de HAVO"),
    ("de SERV", "de SERV"),
    ("de havo", "de havo"),
    ("de cd's", "de cee dee's"),
    ("een PDF-bestand", "een pee dee ef-bestand"),
    ("mail info@pc.nl", "mail info@pc.nl"),
])
def test_a_run_reads_as_a_word_or_letter_by_letter(text, expected):
    """Wiktionary: cao /sejaˈʔo/, CIA /ˌsiɑjˈe/, WAO /weaˈo/, AEX /ˌaeˈʔɪks/, havo /ˈhavo/. Team Taaladvies lists
    SERV as a letterwoord. Taaladvies.net gives vof as an initialism. A heading of ordinary words stays as
    written, and Dutch ⟨ij⟩ is one vowel. Taaladvies.net gives "oké" for OK, which the form cannot write.
    Wiktionary and Team Taaladvies give EHBO, ICT, AOW, URL, ISS and NAP letter by letter. An address stays as
    written."""
    assert normalize(text, "nl-NL", LETTERS) == expected


def test_params_with_no_letters_form_keep_initialisms():
    text = "De btw, de tv en de NS."
    assert normalize(text, "nl-NL", NormalizationParams()) == text


@pytest.mark.parametrize("text", [
    "NA DE OORLOG", "GA AL AF", "HA PA EN MA", "HÉ, kom.", "Aan het IJ.", "De IJ-tunnel.", "Mevrouw Cao belt.",
    "info@NOS.nl", "Zie https://www.site.nl/PDF", "Open rapport.PDF",
    "Zie hoofdstuk XXIV.", "OOGST KORPS SFEER SJAAL HOOGST", "VONDST TRIOMF ERWTEN WERELDS", "QUIZ CLUBS SNACKS FILMS",
    "CURAÇAO, ESPAÑA en FRANÇOIS",
])
def test_words_headings_addresses_and_numerals_stay_as_written(text):
    """Wiktionary gives IJ /ɛi/."""
    assert normalize(text, "nl-NL", LETTERS) == text


@pytest.mark.parametrize(("text", "expected"), [
    ("SOS", "es oo es"),
    ("De AED, de SUV en de UWV.", "De aa ee dee, de es uu vee en de uu wee vee."),
    ("De IMF, de WOZ en de OVSE.", "De ie em ef, de wee oo zet en de oo vee es ee."),
    ("Tv kijken. Cd kopen!\nDvd erbij.", "tee vee kijken. cee dee kopen!\ndee vee dee erbij."),
    ("CD, CV, MC en XL", "cee dee, cee vee, em cee en iks el"),
    ("Dr. Cao belt.", "Doctor Cao belt."),
    ("Johannes XXIII", "Johannes de Drieëntwintigste"),
])
def test_initialisms_read_letter_by_letter(text, expected):
    """Wiktionary: SOS /ˌɛsoˈɛs/, aed /ˌaʔeˈde/, WOZ-waarde /ˌweʔoˈzɛtwardə/, UWV /yweˈve/, OVSE /ˌoveʔɛsˈe/, IMF
    "initiaalwoord". Team Taaladvies, "Spelling van initiaalwoorden", lists SUV. Taaladvies.net reads the numeral of
    a ruler as an ordinal after "de"."""
    assert normalize(text, "nl-NL", LETTERS) == expected


@pytest.mark.parametrize("text", [
    "JA, DAT KAN", 'Hij riep: "JA!"', "ZO'N DAG", "Ik wil DE beste zijn.", "Dat is ZO mooi.", "Jan DE BOER",
    "HÉ, JA!", "Ik zag de AF.", "1E 2E 2DE 19E 20STE", "Op de 1E dag", "DR. MR. DHR. NR. ST. BLZ. ENZ.",
    "MR. de Vries", "ERWT BURCHT INFARCT SFINX", "Zie de ERWT, de BURCHT en de SFINX.", "/home/BTW/pdf",
    "Open ./NOS/CV nu", "BRR! HET IS KOUD!", "OW! MIJN VOET!", "Hm, PFF.", "Dat IS mooi.", "Wat IS dat?", "Vraag het OM en ME.", "SHH, stil.",
])
def test_capital_words_ordinals_abbreviations_and_paths_stay_as_written(text):
    """Wiktionary gives the two-letter words as Dutch words.
    Onze Taal, "d, t of dt", gives the stem plus t of a verb, a cluster that closes a syllable."""
    assert normalize(text, "nl-NL", LETTERS) == text


@pytest.mark.parametrize(("text", "expected"), [
    ("NU: 50% KORTING", "NU: vijftig procent KORTING"),
    ("ZO'N 20 MENSEN", "ZO'N twintig MENSEN"),
    ("Mevr. DE VRIES", "Mevrouw DE VRIES"),
])
def test_a_capital_word_stays_next_to_another_form_on_both_passes(text, expected):
    """Design 17.7: a second pass changes nothing."""
    assert normalize(text, "nl-NL", LETTERS) == expected
    assert normalize(expected, "nl-NL", LETTERS) == expected


@pytest.mark.parametrize(("text", "expected"), [
    ("DE PRIJS IS BTW INBEGREPEN", "DE PRIJS IS bee tee wee INBEGREPEN"),
    ("DE EU EN DE VS PRATEN OVER DE BTW.", "de ee uu en de vee es PRATEN OVER de bee tee wee."),
    ("PRINT DE PDF VAN KLM OP A4.", "PRINT de pee dee ef VAN kaa el em op aa vier."),
    ("KIJK nou: DE TV STAAT AAN.", "KIJK nou: DE tee vee STAAT AAN."),
    ("DE WINKEL OPENT OM 9 UUR MET BTW EN EU KORTING.",
     "DE WINKEL OPENT OM negen UUR MET bee tee wee EN ee uu KORTING."),
    ("DE BTW IS 21%", "de bee tee wee is eenentwintig procent"),
    ("WK 2026 IN DE VS", "wee kaa tweeduizend zesentwintig in de vee es"),
    ("ING, ABN AMRO, SNS, KPN en NOS", "ING, aa bee enn AMRO, es enn es, kaa pee enn en enn oo es"),
    ("IBAN NL91 ABNA 0417 1643 00", "IBAN enn el eenennegentig ABNA nul vier één zeven één zes vier drie nul nul"),
    ("BREAKING: NCSC WAARSCHUWT VOOR HACKERS", "BREAKING: enn cee es cee WAARSCHUWT VOOR HACKERS"),
    ("Btw IS NIET HIER JOHN", "bee tee wee IS NIET HIER jee oo haa enn"),
])
def test_an_initialism_in_a_shouted_sentence_reads_letter_by_letter_on_both_passes(text, expected):
    """Design 17.7: a second pass changes nothing."""
    assert normalize(text, "nl-NL", LETTERS) == expected
    assert normalize(expected, "nl-NL", LETTERS) == expected


@pytest.mark.parametrize(("text", "expected"), [
    ("DE BANK VAN JOHN SLUIT", "DE BANK VAN JOHN SLUIT"), ("DR JANSEN IS ER", "DR JANSEN IS ER"),
    ("IK STA OM 7 UUR OP", "IK STA OM zeven UUR OP"), ("MA EN PA GAAN MEE", "MA EN PA GAAN MEE"),
    ("SSSSSST STIL ZIJN", "SSSSSST STIL ZIJN"), ("GRRRRR IK BEN BOOS", "GRRRRR IK BEN BOOS"),
    ("KSST KOM HIER EENS", "KSST KOM HIER EENS"), ("MIJN ZUS JO KOMT MORGEN", "MIJN ZUS JO KOMT MORGEN"),
    ("DI OPEN VAN 9 TOT 17 UUR", "DI OPEN VAN negen TOT zeventien UUR"), ("MW JANSEN KOMT", "MW JANSEN KOMT"),
    ("NO TIME TO DIE", "NO TIME TO DIE"),
])
def test_the_other_words_of_a_shouted_sentence_stay_as_written(text, expected):
    assert normalize(text, "nl-NL", LETTERS) == expected
    assert normalize(expected, "nl-NL", LETTERS) == expected


def test_a_number_with_many_words_ends_a_shouted_sentence():
    """The known limit of docs/second-pass.md."""
    once = "JOHN PAKT DE eenentwintig procent"
    assert normalize("JOHN PAKT DE 21%", "nl-NL", LETTERS) == once
    assert normalize(once, "nl-NL", LETTERS) == "jee oo haa enn PAKT DE eenentwintig procent"


@pytest.mark.parametrize("text, expected", [
    ("Het is 5 KM lopen.", "Het is vijf kilometer lopen."),
    ("10 KG", "tien kilogram"),
    ("120 KM/H", "honderdtwintig kilometer per uur"),
    ("3 CM en 5 MM", "drie centimeter en vijf millimeter"),
])
def test_a_unit_in_capitals_after_a_number_reads_as_the_unit(text, expected):
    assert normalize(text, "nl-NL") == expected
    assert normalize(text, "nl-NL", LETTERS) == expected


@pytest.mark.parametrize("text", ["HMMM, dat weet ik niet.", "BRRR, wat koud.", "Vincent VAN GOGH schilderde."])
def test_exclamations_and_a_name_in_gh_stay_words(text):
    assert normalize(text, "nl-NL", LETTERS) == text


def test_a_sentence_with_initialisms_between_lowercase_words_is_not_shouted():
    assert normalize("De KLM, NS en VVD", "nl-NL", LETTERS) == "De kaa el em, enn es en vee vee dee"


@pytest.mark.parametrize("make", [
    lambda size: "Neem ¾ liter melk en brood. " * size,
    lambda size: "1" * (8 * size) + " a ½",
    lambda size: "¾" * (8 * size),
    lambda size: "Karel V, " * (2 * size),
])
def test_fractions_and_rulers_take_linear_time(make):
    normalize(make(1), "nl-NL")

    def seconds(size: int) -> float:
        start = time.perf_counter()
        normalize(make(size), "nl-NL")
        return time.perf_counter() - start

    small, large = min(seconds(250) for _ in range(3)), min(seconds(2000) for _ in range(3))
    assert large < 20 * small, (small, large)


def test_a_title_at_the_end_of_a_line_counts_for_the_ruler_on_the_next_line():
    assert normalize("De Duitse keizer\nWillem II vluchtte.", "nl-NL") == "De Duitse keizer\nWillem de Tweede vluchtte."


@pytest.mark.parametrize("unit", ["in 1998 en ", "(1940-1945) ", "1 jan. 1998 ", "van 1500 mensen "],
                         ids=["coordinated years", "ranges", "month abbreviations", "counts"])
def test_years_take_linear_time(unit):
    normalize(unit, "nl-NL")

    def seconds(size: int) -> float:
        start = time.perf_counter()
        normalize(unit * size, "nl-NL")
        return time.perf_counter() - start

    small, large = min(seconds(250) for _ in range(3)), min(seconds(2000) for _ in range(3))
    assert large < 20 * small, (small, large)


@pytest.mark.parametrize("text, first", [
    ("Ajax 1995\n1996-1998", "duizend negenhonderdvijfennegentig\n"), ("Bestuur 2001\n2001-2005: Jan", "tweeduizend één\n")])
def test_a_number_at_the_end_of_a_line_does_not_hide_the_range_on_the_next_line(text, first):
    spoken = normalize(text, "nl-NL")
    assert first in spoken and "tot en met" in spoken
    assert normalize(spoken, "nl-NL") == spoken


@pytest.mark.parametrize("unit", ["10 000 euro ", "Bel 020 123 4567. "], ids=["grouped amounts", "phone numbers"])
def test_digit_groups_parted_by_spaces_take_linear_time(unit):
    money = next(r for r in loader._registry()["nl"].recognizers if r.form is Form.MONEY)
    request = request_for(loader._registry()["nl"])

    def seconds(size: int) -> float:
        text = unit * size
        start = time.perf_counter()
        money.numbers(text, (), request)
        return time.perf_counter() - start

    small, large = min(seconds(250) for _ in range(3)), min(seconds(2000) for _ in range(3))
    assert large < 20 * small, (small, large)


def test_a_call_with_no_params_spells_an_abbreviation_and_own_params_decide_for_themselves():
    assert normalize("Het NCSC en de NAVO.", "nl-NL") == "Het enn cee es cee en de NAVO."
    assert normalize("Het NCSC en de NAVO.", "nl-NL", NormalizationParams()) == "Het NCSC en de NAVO."
    assert effective_params("nl-NL").forms - effective_params("en-GB").forms == {Form.LETTERS}


@pytest.mark.parametrize(("text", "spoken"), [
    ("512 MB en 2 TB", "vijfhonderdtwaalf megabyte en twee terabyte"),
    ("1,5 TB", "één komma vijf terabyte"),
    ("500 KB", "vijfhonderd kilobyte"),
    ("10 000 GB", "tienduizend gigabyte"),
    ("1024 MB geheugen", "duizend vierentwintig megabyte geheugen"),
    ("1017 GB Amsterdam", "duizend zeventien gee bee Amsterdam"),
    ("Postcode 1017 GB", "Postcode duizend zeventien gee bee"),
    ("Mijn postcode is 1017 KM.", "Mijn postcode is duizend zeventien kaa em."),
    ("1500 KM fietsen", "duizend vijfhonderd kilometer fietsen"),
    ("1975 GB IJmuiden", "duizend negenhonderdvijfenzeventig gee bee IJmuiden"),
    ("2514 GB 's-Gravenhage", "tweeduizend vijfhonderdveertien gee bee 's-Gravenhage"),
    ("7031 GB \u2019t Goy", "zevenduizend eenendertig gee bee \u2019t Goy"),
    ("1017 GB  Amsterdam", "duizend zeventien gee bee  Amsterdam"),
    ("1017\u00a0GB Amsterdam", "duizend zeventien\u00a0gee bee Amsterdam"),
    ("Kerkstraat 5, 1017 GB.", "Kerkstraat vijf, duizend zeventien gee bee."),
    ("Van Woustraat 5-7, 1017 GB", "Van Woustraat 5-7, duizend zeventien gee bee"),
    ("Dag 5, 1500 KM gereden", "Dag vijf, duizend vijfhonderd kilometer gereden"),
    ("In 2024 1500 KM gereden.", "In tweeduizend vierentwintig duizend vijfhonderd kilometer gereden."),
    ("Het is over de weg 800 tot 1200 KM.", "Het is over de weg achthonderd tot duizend tweehonderd kilometer."),
    ("iPad 5, 1024 GB", "iPad vijf, duizend vierentwintig gigabyte"),
    ("Windows 11, 2048 MB RAM", "Windows elf, tweeduizend achtenveertig megabyte RAM"),
    ("Postcode:1017 GB", "Postcode:duizend zeventien gee bee"),
    ("De postcode was 1017 GB.", "De postcode was duizend zeventien gee bee."),
    ("postcode (1017 GB)", "postcode (duizend zeventien gee bee)"),
    ("8/16 GB", "acht zestiende gee bee"),
    ("8-16 GB geheugen", "8-16 gee bee geheugen"),
    ("2 x 16 GB geheugen", "twee x zestien gigabyte geheugen"),
    ("500KB", "vijfhonderd kilobyte"),
    ("100 MB/s", "honderd em bee/s"),
])
def test_a_unit_symbol_in_a_postcode_reads_as_letters(text, spoken):
    """CLDR 49 names the units; the letters of a postcode are the letters of `1234 AB Ede` (row nl-386)."""
    assert normalize(text, "nl-NL") == spoken
    assert normalize(spoken, "nl-NL") == spoken
