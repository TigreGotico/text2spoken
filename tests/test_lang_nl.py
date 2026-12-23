"""Dutch readings outside the sentence rows: text with a line break or a tab, which a row of tests/data/nl.tsv
cannot hold."""
import pytest

from text2spoken import Form, NormalizationParams, SayAs, normalize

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
    ("I", "ie"), ("J", "jee"), ("K", "kaa"), ("L", "el"), ("M", "em"), ("N", "en"), ("O", "oo"), ("P", "pee"),
    ("Q", "kuu"), ("R", "er"), ("S", "es"), ("T", "tee"), ("U", "uu"), ("V", "vee"), ("W", "wee"), ("X", "iks"),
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
    ("DE TREIN VAN DE NS RIJDT NIET", "de TREIN VAN de en es RIJDT NIET"),
    ("HIJ HEEFT ZELFS GEZEGD WAAR HIJ THUIS WOONT", "HIJ HEEFT ZELFS GEZEGD WAAR HIJ THUIS WOONT"),
    ("WORDT VRIENDSCHAP FANTASTISCH", "WORDT VRIENDSCHAP FANTASTISCH"),
    ("OK", "OK"),
    ("ok dan", "ok dan"),
    ("de EHBO", "de ee haa bee oo"),
    ("de ICT", "de ie cee tee"),
    ("de AOW", "de aa oo wee"),
    ("de URL", "de uu er el"),
    ("het ISS", "het ie es es"),
    ("het NAP", "het en aa pee"),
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
    written. Design 4.6: with a spelled run in a clause in capitals, a short word of the clause is written in
    lower case."""
    assert normalize(text, "nl-NL", LETTERS) == expected


def test_the_default_params_keep_initialisms():
    text = "De btw, de tv en de NS."
    assert normalize(text, "nl-NL") == text


@pytest.mark.parametrize("text", [
    "NA DE OORLOG", "GA AL AF", "HA PA EN MA", "HÉ, kom.", "Aan het IJ.", "De IJ-tunnel.", "Mevrouw Cao belt.",
    "info@NOS.nl", "Zie https://www.site.nl/PDF", "Open rapport.PDF", "Johannes XXIII",
    "Zie hoofdstuk XXIV.", "OOGST KORPS SFEER SJAAL HOOGST", "VONDST TRIOMF ERWTEN WERELDS", "QUIZ CLUBS SNACKS FILMS",
    "CURAÇAO, ESPAÑA en FRANÇOIS",
])
def test_words_headings_addresses_and_numerals_stay_as_written(text):
    """Wiktionary gives IJ /ɛi/. Taaladvies.net, "Romeinse cijfers", reads a numeral after a name as an ordinal, which
    the file cannot write."""
    assert normalize(text, "nl-NL", LETTERS) == text


@pytest.mark.parametrize(("text", "expected"), [
    ("Ik zag de AF.", "Ik zag de aa ef."),
    ("SOS", "es oo es"),
    ("De AED, de SUV en de UWV.", "De aa ee dee, de es uu vee en de uu wee vee."),
    ("De IMF, de WOZ en de OVSE.", "De ie em ef, de wee oo zet en de oo vee es ee."),
    ("Tv kijken. Cd kopen!\nDvd erbij.", "tee vee kijken. cee dee kopen!\ndee vee dee erbij."),
    ("CD, CV, MC en XL", "cee dee, cee vee, em cee en iks el"),
    ("Dr. Cao belt.", "Doctor Cao belt."),
])
def test_initialisms_read_letter_by_letter(text, expected):
    """Wiktionary: SOS /ˌɛsoˈɛs/, aed /ˌaʔeˈde/, WOZ-waarde /ˌweʔoˈzɛtwardə/, UWV /yweˈve/, OVSE /ˌoveʔɛsˈe/, IMF
    "initiaalwoord". Team Taaladvies, "Spelling van initiaalwoorden", lists SUV."""
    assert normalize(text, "nl-NL", LETTERS) == expected
