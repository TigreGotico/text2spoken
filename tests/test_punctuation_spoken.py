"""The option `punctuation` of Italian: with `"spoken"`, a mark that no other reading owns reads as the words of a
speaker who dictates punctuation. The expected texts are written by hand from the rules of the option and the
`punctuation_names` table, not read back from the code. "aperta parentesi", "chiusa parentesi" and "a capo" are design
choices of the table; the other names come from the Treccani entries that `lang/it.py` cites."""
import pytest

from text2spoken import NormalizationParams, effective_params, normalize, supports
from text2spoken.errors import ArgumentTypeError
from text2spoken.params import FrozenMap, freeze

ON = NormalizationParams(punctuation="spoken")
OVERRIDE = NormalizationParams(punctuation="spoken", punctuation_names=freeze(
    {"it": {"(": "apri parentesi", ")": "chiudi parentesi", "\n": "nuova riga"}}))

# (written, default reading, reading with the option on)
EXAMPLES = [
    ("Lavoro finito in fretta. Nessun errore (vedi sopra).",
     "Lavoro finito in fretta. Nessun errore (vedi sopra).",
     "Lavoro finito in fretta punto Nessun errore aperta parentesi vedi sopra chiusa parentesi punto"),
    ("Diametro: 3,5 cm, invariato.\nConsegna tra 6 mesi.",
     "Diametro: tre virgola cinque centimetri, invariato.\nConsegna tra sei mesi.",
     "Diametro due punti tre virgola cinque centimetri virgola invariato punto a capo Consegna tra sei mesi punto"),
    ("Come stai? Bene!", "Come stai? Bene!", "Come stai punto interrogativo Bene punto esclamativo"),
    ("Il dott. Rossi arriva alle 15.30; poi parte.", "Il dottor Rossi arriva alle quindici e trenta; poi parte.",
     "Il dottor Rossi arriva alle quindici e trenta punto e virgola poi parte punto"),
    ("e/o", "e/o", "e barra o"),
    ("Sì - disse - va bene.", "Sì - disse - va bene.", "Sì trattino disse trattino va bene punto"),
    ("Sì – disse — va bene", "Sì – disse — va bene", "Sì trattino disse trattino va bene"),
    ("Aspetta... forse.", "Aspetta... forse.", "Aspetta puntini di sospensione forse punto"),
    ("Aspetta… forse", "Aspetta… forse", "Aspetta puntini di sospensione forse"),
    ("Aspetta.... forse", "Aspetta.... forse", "Aspetta puntini di sospensione punto forse"),
    ("Ok?!", "Ok?!", "Ok punto interrogativo punto esclamativo"),
]

# The same marks as other readings own them: the option leaves each of them to its reading.
STAYS = [
    ("3,5", "tre virgola cinque"),
    ("1.200", "milleduecento"),
    ("1.200,5", "milleduecento virgola cinque"),
    ("Il dott. Rossi", "Il dottor Rossi"),
    ("S.p.A.", "S.p.A."),
    ("Mario R. Rossi", "Mario R. Rossi"),
    ("vedi art. 5", "vedi articolo cinque"),
    ("vedi n. 3", "vedi numero tre"),
    ("a pag. 12", "a pagina dodici"),
    ("alle 15.30", "alle quindici e trenta"),
    ("il 12/03/2024", "il dodici marzo duemilaventiquattro"),
    ("l'8.4.2026", "l'otto aprile duemilaventisei"),
    ("1/2 litro", "mezzo litro"),
    ("L4-L5", "L4-L5"),
    ("2-3", "due tre"),
    ("05-10", "05-10"),
    ("italo-americano", "italo-americano"),
    ("l'altro", "l'altro"),
    ("scrivi a a.b@c.it", "scrivi a a.b@c.it"),
    ("vai su www.esempio.it/a-b", "vai su www.esempio.it/a-b"),
    ("120 km/h", "centoventi chilometri orari"),
    ("km/h", "km/h"),
    ("mm. 5", "millimetri cinque"),
    ("il 50%", "il cinquanta per cento"),
    ("16:9", "16:9"),
    ("«ciao»", "«ciao»"),
]


