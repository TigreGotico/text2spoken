"""Italian: the sourced abbreviations of books, contracts and letters, and the glued dimension pair. The expected
texts are written by hand from the readings of the sources, not read back from the code."""
import pytest

from text2spoken import NormalizationParams, normalize

SPOKEN = NormalizationParams(punctuation="spoken")
ALL = NormalizationParams(leading_zeros="digits", numeric_date="numbers", decimal_fraction="number",
                          punctuation="spoken")

READS = [
    ("Leggi il vol. 2 della raccolta.", "Leggi il volume due della raccolta."),
    ("Ho letto i voll. 2 e 3.", "Ho letto i volumi due e tre."),
    ("Leggi il vol. IV con calma.", "Leggi il volume quarto con calma."),
    ("Vedi l'art. IV del contratto.", "Vedi l'articolo quarto del contratto."),
    ("Leggi gli artt. 5 e 7 del contratto.", "Leggi gli articoli cinque e sette del contratto."),
    ("Vedi la tab. 3 qui sotto.", "Vedi la tabella tre qui sotto."),
    ("Vedi le tabb. 3 e 4.", "Vedi le tabelle tre e quattro."),
    ("Vedi pag. XII del libro.", "Vedi pagina XII del libro."),
    ("Vedi le pagg. 12 e 14.", "Vedi le pagine dodici e quattordici."),
    ("Compra frutta, p. es. mele.", "Compra frutta, per esempio mele."),
    ("Compra frutta, p.es. mele e pere.", "Compra frutta, per esempio mele e pere."),
    ("Ho letto il testo e cfr. il capitolo 3.", "Ho letto il testo e confronta il capitolo tre."),
    ("Scrivo ai sigg. Rossi e Bianchi.", "Scrivo ai signori Rossi e Bianchi."),
    ("Ti ho scritto il 3 u.s. per la consegna.", "Ti ho scritto il tre ultimo scorso per la consegna."),
    ("Ci vediamo il 10 p.v. alle otto.", "Ci vediamo il dieci prossimo venturo alle otto."),
    ("Il pagamento arriva il 5 c.m. senza ritardi.", "Il pagamento arriva il cinque corrente mese senza ritardi."),
    ("Passo da voi a maggio p.v. per un saluto.", "Passo da voi a maggio prossimo venturo per un saluto."),
    ("Opera stampata s.d. in Italia.", "Opera stampata senza data in Italia."),
    ("Vedi N.B. il prezzo include la spedizione.", "Vedi nota bene il prezzo include la spedizione."),
    ("Guarda fig. 3 con attenzione.", "Guarda figura tre con attenzione."),
    ("Vedi fig. IV qui.", "Vedi figura IV qui."),
    ("Guarda FIG. 3 con attenzione.", "Guarda figura tre con attenzione."),
    ("Guarda le figg. 3 e 4.", "Guarda le figure tre e quattro."),
    ("Leggi il cap. IV con calma.", "Leggi il capitolo quarto con calma."),
    ("Leggi il cap. 3 con calma.", "Leggi il capitolo tre con calma."),
    ("Leggi i capp. 3 e 4.", "Leggi i capitoli tre e quattro."),
    ("Ci sono ca. 30 pagine.", "Ci sono circa trenta pagine."),
    ("Compra frutta, ad es. mele.", "Compra frutta, ad esempio mele."),
    ("Usa un verbo, per es. andare.", "Usa un verbo, per esempio andare."),
    ("Vedi es.: la mela rossa.", "Vedi esempio: la mela rossa."),
    ("Ho la 3ª ed. rivista.", "Ho la terza edizione rivista."),
    ("Ho l'ed. 2015 del libro.", "Ho l'edizione duemilaquindici del libro."),
    ("Leggi il par. 2 con calma.", "Leggi il paragrafo due con calma."),
    ("Leggi i parr. 2 e 3.", "Leggi i paragrafi due e tre."),
    ("Abito in via Roma n. 5.", "Abito in via Roma numero cinque."),
    ("Leggi i nn. 5 e 6.", "Leggi i numeri cinque e sei."),
    ("Vedi l'all. 2 della lettera.", "Vedi l'allegato due della lettera."),
]
CAPITALS = [
    ("Fig. 3 mostra il grafico.", "Figura tre mostra il grafico."),
    ("FIG. 3 mostra il grafico.", "Figura tre mostra il grafico."),
    ("Cap. IV inizia qui.", "Capitolo quarto inizia qui."),
    ("N.B. il prezzo include la spedizione.", "Nota bene il prezzo include la spedizione."),
    ("Cfr. il capitolo 3.", "Confronta il capitolo tre."),
    ("Art. 5 della legge.", "Articolo cinque della legge."),
]
STAYS = [
    "Il cap. Bianchi comanda la nave.",
    "Il cap. M. Rossi comanda.",
    "N. Rossi arriva presto.",
    "Una mela, es. questa.",
    "Ecco un es.",
    "La ed. nuova è pronta.",
    "La fig. rossa è bella.",
    "La tab. è rotta.",
    "Il par. è lungo.",
    "Il testo all. è breve.",
    "La u.s. è qui.",
    "Ci vediamo p.v. presto.",
]
SENTENCE_END = [
    ("Il libro è senza luogo, s.d. Poi arriva.", "Il libro è senza luogo, senza data. Poi arriva.",
     "Il libro è senza luogo virgola senza data punto Poi arriva punto"),
    ("Ricevuta la lettera del 3 u.s.", "Ricevuta la lettera del tre ultimo scorso.",
     "Ricevuta la lettera del tre ultimo scorso punto"),
    ("Edizione riveduta, 3ª ed.", "Edizione riveduta, terza edizione.", "Edizione riveduta virgola terza edizione punto"),
]
DIMENSIONS = [
    ("Ho stampato una foto 10x15.", "Ho stampato una foto dieci per quindici."),
    ("La scatola è 10x15x20.", "La scatola è dieci per quindici per venti."),
    ("Ho una foto 10×15 sul tavolo.", "Ho una foto dieci per quindici sul tavolo."),
    ("Compro una 4x4 rossa.", "Compro una quattro per quattro rossa."),
    ("Servono piastrelle 20x20 e 30x30.", "Servono piastrelle venti per venti e trenta per trenta."),
    ("Ho stampato una foto (10x15).", "Ho stampato una foto (dieci per quindici)."),
]
DIMENSIONS_STAY = ["Il codice a3x2 resta.", "Il file 1920x1080p resta.", "Il valore 3x2b resta.", "Il valore 0x1F resta.",
                   "Il valore 0x10 resta.", "Il valore è x2.", "Il fattore è 2x.", "Il valore è 3,5x2.",
                   "Il valore è 3x2,5.", "Il valore è 3.5x2.", "Il tubo 10-15x20 resta.", "Il valore x10x15 resta.",
                   "Il valore 10x15x resta.", "Il valore 007x3 resta."]