@pytest.mark.parametrize(("written", "default", "spoken"), EXAMPLES)
def test_examples(written, default, spoken):
    assert normalize(written, "it-IT") == default
    assert normalize(written, "it-IT", NormalizationParams(punctuation="written")) == default
    assert normalize(written, "it-IT", ON) == spoken


@pytest.mark.parametrize(("written", "reading"), STAYS)
def test_a_mark_that_another_reading_owns_stays(written, reading):
    assert normalize(written, "it-IT") == reading
    assert normalize(written, "it-IT", ON) == reading


# (written, reading with the option on): a stop or a comma after a reading of another form is punctuation
MIXED = [
    ("pesa 3,5 kg, non 4.", "pesa tre virgola cinque chilogrammi virgola non quattro punto"),
    ("Vedi art. 5, n. 3, pag. 12 ecc.", "Vedi articolo cinque virgola numero tre virgola pagina dodici eccetera punto"),
    ("Visita il 12/03/2024. Alle 15.30: controllo.",
     "Visita il dodici marzo duemilaventiquattro punto Alle quindici e trenta due punti controllo punto"),
    ("scrivi a a.b@c.it.", "scrivi a a.b@c.it punto"),
    ("(www.esempio.it/a-b)", "aperta parentesi www.esempio.it/a-b chiusa parentesi"),
    ("va a 50 km/h.", "va a cinquanta chilometri orari punto"),
    ("«ciao», disse.", "«ciao» virgola disse punto"),
    ("e / o", "e barra o"),
    ("e così via ecc.", "e così via eccetera punto"),
    ("tel. fisso", "tel punto fisso"),
    ("Il dott. Rossi, tel. 02 123456, arriva",
     "Il dottor Rossi virgola tel punto zero due uno due tre quattro cinque sei virgola arriva"),
    ("nessuna novità oggi. non piove più.",
     "nessuna novità oggi punto non piove più punto"),
    ("pane fresco. latte nel frigo. uova in casa.",
     "pane fresco punto latte nel frigo punto uova in casa punto"),
    ("consegna tra 6 mesi. regolare il resto.", "consegna tra sei mesi punto regolare il resto punto"),
    ("diametro di 5 mm. non altre misure.", "diametro di cinque millimetri punto non altre misure punto"),
    ("diametro di 5 mm.\nPoi", "diametro di cinque millimetri punto a capo Poi"),
    ("Nessuna novità oggi. Non piove.", "Nessuna novità oggi punto Non piove punto"),
    ("vd. sopra", "vd. sopra"),
    ("pp. 3 e sg. dopo", "pp. tre e sg. dopo"),
    ("a dx. e a sx. regolare.", "a dx. e a sx. regolare punto"),
    ("L5-S1.\n\nNon", "L5-S1 punto a capo Non"),
    ("vedi l4. poi", "vedi l4 punto poi"),
    ("spessore mm. 5", "spessore millimetri cinque"),
    ("pag. 3 e n. 5, art. 12", "pagina tre e numero cinque virgola articolo dodici"),
    ("Fine. 3 errori", "Fine punto tre errori"),
    ("Ok. Poi", "Ok punto Poi"),
    ("frutta, verdura, ecc.", "frutta virgola verdura virgola eccetera punto"),
    ("ecc. Poi basta.", "Eccetera punto Poi basta punto"),
    ("frutta ecc.\nPoi", "frutta eccetera punto a capo Poi"),
    ("ecc. e altro", "Eccetera e altro"),
    ("a) primo; b) secondo", "a chiusa parentesi primo punto e virgola b chiusa parentesi secondo"),
    ("Vitamina C.", "Vitamina C."),
    ("Guasto nel tratto L5-S1.\nNon altri guasti.", "Guasto nel tratto L5-S1 punto a capo Non altri guasti punto"),
    ("vedi L4.", "vedi L4 punto"),
    ("Vitamina B12. Poi basta.", "Vitamina B12 punto Poi basta punto"),
    ("Mario R. Rossi", "Mario R. Rossi"),
    ("5/10 e a/b", "5/10 e a barra b"),
]


@pytest.mark.parametrize(("written", "spoken"), MIXED)
def test_a_mark_next_to_another_reading_reads(written, spoken):
    assert normalize(written, "it-IT", ON) == spoken


# (written, reading with the option on): a run of line breaks that only spaces part reads "a capo" once, and the other white space stays
LAYOUT = [
    ("Fine.\n", "Fine punto a capo"),
    ("uno\n\ndue", "uno a capo due"),
    ("uno\n\n\ndue", "uno a capo due"),
    ("uno\r\n\r\ndue", "uno a capo due"),
    ("uno\n \t\n\ndue", "uno a capo due"),
    ("uno\n x \ndue", "uno a capo x a capo due"),
    ("A.\n\nB.", "A punto a capo B punto"),
    ("A.\n \nB.", "A punto a capo B punto"),
    ("uno\r\ndue", "uno a capo due"),
    ("uno  \n  due", "uno a capo due"),
    ("\nuno", "a capo uno"),
    ("  (uno)  ", "  aperta parentesi uno chiusa parentesi  "),
    ("Fine. ", "Fine punto "),
    ("uno,due", "uno virgola due"),
    ("(5)", "aperta parentesi cinque chiusa parentesi"),
    ("[[ (x). ]] (y)", "[[ (x). ]] aperta parentesi y chiusa parentesi"),
    ("", ""),
]


@pytest.mark.parametrize(("written", "spoken"), LAYOUT)
def test_layout(written, spoken):
    assert normalize(written, "it-IT", ON) == spoken


def test_no_mark_that_the_table_names_is_left_in_a_reading():
    spoken = normalize("Ah! (Sì, certo; poi: ok?) - vero... / dopo.\nFine", "it-IT", ON)
    assert spoken == ("Ah punto esclamativo aperta parentesi Sì virgola certo punto e virgola poi due punti ok punto "
                      "interrogativo chiusa parentesi trattino vero puntini di sospensione / dopo punto a capo Fine")
    assert "  " not in spoken


def test_the_override_replaces_the_words_of_a_mark_for_one_call():
    first = "Lavoro finito in fretta. Nessun errore (vedi sopra)."
    second = "Diametro: 3,5 cm, invariato.\nConsegna tra 6 mesi."
    assert normalize(first, "it-IT", OVERRIDE) == \
        "Lavoro finito in fretta punto Nessun errore apri parentesi vedi sopra chiudi parentesi punto"
    assert normalize(second, "it-IT", OVERRIDE) == \
        "Diametro due punti tre virgola cinque centimetri virgola invariato punto nuova riga Consegna tra sei mesi punto"
    assert normalize(first, "it-IT", ON) == \
        "Lavoro finito in fretta punto Nessun errore aperta parentesi vedi sopra chiusa parentesi punto"


def test_the_override_reaches_a_mark_that_the_table_lacks_and_by_full_tag():
    params = NormalizationParams(punctuation="spoken", punctuation_names=freeze(
        {"it": {"«": "apri virgolette", "»": "chiudi virgolette", ".": "punto"}, "it-IT": {".": "fine"}}))
    assert normalize("«Ciao».", "it-IT", params) == "apri virgolette Ciao chiudi virgolette fine"
    assert normalize("«Ciao».", "it-IT", ON) == "«Ciao» punto"


def test_the_override_does_nothing_with_the_option_off():
    params = NormalizationParams(punctuation_names=OVERRIDE.punctuation_names)
    assert normalize("Sì (ok).", "it-IT", params) == "Sì (ok)."