@pytest.mark.parametrize(("text", "expected"), [*READS, *CAPITALS])
def test_abbreviation_reads_where_its_guard_holds(text, expected):
    assert normalize(text, "it-IT") == expected


SPOKEN_READS = [
    ("vedi fig. 3", "vedi figura tre"),
    ("il vol. 2 è lungo", "il volume due è lungo"),
    ("Vedi pag. XII del libro.", "Vedi pagina XII del libro punto"),
    ("Frutta, p.es. mele.", "Frutta virgola per esempio mele punto"),
    ("ad es. le mele", "ad esempio le mele"),
    ("Ci sono ca. 30 pagine.", "Ci sono circa trenta pagine punto"),
    ("Fig. 3 mostra il grafico.", "Figura tre mostra il grafico punto"),
    ("Passo a maggio p.v. per un saluto.", "Passo a maggio prossimo venturo per un saluto punto"),
    ("Scrivo ai sigg. Rossi e Bianchi.", "Scrivo ai signori Rossi e Bianchi punto"),
    ("Abito in via Roma n. 5.", "Abito in via Roma numero cinque punto"),
]
SPOKEN_STAYS = [
    ("Ho 3 U.S. dollari.", "Ho tre U.S. dollari punto"),
    ("la fig. rossa", "la fig punto rossa"),
    ("Una mela, es. questa.", "Una mela virgola es punto questa punto"),
    ("Il cap. Bianchi comanda.", "Il cap punto Bianchi comanda punto"),
]


@pytest.mark.parametrize(("text", "expected"), [*SPOKEN_READS, *SPOKEN_STAYS])
def test_abbreviation_under_spoken_punctuation(text, expected):
    assert normalize(text, "it-IT", SPOKEN) == expected


@pytest.mark.parametrize("text", STAYS)
def test_abbreviation_stays_where_its_guard_fails(text):
    assert normalize(text, "it-IT") == text


@pytest.mark.parametrize(("text", "expected", "spoken"), SENTENCE_END)
def test_sentence_end_keeps_the_stop(text, expected, spoken):
    assert normalize(text, "it-IT") == expected
    assert normalize(text, "it-IT", SPOKEN) == spoken


@pytest.mark.parametrize(("text", "expected"), DIMENSIONS)
def test_glued_dimension_pair_reads_per(text, expected):
    assert normalize(text, "it-IT") == expected


def test_glued_dimension_pair_under_all_options():
    assert normalize("Ho stampato una foto (10x15).", "it-IT", ALL) == "Ho stampato una foto aperta parentesi dieci per quindici chiusa parentesi punto"
    assert normalize("Il valore è 3.5x2.", "it-IT", ALL) == "Il valore è 3.5x2 punto"


@pytest.mark.parametrize("text", DIMENSIONS_STAY)
def test_glued_dimension_pair_stays_as_written(text):
    assert normalize(text, "it-IT") == text


def test_letter_code_names_leaves_the_pair_alone():
    names = NormalizationParams(letter_code="names")
    assert normalize("Ho una foto 10x15.", "it-IT", names) == "Ho una foto dieci per quindici."
    assert normalize("Il tubo 3x2 cm resta.", "it-IT", names) == normalize("Il tubo 3x2 cm resta.", "it-IT")


@pytest.mark.parametrize("tag", ["it-CH", "it-SM"])
def test_other_varieties_read_the_same(tag):
    assert normalize("Leggi il vol. 2 della raccolta.", tag) == "Leggi il volume due della raccolta."
    assert normalize("Ho stampato una foto 10x15.", tag) == "Ho stampato una foto dieci per quindici."


def test_two_capital_initials_of_a_name_stay():
    assert normalize("Parla S.D. Bianchi.", "it-IT") == "Parla S.D. Bianchi."