def test_the_option_works_with_the_other_reading_options_and_the_lexicon():
    params = NormalizationParams(leading_zeros="digits", numeric_date="numbers", letter_code="names",
                                 decimal_fraction="number", punctuation="spoken",
                                 lexicon=freeze({"it": {"ACME": "acme"}}))
    text = "Il 08/04/2026, linea L4 (0,125 cm), sala 06: vedi ACME."
    assert normalize(text, "it-IT", params) == (
        "Il otto zero quattro duemilaventisei virgola linea elle quattro aperta parentesi zero virgola "
        "centoventicinque centimetri chiusa parentesi virgola sala zero sei due punti vedi acme punto")
    assert normalize(text, "it-IT", NormalizationParams(
        **{**vars(params), "punctuation": "written"})) == (
        "Il otto zero quattro duemilaventisei, linea elle quattro (zero virgola centoventicinque centimetri), "
        "sala zero sei: vedi acme.")


def test_the_option_is_declared_for_italian_only():
    assert supports("it-IT").options["punctuation"] == frozenset({"written", "spoken"})
    assert effective_params("it-IT").punctuation == "written"
    for tag in ("en-US", "fr-FR", "pt-PT", "de-DE"):
        assert "punctuation" in supports(tag).not_applicable


@pytest.mark.parametrize("tag", ["en-US", "fr-FR", "pt-PT", "de-DE", "es-ES"])
def test_a_language_with_no_table_ignores_the_option(tag):
    text = "Ciao, (x). e/o"
    assert normalize(text, tag, ON) == normalize(text, tag)
    assert normalize(text, tag, OVERRIDE) == normalize(text, tag)


def test_the_params_check_the_override():
    with pytest.raises(ArgumentTypeError):
        NormalizationParams(punctuation_names={"it": {"(": "apri"}})
    with pytest.raises(ArgumentTypeError):
        NormalizationParams(punctuation_names=freeze({"it": {"(": ""}}))
    with pytest.raises(ArgumentTypeError):
        NormalizationParams(punctuation_names=freeze({"it": {"": "x"}}))
    assert isinstance(OVERRIDE.punctuation_names, FrozenMap)


def test_the_stop_of_an_abbreviation_at_the_end_of_a_sentence_reads_only_with_the_option():
    assert normalize("frutta, verdura, ecc.", "it-IT") == "frutta, verdura, eccetera."
    assert normalize("frutta, verdura, ecc.", "it-IT", NormalizationParams(punctuation="written")) == \
        "frutta, verdura, eccetera."


def test_a_sentence_that_ends_in_a_code_reads_its_stop_with_the_letter_code_option():
    params = NormalizationParams(punctuation="spoken", letter_code="letters")
    assert normalize("tratto L5-S1.", "it-IT", params) == "tratto l cinque s uno punto"
    assert normalize("Guasto nel tratto L5-S1.\nNon altri guasti.", "it-IT", params) == \
        "Guasto nel tratto l cinque s uno punto a capo Non altri guasti punto"


# (written, reading with leading_zeros="digits" and punctuation="spoken"): the two options leave each other's text alone
LEADING_ZEROS = [
    ("05/07", "cinque settimi"),
    ("alle 05.07", "alle cinque e sette"),
    ("05:07", "05:07"),
    ("il 05/07", "il 05/07"),
    ("05.07.2026", "cinque luglio duemilaventisei"),
    ("05-07", "05-07"),
]


@pytest.mark.parametrize(("written", "spoken"), LEADING_ZEROS)
def test_the_option_leaves_a_text_with_leading_zeros_as_the_other_option_reads_it(written, spoken):
    both = NormalizationParams(leading_zeros="digits", punctuation="spoken")
    assert normalize(written, "it-IT", both) == spoken
    assert normalize(written, "it-IT", NormalizationParams(leading_zeros="digits")) == spoken
