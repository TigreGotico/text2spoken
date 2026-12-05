"""Italian: it-IT, the default variety, it-CH and it-SM.

Cardinals, ordinals and fractions come from the numtag writer. Its forms agree with the Enciclopedia
dell'Italiano Treccani, "numerali", Pronuncia e grafia. A compound in uno keeps its full form, as "ventuno", "centouno"
and "ventunomila", and the same section allows both forms before a noun: "Nei composti (ventuno, trentuno, ecc.)
accompagnati da un nome, questo è invariabile se il numerale segue il nome, ma può essere apocopato se il numerale
precede il nome". 108 reads "centootto": "con cento seguito da una decina o da un'unità, l'elisione è poco comune con
uno, otto e undici [...] (29) centootto [raramente centotto]". 1003 reads "milletré": "I composti di tre vanno
accentati". CLDR RBNF `it` writes "centotto" and "milletre" for these numbers. The Accademia della Crusca,
consulenza 1077, agrees: "108: centootto, meno bene centotto", and "21.000: ventunomila o ventunmila: entrambe le forme
vanno bene".

Of the cardinals, only uno changes with the noun (Treccani, "numerali", Cardinali: "In italiano sono invariabili, a
eccezione di uno, che varia secondo il genere [...] e che al femminile assume la forma una"). Without a noun, 1 reads
"uno" (Vocabolario Treccani, "uno", 1: "il numero uno, a pagina uno"), or "una" when the caller gives `default_gender`
feminine. Before a noun, uno takes the form of the indefinite article ("numerali": "Il numerale cardinale uno subisce
apocope là dove la subirebbe l'articolo indeterminativo"). Before a masculine noun the article is un, unless the noun
takes lo (Vocabolario Treccani, "uno": "l'uso della quale è regolato dalle stesse norme che regolano l'uso dell'art.
determ. masch. sing. il, rispetto alla sua variante lo: un uomo, un osso, un cane, uno scolaro, uno zoccolo"). The
Vocabolario Treccani, "articolo", gives where lo stands, and un and uno "si usano rispettivamente negli stessi casi di
il e di lo": "b) davanti alle consonanti gl(i), gn, sc(i), z [...] c) davanti ai gruppi consonantici s + cons., ps-,
pn-, x". `lo_onsets` lists these onsets, and an s before a consonant takes uno too, so `1 zaino` reads "uno zaino" and
`1 studente` "uno studente". Before a feminine noun the article is una, "che davanti a vocale di regola si elide (una
casa, una spazzola, un'isola, un'amica)", but not before a semiconsonant: "in tutti i casi una per il femm. (una iena,
una uosa)" (the same entry). The Accademia della Crusca, consulenza 82, gives the same rule: "si avrà un'aiola,
un'eresia, un'ora, un'isola, un'udienza". So `1 ora` reads "un'ora".

The gender of a noun comes from the noun list `data/wiktionary/it_noun_genders.json`, which
`scripts/extract_noun_genders.py` makes from the categories "Italian masculine nouns" and "Italian feminine nouns" of
the English Wiktionary. The Italian Wiktionary has no category for the gender of a noun. A word of both categories, as
"cantante", is in the list with no gender. So `1 anno` reads "un anno", `1 gatta` "una gatta" and `1 uomo` "un uomo". A
scale word is a masculine noun (Vocabolario Treccani, "milione": "s. m."; "un m. di sterline"). A unit name of CLDR that
the list leaves out, such as "metro", takes its CLDR gender. The list comes first: CLDR gives "miglio" the feminine of
its plural, and the Vocabolario Treccani, "miglio", gives "s. m. [...] (pl. le mìglia)", so `1 miglio` reads "un
miglio". A month name after a number writes a date, as in `1 maggio`. A noun of the list that is also a function word is
a noun after 1, as in `1 via di fuga`: "una via di fuga" (Vocabolario Treccani, "via": "aprirsi una v. nella foresta").
The words of `partitive_words`, `score_words` and `kept_links` come first, so `1 di loro` reads "uno di loro".

1 before another lowercase word reads by what that word is. Before a word of `partitive_words` it is the pronoun
(Vocabolario Treccani, "uno": "in costruzioni partitive: uno di loro e una di voi"; "si alzò uno dei presenti"), so `1
di loro` reads "uno di loro" and `1 delle città` "una delle città". Before or after a preposition of `score_words` ("a",
"su", "contro") it is a score, a ratio or a pronoun, read as the bare number (Vocabolario Treccani, "vincere": "v. per
quattro a due"; "contro": "scommettere dieci c. uno"): `1 a 0` reads "uno a zero", `2 a 1` "due a uno" and `1 contro 3`
"uno contro tre". A preposition takes no article, so 1 before it is no article. Before another word it takes the
masculine article form, as in `1 altro libro`: "un altro libro". Before "e" or "o" (`kept_links`) it stays as written,
because its noun comes later, as in `tra 1 e 2 ore`. A number right after a label noun is a label, and reads the bare
"uno" (Vocabolario Treccani, "uno": "il numero uno, a pagina uno"; "numero": "il n. 5, il n. 11"). A label noun is a
noun of `label_nouns`, a noun of the list after a determiner of `label_determiners`, elided forms included, as in `il
binario 1` and `l'articolo 1`, or an abbreviation of `label_abbreviations`, as in `art. 1`. The clitic in `C'era 1 sola
persona` is no determiner. A noun of the list with no determiner may be a participle or a verb, as "visto" in `Ho visto
1 film`, so it is no label. A noun of the list with a capital inside a sentence starts a name, as `Formula` in `il
mondiale di Formula 1`, and is a label noun. After a label noun other than an abbreviation or a noun of `label_nouns`,
the number counts the next word when that word is a CLDR unit name or a noun of `label_counted_nouns`: `la gara 1 anno
fa` reads "la gara un anno fa", `Marco 1 settimana fa` "Marco una settimana fa" and `il film 1 volta` "il film una
volta". Before any other word it stays a label, because the word may be a verb that is also a noun: `il binario 1 porta
a Roma` reads "il binario uno porta a Roma". A unit name that is also a function word, as "ora" ("now") and
"secondo" ("according to"), is counted too, as in `il percorso 1 ora circa`: "il percorso un'ora circa". Only a verb
of `adverb_verbs` right after it makes it the adverb, and 1 stays a label: `il binario 1 ora è chiuso` reads "il
binario uno ora è chiuso". The list holds forms of essere (Vocabolario Treccani, "essere": "pres. sóno, sèi, è,
siamo") and "fa parte" ("parte": "Far parte di qualche cosa", "essere uno dei componenti"), so `la linea 1 ora fa
parte della rete` reads "uno ora", and `il cane 1 ora fa` "un'ora fa". "secondo" before an article or a capital is the
preposition ("secondo", prep.: "agire s. la legge"), as in `il livello 1 secondo la scala`, and 1 stays a label.
1 before a word with a capital, as a name or a unit symbol that the file does not list, takes the masculine article
form "un", unless a label noun comes before it: `con 1 Airbus` reads "con un Airbus", and `fino a 1 Gbps` "fino a un
Gbps".

A scale word before a noun takes "di" (Treccani, "numerali", Cardinali: milione, miliardo "devono essere [...] seguiti –
qualora precedano un altro nome – dalla preposizione di"; Vocabolario Treccani, "milione": "un m. di volte", "un m. di
amici"), also when it comes from digits: `1.000.000 €` reads "un milione di euro" and `3.000.000 km` "tre milioni di
chilometri". The word after the scale word takes "di" when it is a noun of the list of either gender or of both, or the
regular plural of one: `2.000.000 abitanti` reads "due milioni di abitanti". A function word takes no "di": `2.000.000
adesso` reads "due milioni adesso". `function_words` holds the words of the Wiktionary categories of prepositions,
conjunctions, adverbs, pronouns, determiners and articles. Before any other word the number stays as written: a word
that is a noun and a function word, as "ieri" and "specie", a verb, as in `I 2.000.000 erano`, and a noun that the list
does not hold, as in `10.000.000 follower`. `scale_words` holds the scale nouns of numtag.

A decimal reads the CLDR RBNF `it` rule `x.x: ←← virgola →→` of `spellout-numbering`: the whole part, "virgola", then
each digit of the decimal part, so `3,14` reads "tre virgola uno quattro" and the zero of `2,50` stays. The minus sign
reads "meno" (RBNF `-x: meno →→`; Vocabolario Treccani, "meno": "il termometro segna m. quattro (-4)"), and the plus
sign "più" ("più": "stamattina il termometro segna appena più tre (+ 3)").

An ordinal is written with "il piccolo segno esponenziale ‹º› per il genere maschile o ‹ª› per il genere femminile"
("numerali", Pronuncia e grafia), as the CLDR RBNF `it` rules `digits-ordinal-masculine` and `digits-ordinal-feminine`
write it. The Vocabolario Treccani, "ordinale", gives the rule of the ordinals after decimo: they "si formano dal tema
del corrispondente cardinale ital. con l'aggiunta della terminazione -èsimo: così undicesimo, [...] ventitreesimo, [...]
centunesimo, [...] millesimo, duemillesimo, [...] diecimillesimo". So 108 reads "centoottesimo", from "centootto", and
180 "centottantesimo". The same entry gives the separate form for the ordinals "per i quali l'altro tipo sarebbe sentito
come poco eufonico: centesimo decimo, millesimo primo, millesimo secondo, millesimo decimo, millesimo undecimo o
undicesimo, ecc. (in questi casi la grafia staccata è preferita)". numtag writes the separate forms for
this group: "centesimo decimo" for 110, "duecentesimo decimo" for 210, "trecentesima decima" in the feminine, "millesimo
primo" for 1001 and "millesimo undicesimo" for 1011. Outside the group it writes one word, as "duemiladecimo" for 2010.
No source gives an ordinal from a million up, so an ordinal above 999999 stays as written until a sourced form exists.

The degree sign writes an ordinal too (Vocabolario Treccani, "primo": "Numerale ordinale (indicato con 1° se si
utilizzano cifre arabiche"; "centesimo": "in scrittura numerica 100°"). It also writes an angle and a coordinate, as in
`46° nord` and `90° rispetto al suolo`, so `noun_ordinal_marks` makes an ordinal only before one space and a noun of
`ordinal_nouns`, each of which the Vocabolario Treccani writes after an ordinal: "anniversario" ("cinquantenario":
"Cinquantesimo anniversario"), "anno" ("frequentare il terzo a. del liceo"), "capitolo" ("l'ottavo c. dei «Promessi
Sposi»"), "edizione" ("prima, seconda, sesta e."), "giorno" ("decimo": "il d. giorno del mese"), "grado" ("3° g."),
"piano" ("primo p., secondo p. [...], terzo p."), "posto" ("è al terzo p. nella classifica generale"), "secolo" ("il 4°
o IV sec. a. C.", "19° secolo") and "volume" ("secondo, terzo v."). The ordinal agrees with the noun: `3° edizione`
reads "terza edizione". In other places the degree sign and its number stay as written. Before a month name, `1°` writes
the first day of the month, and reads as a date.

A fraction is "formati da un aggettivo numerale cardinale e da un ordinale (un terzo, due quinti, quattro decimi, ecc.)"
("numerali", Frazionari), and 1/2 is "un mezzo" (Vocabolario Treccani, "mezzo", 5: "un mezzo, una metà"). The ordinal is
plural after a numerator other than one, and a denominator above 100 other than 1000 stays as written: `7/1000`
reads "sette millesimi". Before a noun, mezzo is an adjective that agrees with it ("numerali", Frazionari: "mi darebbe mezzo chilo di
patate e mezza lattuga?"), so 1/2 before a noun of the noun list reads "mezzo" or "mezza", and before another lowercase
word it stays as written. Every other fraction has "il valore di nomi" ("numerali", Frazionari), so the noun it counts
follows "di", as in `I 3/4 della popolazione`. Before a word that is not "di" or one of its forms, as in `2/3
milioni`, `l'anno scolastico 23/24 in via` or `onde alte 3/4 metri`, the slash writes a range, a pair or a score, and
the fraction stays as written. The Vocabolario Treccani, "barra", 7, gives the slash these uses: "per separare il
numeratore e il denominatore d'una frazione", "per separare due o più termini di un'alternanza" and "per separare due o
più numeri costituenti altrettanti termini di un'espressione composta (per es.: c. c. p. 5/7128, conto corrente postale
7128 dell'ufficio regionale 5)". Before "di" with no article, the noun after "di" tells the uses apart. A unit name of
CLDR names the measure that the fraction divides, as the Vocabolario Treccani, "frazione", 2a, writes it: "ogni ora o
f. di ora", "per una f. di secondo". So `3/4 di litro` reads "tre quarti di litro". Another noun, as in `tredici milioni
più 6/7 di bonus`, may be the noun of two amounts whose scale word or unit the text leaves out, "sei o sette milioni di
bonus", so the pair stays as written. With an article the noun is the whole, "una esigua f. dell'assemblea" (the same
entry), and the fraction reads. A fractional numeral counts parts of a whole: "I numerali frazionari indicano una
frazione, ovvero una parte o più parti di una quantità intera" ("numerali", Frazionari). A pair with the numerator 0,
as `servizi sperimentali 0/6.`, counts no part, so the slash writes one of its other uses and the pair stays as
written. "e" joins "due parti del discorso che nella proposizione compiono il medesimo ufficio" (Vocabolario Treccani,
"e", 1), so a pair after another pair and "e" or "o" has the form of the first pair. The first pair stays as written
before "e", so the second stays as written too, as `16/19` in `ore 10/13 e 16/19.`, unless a word after it reads it,
as "della" in `tra 1/3 e 2/3 della popolazione`. `half_links` names the words after which 1/2 is still the noun "un mezzo" ("mezzo", 1:
"ancora un mezzo di vino"). A mixed number of a half reads the whole part, "e" and the noun "mezzo", "metà di un
intero" (Wikizionario, "mezzo", sostantivo 1: "È alto un metro e mezzo", "Sono le otto e mezzo"); Accademia della
Crusca, "Mezzo / mezza", allows both "le tre e mezzo, cioè le tre più il mezzo" and "le tre e mezza, sottintendendo
ora", so the half is "mezzo" in every gender. The noun that the number counts stands between the whole part and the
half, as "un metro e mezzo" writes it, so `2 1/2 metri` stays as written. No source gives the reading of a mixed number
of another fraction, so it stays as written.

A percentage is the number and "per cento" (Vocabolario Treccani, "per cento": "n per cento (simbolo: n%)").

An expression reads its operators by the Vocabolario Treccani: "più" ("quattro più cinque è uguale a nove (in simboli: 4
+ 5 = 9)"), "meno" ("tredici meno otto è uguale a cinque"), "per" ("a × b [...] si legge: a per b") and "è uguale a" for
`=`. The dimension mark `×` of a measure reads "per" too. A slash pair before an operator and a whole number, as in
`Pro Recco 3/6 + 2 rigori`, is no operand that the file reads: the slash may write a fraction, "termini di
un'alternanza" or "termini di un'espressione composta" (Vocabolario Treccani, "barra", 7), and here it writes a score.
The pair stays as written, and the operator and the number read: "3/6 più due rigori" ("più": "più tre (+ 3)").

Unit words and the gender of each unit come from CLDR 49 (`cldr-units-full`, the `long` patterns of the variety): `5 km`
reads "cinque chilometri". CLDR gives `duration-hour` the feminine gender, and the article form una elides as before a
noun, so `1 h` reads "un'ora". A unit name of the noun list takes the gender of the list, so `1 mi/h` reads "un miglio
all'ora" ("miglio" is masculine, as above). A unit with no CLDR gender takes the gender of its first word in the noun
list. A symbol that
cannot be a plain word, such as `km/h` or `°C`, reads with no list. `unit_symbols` names the symbols made only of
letters that read as units. `spaced_unit_symbols` names the symbols that read only after a space, so `30 s` reads
"trenta secondi" and a decade as `anni 80s` stays as written.
`number_word_units` names the symbols that read after a number written in words, which numtag reads: `cinque mm` reads
"cinque millimetri" and `tre virgola cinque cm` "tre virgola cinque centimetri". A symbol after any other word stays as
written. It holds no single letter, as in `Le prime due s.`, because a letter may end a word.
`unit_first_symbols` names the symbols that read before a number, in lowercase: `mm 5` and `mm. 5` read "millimetri cinque". It
holds no `min` ("minimo", as in `età min 18`), no `km` (a road position, as in `dal km 12`), and no `dl` or `cl`
(`dl 34` may cite a decreto-legge, `cl 5` a class). A number with a leading zero, as in `kg 070`, is a code. After a word of
`label_determiners`, as in `al cm 5`, the symbol stays as written. The unit takes the plural name whatever the number,
as `mm 1` shows.

`unit_aliases` reads two written forms as a CLDR unit. `mcg` reads as `µg`, the microgram: the Ministero della Salute,
Raccomandazione n. 18, names "μg [...] come anche mcg" and asks for "microgrammi" in full. `mL` reads as `ml`, because
the same text writes "ml o mL". `cc` stays as written: after a number it is also the Codice civile, as in
`art. 2043 cc`.

A Roman numeral before `secolo`, or after a masculine name of `roman_names`, reads as an ordinal (Accademia della Crusca,
consulenza 1077: "*XVII secolo* sta per *diciassettesimo secolo*"; "con nomi di re o papi [...] l'ordinale si pospone:
*Enrico VIII*"). So `XXI secolo` reads "ventunesimo secolo" and `Giovanni XXIII` "Giovanni ventitreesimo". No source
gives a feminine name an ordinal, so `Elisabetta II` stays as written.

A Roman numeral after a noun of `roman_nouns_after` reads as an ordinal that agrees with the noun: `capitolo IV` reads
"capitolo quarto" and `sezione III` "sezione terza". `roman_feminine_nouns` names the feminine nouns. Crusca 1077 says that
in figures the ordinals "sono spesso rappresentati con i numeri romani" and that the ordinal follows "quando si vuole
sottolineare una certa sequenza numerica"; Treccani, "numerali", gives "atto secondo, scena quarta". Only atto and scena
are printed with their ordinals in the sources. The other nouns of a part of a work (capitolo, volume, tomo, libro,
canto, articolo, paragrafo, titolo, sezione) extend that rule (design choice). `parte` is not listed: it also heads
idioms such as `a parte X e Y`. A numeral that `e` or `o` or a comma joins to a numeral after such a
noun belongs to the same noun, so `capitoli IV e V` reads "capitoli quarto e quinto" and `sezioni I, II e III` "sezioni
prima, seconda e terza"; a lone `I` stays, because it is as often an article (`roman_article_numerals`), as in `capitolo I dati`. Above 39 and before a full
stop and a capital letter (`capitolo V. Rossi`) a lone numeral stays as written.

Currency names and currency symbols come from CLDR 49 (`cldr-numbers-full`, `currencies.json` of the variety): `15 €`
reads "quindici euro", because CLDR `it` gives the euro one name for every plural category, and the Vocabolario
Treccani, "euro", marks it "s. m. [...] invar.". The word "euro" after an amount reads as the sign does, so `8,50 euro`
reads as `8,50 €`. `currency_symbols` names the ISO 4217 codes that read, because a symbol of letters reads only from
that list. CLDR gives a currency no gender, so 1 takes the gender of the first word of the currency name in the noun
list: "un euro", "una sterlina britannica". `$` and `USD` read as "dollaro", as the German and English files read them:
the word also names the dollar of other countries (Vocabolario Treccani, "dollaro": "Anche unità monetaria di altri
paesi [...]: d. canadese, australiano"). An amount next to `¥` stays as written, with its number, because CLDR `it`
gives the sign to the yen and the yuan; the core `kept_money` keeps it. Two decimals read as the minor unit after "e",
so `10,50 €` reads "dieci euro e cinquanta centesimi", and other decimals read as a decimal number before the currency
name. The minor unit of the euro and of the franc is the centesimo (Vocabolario Treccani, "centesimo", 2b: "Moneta che
vale la centesima parte di un'euro, di una lira o di altra unità monetaria"), of the dollar the cent (the same entry:
"cent negli Stati Uniti d'America"), and of the pound the penny ("penny": "pl. pence [...] usato in ital. al masch.
[...] alla 100a parte della sterlina"). `currencies` gives these names, and the gender of a name that the noun list does
not hold. A scale word takes "di" before the currency name, also after an amount in digits: `€ 2 milioni` and `2.000.000
€` read "due milioni di euro".

A character that no other form claims reads by its CLDR 49 annotation name (`cldr-annotations-full` and
`cldr-annotations-derived-full`) of the variety.

A title reads as its full word before a name, in the short form that the word takes there (Vocabolario Treccani,
"signore", 2: "il signor Rossi [...] al sig. Mario Rossi"; "dottore", 2: "si abbrevia in dott. o dr.", and "il dottor
Graziano"; "professore": "il professor Mario Rossi"). The feminine forms do not shorten: "sig.ra" ("signora": "Alla
sig.ra Luisa Rossi"), "sig.na" ("signorina": "Alla sig.na Claudia Bianchi"), "dott.ssa" ("dott.": "abbreviando
dottoressa in dott.ssa") and "prof.ssa" ("prof.": "per il femm. professoressa si usa o prof. o, volendo evitare
equivoco, prof.ssa"). Those entries also let the short form name a woman: "Le stesse abbreviazioni si possono usare
anche con riferimento a donna" ("dott."), and "per il femm. professoressa si usa o prof." ("prof."). So `prof.`, `dott.`
and `Dr.` read the feminine word, "professoressa" or "dottoressa", when the determiner of their noun phrase is a word of
`feminine_determiners`, as in `la prof. Gallo`, and the masculine word in other places. Between the determiner and the
title may come words of `possessives` and `title_adjectives`, and any other word ends the noun phrase, as in `Questa
mattina Prof. Rossi`. An adjective of `title_adjectives` with a gender gives the title that gender in a letter
heading, where only adjectives come between the start of the line and the title: `Egregia Dott. Neri` reads "Egregia
dottoressa Neri" (Accademia della Crusca, consulenza 33625: "è corretto scrivere sia Egregio signor Bianchi sia
Egregia dottoressa Rossi"; Vocabolario Treccani, "egregio": "Si adopera spec. negli indirizzi e nelle intestazioni delle
lettere"). The list holds the superlatives of the heading too: "Il superl. gentilìssimo è spesso usato negli indirizzi
e nell'intestazione delle lettere" ("gentile"), "illustrissimo" "nelle intestazioni epistolari", and "chiarissimo" "in
partic. ai professori universitarî". Two adjectives of different genders, a determiner and an adjective of another
gender, or an adjective after another word that stops the walk leave the title as written: in `Come nota Prof. Rossi`
and `Lo nota Prof. Rossi` the word "nota" is a verb. `la nostra Dott. Ferri` reads "la nostra dottoressa Ferri", and
`La cara prof. Marini` "La cara professoressa Marini". The Vocabolario Treccani, "sig.", gives only "Abbreviazione
di signore", and "signora" gives "sig.ra" for the feminine. After a feminine determiner `sig.` reads "signora", the
title that agrees with the determiner, as in `La sig. Rossi`. The word is lowercase, as these entries write it, and
takes a capital only where a clause starts. "ecc." reads "eccetera" ("ecc.": "Abbreviazione di eccetera"), "art." before
a number "articolo" ("art.": "Abbreviazione grafica di articolo"), and "pag." before a number "pagina" ("pagina": "vedi
a pagina (abbrev. p. o pag.) 40").

it-IT and it-SM write the decimal comma and the group mark `.`, and it-CH the decimal point and the group mark `'` (CLDR
49 number symbols of `it`, `it_SM` and `it_CH`). In it-CH a decimal point reads as a decimal, as in `2.5 km`, `3.14159`
and `CHF 12.50`, except in the forms that Italian text also writes with the point. A point before three digits may be a
thousands group, as in `1.000` (CLDR `it`), and a lone point before three digits fits both readings (CGPM 2003,
Resolution 10: the decimal marker "shall be either the point on the line or the comma on the line"). An hour up to 24,
the point and two digits up to 59 may be a clock time, as in `alle 8.00` of FLORES-200 devtest, when no amount, measure
or percentage claims it. These forms stay as written, and so does a number with a letter right after its digits, as
`802.11g` of FLORES-200 devtest: the letters make the name of a standard or a model, not a unit. In every variety, a
number with a decimal comma right after a word of `time_words`, as `ore 15,00`, stays as written when it may be a
clock time: a clock time reads only with `:` or `.`, and no source gives the comma as a mark of the clock.

A sign after an opening bracket and before one space and a
decimal or a number with a mark after it, as `(- 2,8%)`, stays as written with the number and its form: the space parts
the sign from the number, so it may be a minus or a dash. So does a whole number with one word or symbol after it
before the closing bracket, as `(- 9 km)`: as a minus the sign gives "meno nove chilometri", and as a dash "nove
chilometri". A whole number alone after the sign, as `(+ 2)`, reads as a cardinal, as in a language with no file.

1 with a sign reads "uno". Before a plural noun, as in `-1 gradi`, that is the form the sources give: "meno uno
gradi". uno takes the form of the indefinite article only before a noun that the article can stand before ("numerali": "Il numerale cardinale uno subisce
apocope là dove la subirebbe l'articolo indeterminativo"), and the article stands before no plural noun. The full form
stands with a plural unit name in the Vocabolario Treccani, "uno": "nel registrare la quantità delle merci: olio, litri
uno". The reading "meno un grado" needs the singular noun, and text outside a span stays as written. An acute or a grave accent next to a letter, as in `l´Italia`, stands for an
apostrophe or a quotation mark and stays as written.

The words of a date, a clock time and a year come from `chronologia.spoken` (design section 5.4),
and so do the month names. A numeric date reads in the order day, month, year. In `25 dicembre 2024` the day and the
month read as a date, and the year as a cardinal. The first day of a month is an ordinal: the Accademia della Crusca,
consulenza 1077, "per il giorno iniziale di un mese si usa l'ordinale: il primo ottobre (o il 1° ottobre)", and
consulenza 86, "il 1/2/2003 (cioè il primo febbraio duemilatré)". Consulenza 86 quotes Luca Serianni, Grammatica
italiana, IV.60: "Per i giorni del mese si usa l'ordinale per il giorno iniziale [...], ma il cardinale per i giorni
successivi". The same answer chooses the article of a date by its reading: "si considera il modo in cui tali date
vengono pronunciate e quindi si scriverà il 1/2/2003", and "l'11/10/1989 [...] (seguendo la pronuncia della data:
l'undici ottobre millenovecentoottantanove)". An elided article before 1 thus writes the reading "uno". Consulenza 1077
names that reading and that spelling as one form: "il primo ottobre (o il 1° ottobre) è meglio di *l'uno ottobre o
*l'1 ottobre; va però notato che quest'ultimo uso, seppure sconsigliabile, è in crescita". The Vocabolario Treccani,
"uno", gives the cardinal after the elided article: "l'ordine è dell'uno (più spesso del primo) del mese (cioè del
giorno 1)". So day 1 after an elided article reads "uno", and the article stays as written: `dall'1 dicembre` reads
"dall'uno dicembre", and `l'1/2/2003` "l'uno febbraio duemilatré". `l'1° maggio` writes the ordinal mark after an
article that the ordinal does not take, so it stays as written. A day above 12 and a month with a slash and no year,
right after a definite article or a preposition joined with one of `date_words`, read as a date too: `il 13/11` reads
"il tredici novembre". With a day of 12 or below the pair may be a fraction, a time signature, a day range or a rating,
as in `Il 3/4 è una frazione`, `il 4/4`, `del 3/4 luglio` and `il 5/10 in pagella`, so it stays as written. So do `24/7`
(`kept_day_months`) and a pair before a form of di and a word, as in `il 31/12 del quinto anno`. A year reads as one
cardinal word, as "duemilaventidue" (the Accademia della Crusca, consulenza 20176, which reports the media form "venti
ventidue anziché [...] duemilaventidue"). A clock time with `:` or `.` reads after a word of `time_words`, as in `alle
14:30`: "alle quattordici e trenta". A whole hour 0 or 12 reads "mezzanotte" or "mezzogiorno" (Vocabolario Treccani,
"mezzanotte": "in partic. a mezzanotte", "verso m."), and before it "alle", "dalle" and "delle" become "a", "da" and
"di": `alle 12:00` reads "a mezzogiorno". The hour 1 is "l'una": the Accademia della Crusca, consulenza 236, "mostrano
pressoché generalizzato l'uso di l' / all'una", so `alle 1:30` reads "all'una e trenta". `time_articles` gives these
forms. After "le", which cannot stand before mezzogiorno, 0 and 12 read the 24-hour form: `Sono le 12:00` reads "Sono le
dodici".

A run of digits with phone evidence reads digit by digit. Wikipedia, "Telephone numbers in Italy": "Italian
regulations prescribe no fixed rules for grouping the digits of telephone numbers for printing or display. [...] a
telephone number is likely to be written or pronounced differently by different people". No source gives one spoken
grouping, so the file follows es and de and reads every digit alone. A leading `+` reads "più" and `00` "zero zero",
then the country code digit by digit: "The country code for calling Italy from abroad is 39" and "the international
call prefix is 00". The plan of Italy holds no trunk prefix, because the `0` of a landline number belongs to the
number: "Since 1998, the leading 0 of landline numbers has to be included also when calling from abroad". The phone
words come from the Wikizionario: "telefono" ("dispositivo elettronico per lo scambio a distanza di voce e suoni con
segnali elettrici", "Numero di telefono 159"), "telefonino" ("telefono cellulare"), "cellulare" ("telefono portatile
per lo scambio a distanza di voce e suoni"), "fax" ("abbreviazione di telefax"), "telefonare" ("comunicare con un
telefono"), "telefona" ("seconda persona singolare dell'imperativo di telefonare"), "chiamare" (synonym "telefonare")
and "chiama" ("seconda persona singolare dell'imperativo di chiamare"). The short codes are the numbers of Wikipedia,
"Telephone numbers in Italy": "112" (Carabinieri), "113" (Polizia di Stato), "114" (helpline for children), "115"
(Vigili del Fuoco), "117" (Guardia di Finanza) and "118" (regional emergency medical service). The shapes follow the
same page: "Landline numbers start with the digit 0 and are 6 to 11 digits long", "Mobile telephone numbers start with
the digit 3 and are generally ten digits long", with "the space character, the dot, full stop, and the hyphen" as
marks. A run joins a named run after "e" ("usato per enfatizzare l'ultimo elemento di una lista") or "o" ("oppure").
The article "il" and the articulated preposition "al" of `function_words` may stand between a phone word and a short
code, as in `chiama il 112` and `telefona al 113` (Wikizionario, "il": "articolo determinativo maschile singolare";
"al": "contrazione di a ed il"). Two years that a dash or a space joins, a number of three digits before or after a
year, a number with full-stop groups, and a group that starts with `00` before a dash and thousands groups have no
phone evidence: `00` is the international call prefix, not the start of an area code.

`letter_names` gives the name of each letter, for the say-as `characters` reading of a run. Vocabolario Treccani gives
17 of the names, each in the entry of the letter: c ci, d di, f effe, g gi, h acca, k cappa, m emme, p pi, q cu,
r erre, s esse, t ti, v vu, w vu doppia, x ics, y ipsilon and z zeta (for example "Nome della consonante C, e del segno che
la rappresenta"). Wikipedia, "Alfabeto italiano", is the only source of b bi, e e, i i, j i lunga, l elle, n enne, o o
and u u: a silver source. The Treccani entry for "a" gives no Italian name for the letter, only "il suo nome greco
alfa", so "a" reads "a" from the same Wikipedia table. Treccani lists "kappa", "vi", "doppia vu" and "i greca" as other
names; the table holds the first one given. A digit of a run reads as a digit word. The file offers no `LETTERS`
form, because it holds no syllable sets that tell an acronym from a spelled sigla.

`letter_code_letters` names the letters that the option `letter_code` reads before 1 or 2 digits, as in `L4`. A
transcript of speech writes the letter names as separate words and the digits as words. The KIParla transcription
conventions say so: "the Italian letter-names as separate words, digits as words: `elle due`, not `l due`,
`l 2`, or `LD`."

`date_cues` names the words after which `DateNumbers` reads a day and a month with no year as numbers, as in `del 20-7`.
`no_date_words` names the words after which three numbers that spaces part are no date, as in `tel 02 6 2026`.
`no_date_after` names the words that make a pair of numbers a count, as in `del 5-6 volte`. `date_cues_dash` names the cues
for a pair that a hyphen parts, which is more often a range than a date. The keys only reach the option `numeric_date`.

`punctuation_names` gives the words of each mark for the option `punctuation`. The names come from the Enciclopedia
dell'Italiano Treccani: "Il punto (o punto fermo)", "Il punto e virgola", "due punti", "parentesi tonde ‹(› ‹)›",
"Il punto interrogativo", "Il punto esclamativo (detto talvolta anche punto ammirativo)", "La virgola" and "la lineetta
(o trattino lungo: ‹–›) e il trattino"; from the Vocabolario Treccani, "puntino": "puntini di sospensione"; and from
the Nuovo De Mauro, "barra": "segno grafico costituito da una lineetta verticale o obliqua". A hyphen with a space on
each side reads "trattino" and so do the two dashes, which the Enciclopedia calls "lineetta"; this is a design choice,
as are "aperta parentesi" and "chiusa parentesi", which are dictation commands, and "a capo" for a line break. The
Enciclopedia uses "a capo" in "l’“a capo” alla fine di ogni turno" for the break, not as a command.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib.resources import files
from itertools import takewhile

from text2spoken.core import parsers
from text2spoken.core.currencies import currency_name, currency_table
from text2spoken.core.dates import is_valid
from text2spoken.core.language import LanguageSpec, Request, Variety, drop_affixes, plural_category, resolve
from text2spoken.core.numbers import Number, written_amount
from text2spoken.core.recognizers import (PHONE_PLANS, SHARED, Telephone, TimeClock, UnitFirstMeasure, number_gaps, numbers_in,
                                          signed, speak_decimal, speak_expression, speak_roman, speak_telephone,
                                          unit_after_number)
from text2spoken.core.recognizers import Abbreviation as CoreAbbreviation
from text2spoken.core.recognizers import DateNumeric as CoreDateNumeric
from text2spoken.core.recognizers import speak_cardinal as core_speak_cardinal
from text2spoken.core.recognizers import speak_fraction as core_speak_fraction
from text2spoken.core.recognizers import speak_lexicon, speak_mixed_half, speak_percent
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core.spellers import DIGIT_BOUND, NumtagSpeller, bounded_integer, spell_digits
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.times import day_hour
from text2spoken.core.tokens import Token, fold_digits, is_bounded, is_word_char
from text2spoken.core.units import cldr_data, unit_reading
from text2spoken.errors import DeclinedReading
from text2spoken.params import OPTIONS, READING_OPTIONS, FrozenMap, Form, GrammaticalGender, NormalizationParams, freeze

M, F = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE


def cased(rows: dict, upper: bool = True) -> dict:
    """The rows with the key of each row also written with a capital first letter, and with all capitals when `upper`."""
    return {variant: value for key, value in rows.items()
            for variant in dict.fromkeys((key, key[0].upper() + key[1:], *([key.upper()] if upper else [])))}


DATA = freeze({
    "fraction_denominators": ("1000",),
    "number_marks": {"Latn": [{"decimal": ",", "group": "."}]},
    "sign_words": {"-": "meno", "+": "più"},
    "letter_names": {
        "a": "a", "b": "bi", "c": "ci", "d": "di", "e": "e", "f": "effe", "g": "gi", "h": "acca", "i": "i",
        "j": "i lunga", "k": "cappa", "l": "elle", "m": "emme", "n": "enne", "o": "o", "p": "pi", "q": "cu", "r": "erre",
        "s": "esse", "t": "ti", "u": "u", "v": "vu", "w": "vu doppia", "x": "ics", "y": "ipsilon", "z": "zeta",
    },
    "letter_code_letters": ["l", "s", "c", "t", "d"],
    "digit_words": ["zero", "uno", "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove"],
    "decimal_word": "virgola",
    "leads": {"pag. ": "pagina"},
    "percent": {"signs": ["%"], "position": "after", "word": "per cento"},
    "currency_symbols": ["EUR", "USD", "GBP", "CHF"],
    "currencies": {"EUR": {"symbols": ["euro"], "minor": {"one": "centesimo", "other": "centesimi"}},
                   "CHF": {"minor": {"one": "centesimo", "other": "centesimi"}},
                   "USD": {"symbols": ["$"], "one": "dollaro", "other": "dollari",
                           "minor": {"one": "cent", "other": "cent"}},
                   "GBP": {"minor": {"one": "penny", "other": "pence", "gender": "masculine"}}},
    "scales": {"milione": "milione", "milioni": "milioni", "miliardo": "miliardo", "miliardi": "miliardi"},
    "unit_symbols": ["kg", "g", "mg", "km", "m", "cm", "mm", "l", "hl", "dl", "cl", "cL", "dL", "ml", "h", "min", "s"],
    "unit_aliases": {"mL": "ml", "mcg": "µg"},
    "range_words": ["giorni", "settimane", "mesi", "anni", "gradi"],
    "spaced_unit_symbols": ["s"],
    "number_word_units": ["kg", "mg", "km", "cm", "mm", "hl", "dl", "cl", "ml", "min"],
    "unit_first_symbols": ["kg", "mg", "cm", "mm", "hl", "ml"],
    "roman_nouns_after": [
        "capitolo", "capitoli", "volume", "volumi", "tomo", "tomi", "libro", "libri", "atto", "atti", "scena", "scene",
        "canto", "canti", "articolo", "articoli", "paragrafo", "paragrafi", "titolo", "titoli",
        "sezione", "sezioni", "cap.", "capp.", "vol.", "voll.", "art.", "artt."],
    "roman_article_numerals": ["I"],
    "roman_feminine_nouns": ["scena", "scene", "sezione", "sezioni"],
    "roman_nouns_before": ["secolo"],
    "roman_names": ["Alessandro", "Alfonso", "Benedetto", "Carlo", "Clemente", "Edoardo", "Emanuele", "Enrico",
                    "Federico", "Ferdinando", "Filippo", "Francesco", "Giovanni", "Giulio", "Gregorio", "Guglielmo",
                    "Innocenzo", "Leone", "Luigi", "Napoleone", "Paolo", "Pietro", "Pio", "Riccardo", "Sisto",
                    "Umberto", "Urbano"],
    "roman_ordinal_limit": 39,
    "dimension_marks": ["x", "×"],
    "dimension_word": "per",
    "operators": {"+": "più", "−": "meno", "×": "per", "=": "è uguale a"},
    "ordinal_marks": {"º": "masculine", "ª": "feminine"},
    "noun_ordinal_marks": ["°"],
    "ordinal_nouns": ["anniversario", "anno", "capitolo", "edizione", "giorno", "grado", "piano", "posto", "secolo",
                      "volume"],
    "lo_onsets": ["gli", "gn", "ps", "pn", "x", "z"],
    "half_links": ["di"],
    "mixed_word": "e",
    "mixed_half": {"other": "mezzo"},
    "label_abbreviations": ["art.", "cap.", "n.", "pag."],
    "label_nouns": ["numero", "pagina"],
    "label_determiners": ["il", "lo", "la", "l'", "i", "gli", "le", "un", "uno", "una", "un'", "del", "dello", "della",
                          "dell'", "dei", "degli", "delle", "al", "allo", "alla", "all'", "ai", "agli", "alle", "dal",
                          "dallo", "dalla", "dall'", "dai", "dagli", "dalle", "nel", "nello", "nella", "nell'", "nei",
                          "negli", "nelle", "sul", "sullo", "sulla", "sull'", "sui", "sugli", "sulle", "questo",
                          "questa", "quest'", "quel", "quello", "quella", "quell'"],
    "score_words": ["a", "su", "contro"],
    "label_counted_nouns": ["volta", "punto", "uomo", "cosa", "tipo", "mezzo"],
    "adverb_verbs": ["è", "sono", "era", "erano", "sarà", "saranno", "fa parte", "fanno parte"],
    "preposition_units": ["secondo"],
    "kept_links": ["e", "o"],
    "partitive_words": {"di": "masculine", "del": "masculine", "dello": "masculine", "dei": "masculine",
                        "degli": "masculine", "della": "feminine", "delle": "feminine", "tra": "masculine",
                        "fra": "masculine"},
    "clock_marks": [{"mark": ":", "seconds": False, "needs": "evidence"},
                    {"mark": ".", "seconds": False, "needs": "evidence"}],
    "time_words": ["alle", "dalle", "delle", "sulle", "le", "ore", "verso", "entro"],
    "time_articles": {"alle": {"0": "a", "1": "all'", "12": "a"}, "dalle": {"0": "da", "1": "dall'", "12": "da"},
                      "delle": {"0": "di", "1": "dell'", "12": "di"}, "sulle": {"1": "sull'"}, "le": {"1": "l'"},
                      "ore": {}},
    "date_words": ["il", "l'", "dal", "dall'", "al", "all'", "del", "dell'", "nel", "nell'", "sul", "sull'"],
    "kept_day_months": ["24/7"],
    "date_cues": ["il", "l'", "dal", "dall'", "al", "all'", "del", "dell'", "nel", "nell'", "sul", "sull'", "data",
                  "giorno", "entro"],
    "no_date_words": ["tel", "tel.", "telefono", "cell", "cell.", "cellulare", "fax", "pagina", "pag."],
    "version_words": ["versione", "release"],
    "date_cues_dash": ["del", "dal", "al", "dell'", "dall'", "all'", "data", "giorno"],
    "no_date_after": ["volte", "litro", "litri", "metri", "chilometri", "anni", "ore", "giorni", "euro", "persone", "%",
                      "per cento"],
    "of_words": ["di", "del", "dello", "della", "dei", "degli", "delle"],
    "titles": {"Sig.": "signor", "sig.": "signor", "Sig.ra": "signora", "sig.ra": "signora", "Sig.na": "signorina",
               "sig.na": "signorina", "Dott.": "dottor", "dott.": "dottor", "Dr.": "dottor", "dr.": "dottor",
               "Dott.ssa": "dottoressa", "dott.ssa": "dottoressa", "Prof.": "professor", "prof.": "professor",
               "Prof.ssa": "professoressa", "prof.ssa": "professoressa", "Sigg.": "signori",
               "sigg.": "signori"},
    "feminine_titles": {"Sig.": "signora", "sig.": "signora", "Dott.": "dottoressa", "dott.": "dottoressa",
                        "Dr.": "dottoressa", "dr.": "dottoressa", "Prof.": "professoressa", "prof.": "professoressa"},
    "feminine_determiners": ["la", "una", "alla", "della", "dalla", "nella", "sulla", "colla", "quella", "questa"],
    "masculine_determiners": ["il", "lo", "un", "uno", "del", "dello", "al", "allo", "dal", "dallo", "nel", "nello",
                              "sul", "sullo", "col", "quel", "quello", "questo"],
    "possessives": ["mia", "tua", "sua", "nostra", "vostra", "loro"],
    "title_adjectives": {"cara": "feminine", "caro": "masculine", "carissima": "feminine", "carissimo": "masculine",
                         "stessa": "feminine", "stesso": "masculine", "vecchia": "feminine", "vecchio": "masculine",
                         "nuova": "feminine", "nuovo": "masculine", "brava": "feminine", "bravo": "masculine",
                         "stimata": "feminine", "stimato": "masculine", "famosa": "feminine", "famoso": "masculine",
                         "nota": "feminine", "noto": "masculine", "egregia": "feminine", "egregio": "masculine",
                         "gentilissima": "feminine", "gentilissimo": "masculine", "illustrissima": "feminine",
                         "illustrissimo": "masculine", "chiarissima": "feminine", "chiarissimo": "masculine",
                         "giovane": "both", "gentile": "both", "grande": "both", "celebre": "both", "illustre": "both"},
    "abbreviations": {
        "ecc.": "eccetera",
        **cased({"vol.": "volume", "tab.": "tabella", "fig.": "figura", "cap.": "capitolo", "art.": "articolo",
                 "pag.": "pagina", "p. es.": "per esempio", "p.es.": "per esempio", "cfr.": "confronta",
                 "n.b.": "nota bene", "es.": "esempio", "ed.": "edizione"}),
        **cased({"u.s.": "ultimo scorso", "p.v.": "prossimo venturo", "c.m.": "corrente mese", "s.d.": "senza data"},
                upper=False)},
    "abbreviation_guards": {
        **cased({"vol.": ["digit", "roman"], "tab.": ["digit", "roman"], "fig.": ["digit", "roman"],
                 "cap.": ["digit", "roman"], "art.": ["digit", "roman"],
                 "es.": ["after:ad", "after:per", "after_bracket", "colon"],
                 "ed.": ["year", "after_ordinal"]}),
        **cased({"pag.": ["digit", "roman"]}), "pag.": ["roman"],
        **cased({"u.s.": ["after_digit", "after_month"], "p.v.": ["after_digit", "after_month"],
                 "c.m.": ["after_digit", "after_month"]}, upper=False)},
    "punctuation_names": {".": "punto", ",": "virgola", ";": "punto e virgola", ":": "due punti",
                          "(": "aperta parentesi", ")": "chiusa parentesi", "?": "punto interrogativo",
                          "!": "punto esclamativo", "/": "barra", "-": "trattino", "–": "trattino",
                          "—": "trattino", "\n": "a capo", "...": "puntini di sospensione",
                          "…": "puntini di sospensione"},
    "sentence_final": ["ecc.", "s.d.", "u.s.", "p.v.", "c.m.", "ed."],
    "number_abbreviations": cased({"n.": "numero", "nn.": "numeri", "voll.": "volumi", "artt.": "articoli",
                                   "tabb.": "tabelle", "pagg.": "pagine", "figg.": "figure", "capp.": "capitoli",
                                   "ca.": "circa", "par.": "paragrafo", "parr.": "paragrafi", "all.": "allegato"}),
    "symbols": {"%": "percent", "€": "money", "£": "money", "$": "money", "¥": "money", "°": "measure", "×": "measure"},
    "patterns": {"expression": "[-−+]?[0-9]+(?: ?[+−×=] ?[-−+]*[0-9]+)+"},
    "phone_words": ["telefono", "telefonino", "cellulare", "fax", "telefona", "telefonare", "chiama", "chiamare"],
    "short_codes": ["112", "113", "114", "115", "117", "118"],
    "list_links": ["e", "o"],
    "function_words": ["il", "al"],
    "phone_shapes": ["0[1-9][0-9]{0,2}[ .-][0-9]{3,4} [0-9]{3,4}", "0[1-9][0-9]{0,2}[ .-][0-9]{6,8}",
                     "3[0-9]{2}[ .-][0-9]{3}[ .-][0-9]{4}", "3[0-9]{2}[ .-][0-9]{7}"],
    "phone_unit_shapes": ["[(]0[0-9]*[)](?: [0-9]+)+"],
    "phone_kept_shapes": [],
    "no_phone_shapes": ["(?:1[0-9]{3}|20[0-9]{2})-(?:1[0-9]{3}|20[0-9]{2})", "[1-9][0-9]{0,2}(?:[.][0-9]{3})+",
                        "(?:1[0-9]{3}|20[0-9]{2})(?: (?:1[0-9]{3}|20[0-9]{2}))+",
                        "[1-9][0-9]{2} (?:1[0-9]{3}|20[0-9]{2})", "(?:1[0-9]{3}|20[0-9]{2}) [1-9][0-9]{2}",
                        "00[0-9]* [–-] [0-9]+(?: [0-9]{3})+"],
})

PLANS = FrozenMap({**PHONE_PLANS, "IT": FrozenMap({"country_code": "39", "trunk": "", "lengths": tuple(range(6, 12))})})
"""The numbering plans of the core and that of Italy: the country calling code of ITU-T E.164, no trunk prefix, because
the `0` of a landline number belongs to the number, and the lengths of a national number."""

DEFAULTS = {"date_order": "DMY", "clock": "24h", "leading_zeros": "written", "numeric_date": "date", "letter_code": "written", "decimal_fraction": "digits",
            "punctuation": "written"}

VARIETIES = (
    Variety("it-IT", freeze({"defaults": DEFAULTS})),
    Variety("it-CH", freeze({"defaults": DEFAULTS, "number_marks": {"Latn": [{"decimal": ".", "group": "'"}]},
                             "keep_decimals": True})),
    Variety("it-SM", freeze({"defaults": DEFAULTS})),
)

LARGEST_ORDINAL = 999_999
"""The last ordinal that reads. No source gives an ordinal from a million up, as 3500000."""
VOWELS = "aeiouàèéìíòóù"
PAIR = re.compile(r"[0-9]+/[0-9]+")
WORD_BEFORE_BRACKET = re.compile(r" [^ \t\n\r\f\v()]+\)")
OPERATORS = re.escape("".join(DATA["operators"]))
PAIR_OPERAND = re.compile(rf"([0-9]+)/([0-9]+) ([{OPERATORS}] ([0-9]+))")
OPERATOR_AFTER = re.compile(rf" [{OPERATORS}]")


def pair_operands(text: str) -> Iterator[re.Match[str]]:
    """The matches of `PAIR_OPERAND` with no word, slash, mark or operator next to the pair or after the number."""
    for match in PAIR_OPERAND.finditer(text):
        start, end = match.start(), match.end()
        before, after = text[start - 1:start], text[end:end + 2]
        if (before and (is_word_char(before) or before in "/.,")
                or start >= 2 and before == " " and OPERATOR_AFTER.fullmatch(" " + text[start - 2])
                or after and (is_word_char(after[0]) or after[0] == "/") or after[:1] in ".," and after[1:2].isdigit()
                or OPERATOR_AFTER.fullmatch(after)):
            continue
        yield match



class ItalianSpeller:
    """numtag for integers, ordinals up to `LARGEST_ORDINAL` and fractions; decimals by the RBNF `x.x` rule."""

    def __init__(self):
        self.numtag = NumtagSpeller({M: "masculine", F: "feminine"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        return self.numtag.cardinal(digits, Features(gender=F if features.gender is F else None), request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        value = bounded_integer(digits)
        if value is None or value > LARGEST_ORDINAL:
            raise DeclinedReading(f"no ordinal above {LARGEST_ORDINAL}")
        return self.numtag.ordinal(digits, Features(gender=features.gender), request)

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """With `decimal_fraction="number"`, a fraction of 2 or 3 digits reads as a number, with each leading zero
        read as a digit word: `12,11` reads "dodici virgola undici", and `0,05` "zero virgola zero cinque"."""
        whole = self.cardinal(integer or "0", Features(), request)
        number = request.params.decimal_fraction == "number" and 2 <= len(fraction) <= 3
        words = zero_padded(fraction, request) if number else spell_digits(fraction, request)
        return f"{whole} {request.data['decimal_word']} {words}"

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        """`un mezzo`, `due terzi`, `sette millesimi`: the numerator as a cardinal and the denominator as an ordinal
        noun (Treccani, "numerali", Frazionari)."""
        return self.numtag.fraction(numerator, denominator, Features(), request)


SPELLER = ItalianSpeller()


@lru_cache(maxsize=1)
def _noun_list() -> dict:
    path = files("text2spoken") / "data" / "wiktionary" / "it_noun_genders.json"
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def noun_genders() -> dict[str, str]:
    """The gender of each noun of `data/wiktionary/it_noun_genders.json`, by its lowercase singular."""
    table = _noun_list()
    return {**dict.fromkeys(table["masculine"], M.value), **dict.fromkeys(table["feminine"], F.value)}


@lru_cache(maxsize=1)
def function_words() -> frozenset[str]:
    """The prepositions, conjunctions, adverbs, pronouns, determiners and articles of the Wiktionary categories, as
    "ieri", "circa" and "ciascuno"."""
    return frozenset(_noun_list()["function_words"])


@lru_cache(maxsize=1)
def both_gender_nouns() -> frozenset[str]:
    """The nouns of the noun list that are masculine and feminine, as "cantante" and "abitante"."""
    return frozenset(_noun_list()["both"])


@lru_cache(maxsize=1)
def scale_words() -> frozenset[str]:
    """The scale nouns that numtag writes at the end of a number: "milione", "miliardi", "bilione". A thousand of a scale,
    "duemila trilioni", adds no noun. The list stops where numtag writes a power of ten, as "uno per dieci elevato alla
    trenta"."""
    request = resolve("it-IT", NormalizationParams())
    words = set()
    for power in range(6, DIGIT_BOUND, 3):
        try:
            readings = [SPELLER.cardinal(str(lead * 10 ** power), Features(), request).split() for lead in (1, 2)]
        except DeclinedReading:
            break
        if all(len(reading) == 2 for reading in readings):
            words.update(reading[1] for reading in readings)
        elif any(reading[-1] not in words for reading in readings):
            break
    return frozenset(words)


def ends_in_scale_word(digits: str, request: Request) -> bool:
    """Whether numtag writes `digits` with a scale noun last. A number that numtag declines has none."""
    try:
        return SPELLER.cardinal(digits, Features(), request).split()[-1] in scale_words()
    except DeclinedReading:
        return False


@lru_cache(maxsize=None)
def month_names(tag: str) -> tuple[str, ...]:
    """The month names of chronologia, January first."""
    return tuple(parsers.spoken_date(tag, month=month) for month in range(1, 13))


@lru_cache(maxsize=4)
def after_date_words(tag: str, words: tuple[str, ...], symbols: tuple[str, ...]) -> tuple[str, ...]:
    """The lower-case words after which a pair of numbers is no date: `words`, the month names, the unit `symbols` and the unit
    names of CLDR, as in `del 2-3 giugno` and `del 5-10 mg`."""
    names = {unit["names"][count].removeprefix("{0} ").split(" ")[0] for unit in cldr_data(tag)["units"].values()
             for count in ("one", "other") if unit["names"].get(count, "").startswith("{0} ")}
    return tuple({entry.lower() for entry in (*words, *month_names(tag), *symbols, *names)})


def elides(word: str) -> bool:
    """Whether una elides before the word: before a vowel, but not before the semiconsonant of i or u and a
    vowel, as in "una iena"."""
    return word[:1] in VOWELS and not (word[:1] in "iu" and word[1:2] in VOWELS)


def one_before(noun: str, gender: str | None, request: Request) -> str:
    """1 before a noun, as the indefinite article: "una" before a feminine noun, "un'" before a feminine noun that
    starts with a vowel, "uno" before a masculine noun that takes lo, and "un" before another masculine noun."""
    if gender == F.value:
        return "un'" if elides(noun) else "una"
    if gender != M.value:
        raise DeclinedReading(f"no gender for {noun!r}")
    takes_lo = noun.startswith(tuple(request.data["lo_onsets"])) or (
        noun[:1] == "s" and noun[1:2] != "" and noun[1] not in VOWELS)
    return "uno" if takes_lo else "un"


def before_noun(words: str, noun: str) -> str:
    """The number words and the noun after them: with no space after an elided "un'", and with "di" after a scale
    word, as in "un milione di euro"."""
    if words.endswith("'"):
        return words + noun
    if words.split()[-1] in scale_words():
        return f"{words} di {noun}"
    return f"{words} {noun}"


def plain_amount(amount: FrozenMap, request: Request) -> str:
    """An amount with its sign, through the decimal speller for decimals and the cardinal speller for integers."""
    if amount["fraction"]:
        words = SPELLER.decimal(amount["integer"], amount["fraction"], Features(), request)
    else:
        words = SPELLER.cardinal(amount["integer"] or "0", Features(), request)
    return signed(words, amount["sign"], request)


def amount_before(amount: FrozenMap, noun: str, gender: str | None, request: Request) -> str:
    """An amount before its noun: the article form for 1, else the plain amount."""
    if amount["fraction"] or bounded_integer(amount["integer"] or "0") != 1:
        return plain_amount(amount, request)
    return signed(one_before(noun, gender, request), amount["sign"], request)


@lru_cache(maxsize=None)
def unit_nouns(tag: str) -> dict[str, str]:
    """The gender of each one-word CLDR unit name of a variety that CLDR gives a gender: "ora", "metro"."""
    return {name: unit["gender"] for unit in cldr_data(tag)["units"].values() if unit.get("gender")
            for pattern in unit["names"].values() if pattern.startswith("{0} ") and " " not in (name := pattern[4:])}


def counted_noun(word: str, request: Request) -> str | None:
    """The gender of a word after a number that the number counts: a scale word is masculine, a noun has its gender
    in the noun list, also a noun that is a function word too, as "via", and a CLDR unit name that the list leaves out
    has its CLDR gender, as "metro". The list comes first, because CLDR gives "miglio" the gender of its plural
    "miglia". A month name, as in `1 maggio`, writes a date and gives None."""
    if word in request.data["scales"]:
        return M.value
    if word in month_names(request.variety.tag):
        return None
    return noun_genders().get(word) or unit_nouns(request.variety.tag).get(word)


def counts_after_label(word: str, rest: str, request: Request) -> bool:
    """Whether 1 after a label noun counts the word, with `rest` the text after the word: a noun of
    `label_counted_nouns`, as "volta", or a CLDR unit name, as "anno". Any other word may be a verb that is also a
    noun, as "porta" in `il binario 1 porta a Roma`. A unit name that is also a function word, as "ora" ("now") and
    "secondo" ("according to"), counts too, as in `il percorso 1 ora circa`, except where the next words show the
    function word. A verb of `adverb_verbs` after "ora" makes it the adverb, as in `il binario 1 ora è chiuso` and `la
    linea 1 ora fa parte della rete`. A word of `preposition_units` before a determiner of `label_determiners` or a
    capital is the preposition, as in `il livello 1 secondo la scala`."""
    data = request.data
    if word in data["label_counted_nouns"]:
        return True
    if word not in unit_nouns(request.variety.tag):
        return False
    if word not in function_words():
        return True
    following = re.findall(r"[^\W\d_]+['’]?", rest[1:]) if rest[:1] == " " else []
    if any(following[:len(verb.split())] == verb.split() for verb in data["adverb_verbs"]):
        return False
    return not (word in data["preposition_units"] and following
                and (following[0].lower() in data["label_determiners"] or following[0][0].isupper()))


def scale_link(word: str) -> str | None:
    """What a scale word takes before the word. A function word takes nothing, as "adesso" in `2.000.000 adesso`. A
    noun of the list of either gender or of both, or its regular plural, -i for -o, -e or -a and -e for -a
    (Vocabolario Treccani, "plurale"), takes "di", as "abitanti". A word that is a noun and a function word, as "ieri"
    and "specie", a verb, as "erano", and a noun that the list does not hold, as the loanword "follower", give None."""
    nouns = noun_genders()
    if word in function_words():
        return None if word in nouns or word in both_gender_nouns() else ""
    stems = {"i": [word[:-1] + end for end in "oea"], "e": [word[:-1] + "a"]}.get(word[-1:], [])
    if any(form in nouns or form in both_gender_nouns() for form in (word, *stems)):
        return "di"
    return None


def word_before(text: str, start: int) -> str:
    """The word that one space separates from text[start:], with the full stop of an abbreviation, or ""."""
    if not text[:start].endswith(" "):
        return ""
    begin = start - 1
    while begin and (text[begin - 1].isalpha() or text[begin - 1] == "."):
        begin -= 1
    return text[begin:start - 1]


def cue_before(text: str, start: int) -> str:
    """The word before text[start:], or an elided article that touches it, as `dall'` in `dall'8/4`."""
    if text[start - 1:start] in ("'", "’"):
        letters = "".join(takewhile(str.isalpha, reversed(text[:start - 1])))[::-1]
        begin = start - 1 - len(letters)
        return "" if begin and is_word_char(text[begin - 1]) else letters + "'"
    return word_before(text, start)


def is_label(text: str, start: int, request: Request) -> bool:
    """Whether a noun right before the number at text[start:] makes it a label: a noun of the noun list that a
    determiner of `label_determiners` comes before, as in `il binario 1` and `l'articolo 1`. A noun with no
    determiner may be a verb or a participle, as "visto" in `Ho visto 1 film`, so it makes no label. A noun of the
    list with a capital inside a sentence starts a name, as in `il mondiale di Formula 1`, and makes a label. The
    words of `label_abbreviations` and `label_nouns` make a label in every place, and `BeforeWord` reads them."""
    data = request.data
    word = word_before(text, start)
    lower = word.lower()
    if lower.endswith("."):
        return False
    begin = start - 1 - len(word)
    if word[:1].isupper() and text[:begin].endswith(" ") and is_word_char(text[begin - 2:begin - 1]):
        return lower in noun_genders()
    if text[begin - 1:begin] in ("'", "’"):
        elided = "".join(takewhile(str.isalpha, reversed(text[:begin - 1])))[::-1]
        determined = f"{elided.lower()}'" in data["label_determiners"]
    else:
        determined = word_before(text, begin).lower() in data["label_determiners"]
    return bool(word) and lower in noun_genders() and determined


def after_score(text: str, start: int, request: Request) -> bool:
    """Whether a number and a word of `score_words` come before the number at text[start:], as in `2 a 1` and
    `10 contro 1`."""
    word = word_before(text, start)
    rest = text[:start - 1 - len(word)]
    return word in request.data["score_words"] and rest.endswith(" ") and rest[-2:-1].isdigit()


def zero_padded(digits: str, request: Request) -> str:
    """The zeros that start `digits` one by one, then the rest as a cardinal: `007` reads "zero zero sette", and `26`
    reads "ventisei"."""
    rest = digits.lstrip("0")
    zeros = spell_digits(digits[:len(digits) - len(rest)], request)
    if not rest:
        return zeros
    words = SPELLER.cardinal(rest, Features(), request)
    return f"{zeros} {words}" if zeros else words


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A number of `ZeroPadded` reads its zeros one by one. A number that `BeforeWord` finds reads by the role that its recognizer name ends in, and a number of
    `PairOperand` after the word of the operator that its recognizer name ends in. 1 in other places reads by `default_gender`, and other numbers read
    through the core verbalizer."""
    fields, request = span.fields, context.request
    if span.recognizer == ZeroPadded.name:
        return zero_padded(fields["digits"], request)
    if span.recognizer.startswith(f"{PairOperand.name}:"):
        words = SPELLER.cardinal(fields["digits"], Features(), request)
        return f"{request.data['operators'][span.recognizer[-1]]} {words}"
    role = span.recognizer.removeprefix(f"{BeforeWord.name}:") if span.recognizer.startswith(BeforeWord.name) else None
    if fields["lead"] or (role is None and (bounded_integer(fields["digits"]) != 1 or len(fields["digits"]) > 1)):
        return core_speak_cardinal(span, context)
    if role is None:
        words = SPELLER.cardinal("1", Features(gender=request.params.default_gender.get(LANGUAGE.code)), request)
        return signed(words, fields["sign"], request)
    word = "".join(takewhile(str.isalpha, context.after[0])) if context.after else ""
    if role == "noun":
        words = one_before(word, counted_noun(word, request), request)
    elif role == "scale":
        return f"{SPELLER.cardinal(fields['digits'], Features(), request)} di"
    elif role == "pronoun":
        words = SPELLER.cardinal("1", Features(gender=GrammaticalGender(request.data["partitive_words"][word])),
                                 request)
    elif role == "article":
        words = one_before(word, M.value, request)
    elif role == "capital":
        words = "un"
    else:
        words = SPELLER.cardinal("1", Features(), request)
    return signed(words, fields["sign"], request)


def speak_fraction(span: Span, context: SpanContext) -> str:
    """1/2 before a noun is the adjective mezzo, which agrees with the noun: "mezzo chilo di patate e mezza
    lattuga". Before "di" it is the noun "un mezzo". Before another lowercase word 1/2 stays as written. Another
    fraction is a noun, so before a word it reads only when the word is "di" or one of its forms, and not before "di"
    and a noun that is no unit, as in `6/7 di bonus`. A pair after a label, as in `numero 11/22`, a pair with the
    numerator 0 and a pair after a pair and "e" with no word after it, as `16/19.` in `10/13 e 16/19.`, stay as
    written."""
    fields, after = span.fields, context.after
    half = bounded_integer(fields["numerator"]) == 1 and bounded_integer(fields["denominator"]) == 2
    labels = {word.rstrip(".") for word in (*context.request.data["label_abbreviations"],
                                            *context.request.data["label_nouns"])}
    if context.before and context.before[-1].lower().rstrip(".") in labels:
        raise DeclinedReading(f"a fraction after the label {context.before[-1]!r} is a code")
    if fields["whole"]:
        return speak_mixed_half(span, context)
    if bounded_integer(fields["numerator"]) == 0:
        raise DeclinedReading("a pair with the numerator 0 counts no part of a whole")
    if (not (after and after[0][:1].isalpha()) and len(context.before) > 1
            and context.before[-1] in context.request.data["kept_links"] and PAIR.fullmatch(context.before[-2])):
        raise DeclinedReading(f"a pair after {context.before[-2]!r} and {context.before[-1]!r} has the same form")
    if not half and after and after[0][:1].isalpha():
        link = re.split(r"(?<=['’])", after[0])[0]
        if link not in context.request.data["of_words"] and link.rstrip("'’") not in ("d", "dell"):
            raise DeclinedReading(f"a fraction before {after[0]!r}, which is not a form of di")
        noun = after[1] if link.rstrip("'’") in ("di", "d") and len(after) > 1 else ""
        if scale_link(noun) == "di" and noun not in unit_nouns(context.request.variety.tag):
            raise DeclinedReading(f"a fraction before di and {noun!r}, a noun with no article that is no unit")
    word = after[0] if after and after[0].isalpha() and after[0].islower() else ""
    if not half or not word or word in context.request.data["half_links"] or fields["sign"]:
        return core_speak_fraction(span, context)
    gender = counted_noun(word, context.request)
    if gender is None:
        raise DeclinedReading("1/2 before a word that is not in the noun list")
    return "mezza" if gender == F.value else "mezzo"


def speak_ordinal(span: Span, context: SpanContext) -> str:
    """The marker gives the gender of the ordinal. After a mark of `noun_ordinal_marks` the ordinal agrees with the
    noun that follows: "3° piano" reads "terzo piano"."""
    request = context.request
    marker, word = span.fields["marker"], context.after[0] if context.after else ""
    gender = request.data["ordinal_marks"].get(marker) or counted_noun(word, request) or M.value
    return SPELLER.ordinal(span.fields["digits"], Features(gender=GrammaticalGender(gender)), request)


def fill(pattern: str, words: str) -> str:
    """A CLDR unit pattern with its number words, with no space after an elided "un'"."""
    return pattern.replace("{0} ", words) if words.endswith("'") else pattern.replace("{0}", words)


def speak_measure(span: Span, context: SpanContext) -> str:
    """The last amount agrees with the unit, by the noun list or else by the CLDR gender of the unit: "un chilometro",
    "un'ora", "un miglio all'ora". A scale word takes "di": "un milione di chilometri"."""
    request = context.request
    if span.fields["relation"] == "unit_first":
        name = unit_reading(request, span.fields["unit"], "other")[0].replace("{0}", "").strip()
        return f"{name} {plain_amount(span.fields['amount'], request)}"
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    if not span.fields["unit"]:
        return " ".join(plain_amount(a, request) for a in amounts)
    pattern, gender = unit_reading(request, span.fields["unit"], plural_category(request, written_amount(amounts[-1])))
    noun = pattern.replace("{0}", "").split()[0]
    gender = noun_genders().get(noun) or gender
    read = [plain_amount(a, request) for a in amounts[:-1]] + [amount_before(amounts[-1], noun, gender, request)]
    words = (" " if span.fields["relation"] == "range" else f" {request.data['dimension_word']} ").join(read)
    if pattern.startswith("{0} ") and words.split()[-1] in scale_words():
        words += " di"
    return fill(pattern, words)


def speak_money(span: Span, context: SpanContext) -> str:
    """The amount and the currency name in the plural category of the amount: "quindici euro", "un euro". 1 takes
    the gender of the first word of the name in the noun list: "una sterlina britannica". A scale word comes between
    them, with "di": "due milioni di euro". Two decimals are the minor unit, when the currency names one: "dieci
    euro e cinquanta centesimi". Other decimals read as a decimal number: "uno virgola cinque euro"."""
    request = context.request
    fields = span.fields
    currency = currency_table(request)[fields["currency"]]
    amount = FrozenMap({**fields["amount"], "sign": ""})
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if fields["scale"]:
        scale = request.data["scales"][fields["scale"]]
        words = f"{amount_before(amount, scale, M.value, request)} {scale} di {currency_name(currency, 'other')}"
    elif fraction and not (len(fraction) == 2 and "minor" in currency):
        category = plural_category(request, written_amount(amount))
        words = f"{plain_amount(amount, request)} {currency_name(currency, category)}"
    elif fraction and int(fraction):
        cents = str(int(fraction))
        minor = _counted(cents, currency["minor"][plural_category(request, cents)], request,
                         currency["minor"].get("gender"))
        words = minor if bounded_integer(integer) == 0 else f"{_currency_amount(integer, currency, request)} e {minor}"
    else:
        words = _currency_amount(integer, currency, request)
    return signed(words, fields["amount"]["sign"], request)


def _counted(digits: str, name: str, request: Request, gender: str | None = None) -> str:
    """A whole number before a noun phrase of the given gender, or else of the gender of its first word in the noun
    list."""
    amount = FrozenMap({"integer": digits, "fraction": "", "sign": ""})
    noun = name.split()[0]
    return before_noun(amount_before(amount, noun, gender or noun_genders().get(noun), request), name)


def _currency_amount(integer: str, currency: FrozenMap, request: Request) -> str:
    return _counted(integer, currency_name(currency, plural_category(request, integer)), request)


def title_gender(text: str, position: int, data: FrozenMap) -> str:
    """The gender of the noun phrase that ends at the title at text[position:]: "feminine", "masculine", "" when the
    words before the title give no gender, or "kept" when they disagree or may not belong to the title. The walk back
    from the title, inside its line, steps over the words of `possessives` and `title_adjectives`. A determiner of
    `feminine_determiners` or `masculine_determiners` gives the gender, and an adjective of another gender makes it
    "kept", as `Lo nota Prof. Rossi`, where "nota" is a verb. Where the walk reaches the start of the line, the words
    are a letter heading, and the adjectives give the gender (Accademia della Crusca, consulenza 33625: "Egregia
    dottoressa Rossi"), or "kept" when they disagree. Where another word stops the walk, as "mattina" in `Questa mattina
    Prof. Rossi`, an adjective of one gender makes it "kept", because the word may be a verb, as "nota" in `Come nota
    Prof. Rossi`."""
    line = text[text.rfind("\n", 0, position) + 1:position]
    adjectives: set[str] = set()
    determiner = None
    stopped = False
    for word in reversed(re.findall(r"[^\W\d_]+['’]?|[^\w\s]", line)):
        lower = word.lower().replace("’", "'")
        if lower in data["title_adjectives"]:
            adjectives.add(data["title_adjectives"][lower])
        elif lower not in data["possessives"]:
            if lower in data["feminine_determiners"]:
                determiner = F.value
            elif lower in data["masculine_determiners"]:
                determiner = M.value
            elif lower not in data["label_determiners"]:
                stopped = True
            break
    gendered = adjectives - {"both"}
    if determiner:
        return determiner if gendered <= {determiner} else "kept"
    if stopped:
        return "kept" if gendered else ""
    return "kept" if len(gendered) > 1 else next(iter(gendered), "")


ROMAN = re.compile("M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})")


def guard_holds(condition: str, text: str, span: Span, request: Request) -> bool:
    """Whether one condition of `abbreviation_guards` holds at the abbreviation: `digit`, `roman` and `year` for the
    word after it, `colon` for a colon right after it, `after_digit`, `after_ordinal`, `after_bracket`,
    `after_month` and `after:<word>` for what comes before it."""
    before = text[:span.start]
    rest = text[span.end:].lstrip(" ")
    word = "".join(takewhile(str.isalnum, rest))
    spaced = before.endswith(" ")
    if condition == "digit":
        return rest[:1].isdigit()
    if condition == "roman":
        return bool(word) and ROMAN.fullmatch(word) is not None and rest[len(word):len(word) + 1] not in (".", "'", "’")
    if condition == "year":
        return len(word) == 4 and word.isdigit()
    if condition == "colon":
        return text[span.end:span.end + 1] == ":"
    if condition == "after_digit":
        return spaced and before[-2:-1].isdigit()
    if condition == "after_ordinal":
        return spaced and before[-2:-1] in (*request.data["ordinal_marks"], *request.data["noun_ordinal_marks"])
    if condition == "after_bracket":
        return before[-1:] in ("(", "[")
    if condition == "after_month":
        return word_before(text, span.start).lower() in month_names(request.variety.tag)
    return word_before(text, span.start).lower() == condition.removeprefix("after:")


@dataclass(frozen=True)
class Abbreviation(CoreAbbreviation):
    """The abbreviations of the core. The recognizer name of a title of `feminine_titles` ends in the gender of
    `title_gender`, and a title whose gender is "kept" stays as written. A key of `abbreviation_guards` reads only
    where one of its conditions holds."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for span in super().find(text, tokens, request):
            conditions = data["abbreviation_guards"].get(span.fields["key"])
            if conditions and not any(guard_holds(condition, text, span, request) for condition in conditions):
                continue
            if span.fields["key"] in data["feminine_titles"]:
                gender = title_gender(text, span.start, data)
                span = replace(span, recognizer=f"{self.name}:{gender}", keep=gender == "kept")
            yield span


def speak_abbreviation(span: Span, context: SpanContext) -> str:
    """A mark of `DimensionMark` reads the `dimension_word`. A run of codes of `LetterCode` reads the name of each letter and the number. The full word of the abbreviation, with a capital where a clause starts. A title of `feminine_titles` whose
    recognizer name ends in the feminine gender reads its feminine word: "la prof. Gallo" reads "la professoressa
    Gallo"."""
    request = context.request
    data = request.data
    key = span.fields["key"]
    if span.recognizer == DimensionMark.name:
        return data["dimension_word"]
    if span.recognizer == GluedDimension.name:
        return f" {data['dimension_word']} ".join(SPELLER.cardinal(part, Features(), request)
                                                  for part in re.split("[^0-9]+", key))
    if span.recognizer == LetterCode.name:
        bare = request.params.letter_code == "letters"
        return " ".join((letter.lower() if bare else data["letter_names"][letter.lower()]) if letter
                        else zero_padded(digits, request) for letter, digits in CODE_PART.findall(key))
    if span.recognizer == f"{Abbreviation.name}:{F.value}":
        return data["feminine_titles"][key]
    word = next(data[table][key] for table in ("titles", "abbreviations", "number_abbreviations")
                if data[table].get(key) is not None)
    return word[0].upper() + word[1:] if not context.before else word


def speak_date(span: Span, context: SpanContext) -> str:
    """A date of `DateNumbers` reads as its three numbers, in the order written. Other dates read the words of
    chronologia: "primo maggio duemilaventiquattro". A span whose recognizer name ends in
    `:elided` reads day 1 as "uno": "uno maggio"."""
    fields = span.fields
    if span.recognizer == DateNumbers.name:
        request = context.request
        parts = {"D": lambda: SPELLER.cardinal(str(int(fields["day"])), Features(), request),
                 "M": lambda: zero_padded(fields["month"], request), "Y": lambda: zero_padded(fields["year"], request)}
        return " ".join(parts[letter]() for letter in fields["written_order"])
    try:
        reading = parsers.spoken_date(context.request.variety.tag, day=fields["day"], month=fields["month"],
                                      year=fields["year"])
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no date {fields['day']}/{fields['month']}: {error}") from error
    if span.recognizer.endswith(":elided"):
        return f"{SPELLER.cardinal('1', Features(), context.request)} {reading.split(' ', 1)[1]}"
    return reading


def speak_time(span: Span, context: SpanContext) -> str:
    """The time words of chronologia: "tredici e quarantacinque". A whole hour 0 or 12 reads "mezzanotte" or
    "mezzogiorno", unless the word before it is a word of `time_articles` with no form for that hour, as "le". The
    word of `time_articles` that `Clock` puts in the `prefix` field takes the form of its entry: "alle 12:00" reads "a
    mezzogiorno" and "alle 1:30" "all'una e trenta"."""
    fields, request = span.fields, context.request
    hour, minute = day_hour(fields["hour"], fields["period"]), fields["minute"]
    word = fields["prefix"].strip()
    before = word or (context.before[-1] if context.before else "")
    forms = request.data["time_articles"].get(before.lower())
    named = minute == 0 and not fields["second"] and hour in (0, 12) and (forms is None or str(hour) in forms)
    try:
        if named:
            reading = parsers.spoken_time(request.variety.tag, hour, clock="12h", period=True)
        else:
            reading = parsers.spoken_time(request.variety.tag, hour, minute)
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no time {hour}:{minute:02}: {error}") from error
    if not word:
        return reading
    if word[-1] in ELISION_MARKS:
        return word + reading
    article = request.data["time_articles"][word.lower()][str(hour)]
    article = article[0].upper() + article[1:] if word[0].isupper() else article
    return article + reading if article.endswith("'") else f"{article} {reading}"


@dataclass(frozen=True)
class BeforeWord:
    """A whole number and one space before a lowercase word that ends the word. For 1, the recognizer name of each span
    ends in a role:
    `label` after a label abbreviation or a noun of `label_nouns` (`art. 1`, `numero 1`), after another label noun
    before a word that it does not count (`binario 1`, `Formula 1 è`), after a number and a word of `score_words`
    (`2 a 1`), before a word of `score_words` (`1 a 0`, `1 su 3`, `1 contro tutti`), a preposition that no
    article comes before, and after an elided article, a letter and an apostrophe (`dall'1 al 5`, `nell'1 per
    cento`): "uno";
    `noun` before a noun that it counts: the article of the noun, "un anno", "uno zaino", "una gatta", "un'ora";
    `pronoun` before a word of `partitive_words`: "uno di loro", "una delle città";
    `article` before another word: the masculine article form, "un altro", "uno strano";
    `capital` before a word with a capital that is no label, as a name or a unit symbol that the file does not list:
    "un", as in `con 1 Airbus` and `fino a 1 Gbps`.
    Before a word of `kept_links`, as in `tra 1 e 2 ore`, 1 stays as written: its noun comes later. A number of
    another value whose words end in a scale word takes the role `scale` before a noun of the list or its plural:
    "due milioni di persone", "due milioni di abitanti". Before a word that neither list holds, as `2.000.000
    follower`, it stays as written."""
    name: str = "before_word"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for number in numbers_in(text, request):
            if (number.sign or number.fraction is not None or not text.startswith(" ", number.end)
                    or (number.start and is_word_char(text[number.start - 1]))):
                continue
            word = "".join(takewhile(str.isalpha, text[number.end + 1:]))
            if not word:
                continue
            rest = text[number.end + 1 + len(word):]
            if rest[:1] and is_word_char(rest[0]):
                continue
            end, keep = number.end, False
            if number.integer != "1" or number.end - number.start != 1:
                if (not word.islower() or word in data["scales"] or word in data["label_determiners"]
                        or word in data["partitive_words"] or rest[:1] in ("'", "’") or (link := scale_link(word)) == ""
                        or not ends_in_scale_word(number.integer, request)):
                    continue
                role, keep = "scale", link is None
            elif (word in data["score_words"] or after_score(text, number.start, request)
                  or (text[number.start - 1:number.start] in ("'", "’")
                      and is_word_char(text[number.start - 2:number.start - 1] or " "))
                  or word_before(text, number.start).lower() in {*data["label_abbreviations"], *data["label_nouns"]}
                  or (is_label(text, number.start, request) and not counts_after_label(word, rest, request))):
                role = "label"
            elif not word.islower():
                role = "capital"
            elif word in data["kept_links"]:
                role, keep = "label", True
            elif word in data["partitive_words"]:
                role = "pronoun"
            elif (gender := counted_noun(word, request)) is not None:
                role = "noun"
                end += gender == F.value and elides(word)
            else:
                role = "article"
            yield Span(number.start, end, Form.CARDINAL,
                       FrozenMap({"digits": number.integer, "sign": "", "lead": "", "prefix": "", "suffix": "",
                                  "script": number.script}), recognizer=f"{self.name}:{role}", keep=keep)


def may_be_clock(number: Number) -> bool:
    """Whether a number with two decimals may be a clock time: an hour up to 24 and two digits up to 59."""
    return (number.fraction is not None and len(number.fraction) == 2 and int(number.fraction) <= 59
            and len(number.integer) <= 2 and int(number.integer or "0") <= 24)


@dataclass(frozen=True)
class KeptDecimal:
    """In a variety with `keep_decimals`, a number with a decimal point that may be another form stays as written, also
    in an amount, a measure or a percentage: three digits after the point, as in `1.000`, may be a thousands group,
    and a letter right after the digits, as in `802.11g`, makes a name. With `clock`, a number that no amount,
    measure or percentage claims stays as written when it may be a clock time, as `8.00` and `12.30`: an hour up to
    24 and two digits up to 59."""
    name: str = "kept_decimal"
    form: Form = Form.DECIMAL
    clock: bool = False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.data.get("keep_decimals"):
            for number in numbers_in(text, request):
                if number.fraction is None:
                    continue
                if may_be_clock(number) if self.clock else (
                        len(number.fraction) == 3 or (number.end < len(text) and text[number.end].isalpha())):
                    yield Span(number.start, number.end, Form.DECIMAL, number.amount(), recognizer=self.name,
                               keep=True)


@dataclass(frozen=True)
class KeptCommaTime:
    """A number with a decimal comma right after a word of `time_words`, as `ore 15,00` and `dalle ore 8,30`, stays
    as written when it may be a clock time. A clock time reads only with a mark of `clock_marks`, and no source gives
    the comma as a mark of the clock."""
    name: str = "kept_comma_time"
    form: Form = Form.DECIMAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in numbers_in(text, request):
            if (may_be_clock(number) and text[number.end - 3] == ","
                    and word_before(text, number.start).lower() in request.data["time_words"]):
                yield Span(number.start, number.end, Form.DECIMAL, number.amount(), recognizer=self.name, keep=True)


@dataclass(frozen=True)
class KeptApostrophe:
    """An acute accent (U+00B4) or a grave accent (U+0060) next to a letter stays as written: Italian writes an accent
    on its vowel, never as a mark of its own, so the mark stands for the apostrophe of an elision or a truncation, as
    in `l´Italia` or `Fra´ Giuseppe`, or for a quotation mark, as in `´Umbertì´`."""
    name: str = "kept_apostrophe"
    form: Form = Form.SYMBOL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in re.finditer(r"(?<=[^\W\d_])[´`]|[´`](?=[^\W\d_])", text):
            yield Span(match.start(), match.end(), Form.SYMBOL, FrozenMap({"symbol": match[0]}),
                       recognizer=self.name, keep=True)


@dataclass(frozen=True)
class KeptSign:
    """A sign of `sign_words` right after an opening bracket, then one space and a decimal or a number with a mark
    after it, as in `(- 2,8%)`, stays as written with the number and the form that the number starts: the space parts
    the sign from the number, so the sign may be a minus or a dash. So does a whole number with one word or symbol
    after it and before the closing bracket, as in `(- 9 km)`. A whole number alone, as in `(+ 2)`, reads."""
    name: str = "kept_sign"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        signs = "".join(request.data["sign_words"]) + "−"
        for match in re.finditer(rf"\(([{re.escape(signs)}]) ([0-9]+(?:[.,][0-9]+)*)", text):
            end = match.end()
            while end < len(text) and not text[end].isspace() and text[end] not in ")]":
                end += 1
            end = match.start(1) + len(text[match.start(1):end].rstrip(".,;:!?"))
            if end == match.end() and match[2].isdigit():
                measure = WORD_BEFORE_BRACKET.match(text, end)
                if measure is None:
                    continue
                end = measure.end() - 1
            yield Span(match.start(1), end, Form.CARDINAL,
                       FrozenMap({"digits": match[2], "sign": "", "lead": "", "prefix": "", "suffix": "",
                                  "script": "Latn"}), recognizer=self.name, keep=True)


@dataclass(frozen=True)
class PairOperand:
    """A slash pair, one space, an operator of `operators`, one space and a whole number, as in `3/6 + 2`: the pair
    stays as written, and the operator and the number read, "3/6 più due"."""
    name: str = "pair_operand"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in pair_operands(text):
            yield Span(match.start(3), match.end(), Form.CARDINAL,
                       FrozenMap({"digits": match[4], "sign": "", "lead": "", "prefix": "", "suffix": "",
                                  "script": "Latn"}), recognizer=f"{self.name}:{match[3][0]}")


@dataclass(frozen=True)
class KeptPair:
    """The slash pair of `PairOperand` stays as written."""
    name: str = "kept_pair"
    form: Form = Form.FRACTION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in pair_operands(text):
            yield Span(match.start(), match.end(2), Form.FRACTION,
                       FrozenMap({"whole": "", "numerator": match[1], "denominator": match[2], "sign": "", "prefix": "",
                                  "suffix": ""}), recognizer=self.name, keep=True)


@dataclass(frozen=True)
class DateNamed:
    """`25 dicembre`, `1 maggio`, `1° maggio`: a day, one space and a month name of chronologia. Only 1 takes
    the degree sign. A year after the month reads as a cardinal, which is the form of `spoken_year`. Day 1 after an
    elided article, as in `dall'1 maggio`, takes the recognizer name `date_named:elided`, and with the degree sign
    it stays as written."""
    name: str = "date_named"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        months = month_names(request.variety.tag)
        for number in numbers_in(text, request):
            if (number.sign or number.fraction is not None or number.end - number.start > 2
                    or (number.start and is_word_char(text[number.start - 1]))):
                continue
            end = number.end + (number.integer == "1" and text[number.end:number.end + 1] == "°")
            word = "".join(takewhile(str.isalpha, text[end + 1:])) if text.startswith(" ", end) else ""
            if word not in months:
                continue
            stop = end + 1 + len(word)
            day, month = int(number.integer), months.index(word) + 1
            if is_bounded(text, number.start, stop) and is_valid(None, month, day):
                elided = day == 1 and text[number.start - 1:number.start] in ("'", "’")
                yield Span(number.start, stop, Form.DATE,
                           FrozenMap({"year": None, "month": month, "day": day, "written_order": "DMY",
                                      "month_written": "name", "era": "", "prefix": "", "suffix": ""}),
                           recognizer=f"{self.name}:elided" if elided else self.name, keep=elided and end > number.end)


@dataclass(frozen=True)
class DateNumeric(CoreDateNumeric):
    """The numeric dates of the core. Day 1 after an elided article, as in `l'1/2/2003`, takes the recognizer name
    `date_numeric:elided`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            if span.fields["day"] == 1 and text[span.start - 1:span.start] in ("'", "’"):
                span = replace(span, recognizer=f"{self.name}:elided")
            yield span


DATE_NUMBERS = re.compile(r"([0-9]{1,4})([/.\- ])([0-9]{1,4})(?:([/.\- ])([0-9]{1,4}))?")
DATE_FIELDS = {"month_written": "digits", "era": "", "prefix": "", "suffix": ""}


def stands_alone(text: str, start: int, end: int) -> bool:
    """Whether text[start:end] has no word character on either side, no digit and separator before it and no
    separator and digit after it."""
    before, after = text[max(start - 2, 0):start], text[end:end + 2]
    return (is_bounded(text, start, end)
            and not (len(before) == 2 and before[0].isdigit() and before[1] in "/.,- ")
            and not (len(after) == 2 and after[0] in "/.,-" and after[1].isdigit()))


@dataclass(frozen=True)
class DateNumbers:
    """With `numeric_date="numbers"`, a date that reads as its numbers in the order written. The span keeps the
    numbers as written, in the fields `day`, `month` and `year`.

    - Three numbers that a full stop, a hyphen or a slash parts, in the order of `date_order`, with a 2-digit or a
      4-digit year: `08/04/2026`, `21.04.2026`, `8-4-26`.
    - Three numbers that a space parts, with a year of 1000 to 2999, as `09 6 2026`, unless a word of `no_date_words`
      comes before them or a space and a digit follow them, as in a telephone number.
    - A month of 2 digits and a year of 1000 to 2999, as `03/2026`.
    - A day and a month with no year, as `20-7`, after a word of `date_cues` or with a month that starts with
      `0`. A pair that a full stop parts needs the cue, because `alle 08.04` is a clock time. A pair of `kept_day_months`, a pair before a form of di of `of_words` and a pair before a word of
      `no_date_after`, a month name or a unit stay as written, as in `il 3/4 di litro`, `del 5-6 volte` and `del
      2-3 giugno`. A pair that a hyphen parts needs a cue of `date_cues_dash`."""
    name: str = "date_numbers"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.numeric_date != "numbers":
            return
        data, order = request.data, request.params.date_order
        for match in DATE_NUMBERS.finditer(text):
            first, sep, second, sep_after, third = match.groups()
            start, end = match.span()
            if sep_after != sep:
                third, end = None, match.end(3)
            if not stands_alone(text, start, end):
                continue
            if third is not None:
                parts = dict(zip(order, (first, second, third)))
                day, month, year = parts["D"], parts["M"], parts["Y"]
                if sep == " ":
                    year_fits = len(year) == 4 and 1000 <= int(year) <= 2999 and not text[end:end + 2].strip().isdigit()
                    year_fits = year_fits and word_before(text, start).lower() not in data["no_date_words"]
                else:
                    year_fits = len(year) in (2, 4)
                valid = year_fits and len(day) <= 2 and len(month) <= 2 and is_valid(None, int(month), int(day))
                written = order
            elif sep == " ":
                continue
            elif len(first) == 2 and len(second) == 4:
                day, month, year, written = "", first, second, "MY"
                valid = 1 <= int(month) <= 12 and 1000 <= int(year) <= 2999
            elif len(first) <= 2 and len(second) <= 2:
                written = order.replace("Y", "")
                parts = dict(zip(written, (first, second)))
                day, month, year = parts["D"], parts["M"], ""
                after = text[end:].split(" ", 2)
                of_phrase = len(after) == 3 and not after[0] and after[1] in data["of_words"] and after[2][:1].isalpha()
                symbols = (*data["unit_symbols"], *data["unit_aliases"])
                rest = text[end + text.startswith(" ", end):].lower()
                counted = any(rest.startswith(word) and not rest[len(word):len(word) + 1].isalpha()
                              for word in after_date_words(request.variety.tag, tuple(data["no_date_after"]), symbols))
                cues = data["date_cues_dash"] if sep == "-" else data["date_cues"]
                cued = sep != "." and month[0] == "0" and len(month) == 2 or cue_before(text, start).lower() in cues
                valid = (is_valid(None, int(month), int(day)) and cued and not of_phrase and not counted
                         and match[0] not in data["kept_day_months"])
            else:
                continue
            if valid:
                yield Span(start, end, Form.DATE,
                           FrozenMap({"year": year, "month": month, "day": day, "written_order": written,
                                      **DATE_FIELDS}), recognizer=self.name)


ALNUM_RUN = re.compile("[A-Za-z0-9]+")
CODE_PART = re.compile("([A-Za-z])|([0-9]+)")
CODE_TAIL = re.compile(",[0-9]{1,2}")
CODE_GAPS = (" - ", "- ", " -", "-", " ")


def is_letter_code(run: str) -> bool:
    """Whether the run is single letters and digit runs, with at least one of each: `A4`, `3D`, `B2B`, `H1N1`."""
    digits = [char.isdigit() for char in run]
    return any(digits) and not all(digits) and all(a or b for a, b in zip(digits, digits[1:]))


def joins_numbers(code: str, marks: frozenset[str]) -> bool:
    """Whether the code is a digit run, one letter of `marks` and a digit run, as `15h30` and `3x2`."""
    head = code.rstrip("0123456789")
    return len(head) < len(code) and len(head) > 1 and head.lstrip("0123456789") in marks


ADDRESS_MARKS = frozenset("#@_/\\")
ADDRESS_STOPS = frozenset(".:")


def in_address(text: str, start: int, end: int) -> bool:
    """Whether text[start:end] is part of an e-mail address, a link, a hex colour, a hashtag or a name with `_`."""
    before, after = text[start - 1:start], text[end:end + 1]
    return (before in ADDRESS_MARKS or after in ADDRESS_MARKS
            or before in ADDRESS_STOPS and text[start - 2:start - 1].isalnum()
            or after in ADDRESS_STOPS and text[end + 1:end + 2].isalnum())


@dataclass(frozen=True)
class LetterCode:
    """With `letter_code="names"` or `"letters"`, a token of single letters and digit runs, as `L4`, `3D`, `B2B` and
    `b800`, as words of its own, and a run of such tokens that a hyphen or a space parts, as `L4-L5` and `l5 s1`. A
    token of a letter of `letter_code_letters` and 1 or 2 digits may take a comma and 1 or 2 digits more, as `L4,5`;
    any other token before a comma and a digit stays as written, and so does a token that belongs to an e-mail
    address, a link, a hex colour, a hashtag or a name with `_`. A digit run, a letter of `unit_symbols` or
    `dimension_marks`, and a digit run stay as written, as `15h30` and `3x2`. The span keeps the run as written in
    the field `key`."""
    name: str = "letter_code"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.letter_code == "written":
            return
        marked = frozenset(request.data["letter_code_letters"])
        joiners = frozenset((*request.data["unit_symbols"], *request.data["dimension_marks"]))
        run = None
        for match in ALNUM_RUN.finditer(text):
            start, end = match.span()
            code = match[0]
            if not is_letter_code(code) or joins_numbers(code, joiners):
                continue
            tail = CODE_TAIL.match(text, end)
            if tail and len(code) <= 3 and code[0].lower() in marked and code[1:].isdigit():
                end = tail.end()
            if (not is_bounded(text, start, end) or in_address(text, start, end)
                    or text[end:end + 1] == "," and text[end + 1:end + 2].isdigit()):
                continue
            if run and text[run[1]:start] in CODE_GAPS:
                run = run[0], end
                continue
            if run:
                yield self.span(text, *run)
            run = start, end
        if run:
            yield self.span(text, *run)

    def span(self, text: str, start: int, end: int) -> Span:
        return Span(start, end, Form.ABBREVIATION, FrozenMap({"key": text[start:end]}), recognizer=self.name)


UNIT_RANGE = re.compile("[0-9]+(?:[.,][0-9]+)*[-–][0-9]+(?:[.,][0-9]+)*")
DOT_DECIMAL = re.compile("[0-9]+[.][0-9]+")


@dataclass(frozen=True)
class UnitRange:
    """Two numbers that a hyphen or an en dash joins with no space, and a unit after one space, as `2-3 mm`: a
    measure whose numbers read one after the other and whose unit agrees with the second. A word of `range_words` or
    the plural name of a unit symbol after the pair, as `2-3 giorni`, stays as written and the numbers read one after
    the other. A pair with no unit or word, a third number, a sign before the pair and a letter or a digit that
    touches the pair stay as written."""
    name: str = "unit_range"
    form: Form = Form.MEASURE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        gaps = tuple(gap for gap in number_gaps(request.data) if gap)
        for match in UNIT_RANGE.finditer(text):
            start, end = match.span()
            if not stands_alone(text, start, end) or start and text[start - 1] in "-–+−":
                continue
            ends = [numbers_in(part, request) for part in re.split("[-–]", match[0])]
            if any(len(found) != 1 or found[0].sign for found in ends):
                continue
            low, high = ends[0][0], ends[1][0]
            unit = unit_after_number(text, end, high.fraction is not None, request, gaps)
            if unit is not None:
                symbol, stop, suffix = unit
                yield Span(start, stop, Form.MEASURE,
                           FrozenMap({"amount": (low.amount(), high.amount()), "relation": "range", "unit": symbol,
                                      "prefix": "", "suffix": suffix}), recognizer=self.name)
            elif self.reads_word(text, end, request):
                yield Span(start, end, Form.MEASURE,
                           FrozenMap({"amount": (low.amount(), high.amount()), "relation": "range", "unit": "",
                                      "prefix": "", "suffix": ""}), recognizer=self.name)

    @staticmethod
    def reads_word(text: str, end: int, request: Request) -> bool:
        """Whether one space and a word of `range_words` or the plural name of a unit symbol follow text[:end]."""
        word = "".join(takewhile(str.isalpha, text[end + 1:])) if text.startswith(" ", end) else ""
        if not word or not is_bounded(text, end + 1, end + 1 + len(word)):
            return False
        symbols = (*request.data["unit_symbols"], *request.data["unit_aliases"])
        return word in request.data["range_words"] or any(
            unit_reading(request, symbol, "other")[0] == f"{{0}} {word}" for symbol in symbols)


@dataclass(frozen=True)
class DotDecimal:
    """With `decimal_fraction="number"`, `3.4` reads as `3,4` does, where the point is no decimal mark of the
    variety. With `measure`, the recognizer reads such a number and the unit after it, as `3.4 mm`. Three digits
    after the point may be a thousands group, and a first group with a leading zero or a digit after a space may be
    part of a telephone number, so each stays as written. So do a pair with a sign of `symbols` after it, a pair
    after a currency sign (not a currency word), a pair after a word of `date_cues` or `version_words`, a section
    number at the start of a line before a capital letter, and a number that a letter, a digit or another group of
    digits touches."""
    name: str = "dot_decimal"
    form: Form = Form.DECIMAL
    measure: bool = False

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.decimal_fraction != "number":
            return
        parsed = {number.start for number in numbers_in(text, request) if number.fraction is not None}
        for match in DOT_DECIMAL.finditer(text):
            start, end = match.span()
            integer, fraction = match[0].split(".")
            number = Number(start, end, "", integer, fraction, "Latn")
            if (start in parsed or len(fraction) == 3 or len(integer) > 1 and integer[0] == "0"
                    or text[end:end + 1] == " " and text[end + 1:end + 2].isdigit() or not stands_alone(text, start, end)):
                continue
            unit = unit_after_number(text, end, True, request)
            if self.measure:
                if unit is not None:
                    symbol, stop, suffix = unit
                    yield Span(start, stop, Form.MEASURE,
                               FrozenMap({"amount": number.amount(), "relation": "", "unit": symbol, "prefix": "",
                                          "suffix": suffix}), recognizer=self.name)
                continue
            sign = start
            while sign and text[sign - 1] in " \u00a0":
                sign -= 1
            before = text[sign - 1] if sign else ""
            heading = not text[:start].rsplit("\n", 1)[-1].strip(" \t") and text.startswith(" ", end) \
                and text[end + 1:end + 2].isupper()
            cue = cue_before(text, start).lower()
            if (unit is None and text[end:].lstrip(" \u00a0")[:1] not in request.data["symbols"] and not heading
                    and request.data["symbols"].get(before) != "money"
                    and cue not in request.data["date_cues"] and cue not in request.data["version_words"]):
                yield Span(start, end, Form.DECIMAL, number.amount(), recognizer=self.name)


@dataclass(frozen=True)
class DimensionMark:
    """A mark of `dimension_marks` with one space on each side, between two numbers or two measures, as in
    `3 cm x 2 cm` and `3 x 2`: it reads as the `dimension_word`. A mark with no number or measure on one side, as in
    `raggi x`, stays as written."""
    name: str = "dimension_mark"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        numbers = numbers_in(text, request)
        ends = {number.end for number in numbers}
        ends.update(span.end for measure in (SHARED["measure"], SHARED["word_measure"])
                    for span in measure.find(text, tokens, request))
        starts = {number.start for number in numbers}
        for mark in request.data["dimension_marks"]:
            for match in re.finditer(f" {re.escape(mark)} ", text):
                if match.start() in ends and match.end() in starts:
                    yield Span(match.start() + 1, match.end() - 1, Form.ABBREVIATION, FrozenMap({"key": mark}),
                               recognizer=self.name)


@lru_cache(maxsize=4)
def glued_dimension_pattern(marks: tuple[str, ...]) -> re.Pattern:
    """Two or more digit runs that a mark of `dimension_marks` joins with no space."""
    mark = "|".join(re.escape(mark) for mark in marks)
    return re.compile(f"[0-9]+(?:(?:{mark})[0-9]+)+")


@dataclass(frozen=True)
class GluedDimension:
    """`10x15`, `10×15x20`: digit runs that a mark of `dimension_marks` joins, with no unit, read with the
    `dimension_word`. A run with a leading zero, as in `0x10` and `007x3`, a letter or a sign that touches the
    pair, as in `a3x2`, `1920x1080p` and `10-15x20`, and a decimal next to it stay as written."""
    name: str = "glued_dimension"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in glued_dimension_pattern(tuple(request.data["dimension_marks"])).finditer(text):
            start, end = match.span()
            parts = re.split("[^0-9]+", match[0])
            if (stands_alone(text, start, end) and not any(part[0] == "0" and len(part) > 1 for part in parts)
                    and parts[0] != "0" and all(bounded_integer(part) is not None for part in parts)):
                yield Span(start, end, Form.ABBREVIATION, FrozenMap({"key": match[0]}),
                           recognizer=self.name)


@dataclass(frozen=True)
class DateDayMonth:
    """`il 13/11`, `dal 22/02`, `al 25/12`: a day above 12, a slash and a month 1 to 12 right after a word of
    `date_words`, a definite article or a preposition joined with one, read as a date with no year. A day of 12 or
    below may be a fraction, a time signature, a day range or a rating (`Il 3/4 è una frazione`, `il 4/4`, `del 3/4
    luglio`, `il 5/10 in pagella`), so in that place a pair with such a day stays as written, and so does a pair of
    `kept_day_months`, as `24/7`. Before a form of di of `of_words` and a word, as in `il 31/12 del quinto anno`, the
    pair stays as written too."""
    name: str = "date_day_month"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in re.finditer(r"(?<![0-9/])([0-9]{1,2})/([0-9]{1,2})(?![0-9/])", text):
            start, end = match.span()
            word = cue_before(text, start)
            day, month = int(match[1]), int(match[2])
            after = text[end:].split(" ", 2)
            kept = (day <= 12 or match[0] in request.data["kept_day_months"]
                    or (text.startswith(" ", end) and len(after) == 3 and after[1] in request.data["of_words"]
                        and after[2][:1].isalpha()))
            if (word.lower() in request.data["date_words"] and is_bounded(text, start, end)
                    and is_valid(None, month, day)):
                yield Span(start, end, Form.DATE,
                           FrozenMap({"year": None, "month": month, "day": day, "written_order": "DMY",
                                      "month_written": "digits", "era": "", "prefix": "", "suffix": ""}), recognizer=self.name,
                           keep=kept)


ELISION_MARKS = "'\u2019"
_ELIDED_ONE = re.compile("[A-Za-z]+['\u2019]1[:.][0-9][0-9]")


@dataclass(frozen=True)
class Clock(TimeClock):
    """The clock times of the core, with `:` or `.` between the hour and the minutes and a word of `time_words`
    before them. A word of `time_articles` with a form for the hour, right before a whole hour 0 or 12 or before the
    hour 1, joins the span with its space in the field `prefix`: `alle 12:00`, `alle 1:30`. The elided form of the
    hour 1 in `time_articles`, written onto the digit with `'` or `’`, is evidence by itself and joins the span with
    no space, as in `È l'1:30` and `all’1.15`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        elided = {forms["1"].lower() for forms in request.data["time_articles"].values() if "1" in forms}
        for match in _ELIDED_ONE.finditer(fold_digits(text)):
            start, end = match.span()
            word = match.group()[:match.group().index("1")]
            if ((start and is_word_char(text[start - 1])) or (end < len(text) and is_word_char(text[end]))
                    or word[:-1].lower() + "'" not in elided or int(match.group()[-2:]) > 59):
                continue
            yield Span(start, end, Form.TIME,
                       FrozenMap({"hour": 1, "minute": int(match.group()[-2:]), "second": None, "period": None,
                                  "prefix": text[start:start + len(word)], "suffix": ""}), recognizer=self.name)
        for span in super().find(text, tokens, request):
            fields = span.fields
            hour = day_hour(fields["hour"], fields["period"])
            word = word_before(text, span.start)
            forms = request.data["time_articles"].get(word.lower(), {})
            if str(hour) in forms and (hour == 1 or (fields["minute"] == 0 and not fields["second"])):
                yield replace(span, start=span.start - len(word) - 1,
                              fields=FrozenMap({**fields, "prefix": text[span.start - len(word) - 1:span.start]}))
            else:
                yield span


@dataclass(frozen=True)
class ZeroPadded:
    """With `leading_zeros="digits"`, a run of 2 to 4 digits that starts with `0` and that no mark joins to another
    digit, as `06` in `il 06 del mese`. By default such a run stays as written."""
    name: str = "zero_padded"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        if request.params.leading_zeros != "digits":
            return
        for number in numbers_in(text, request):
            written = text[number.start:number.end]
            if written.isdecimal() and 2 <= len(written) <= 4 and written[0] == "0" \
                    and is_bounded(text, number.start, number.end):
                yield Span(number.start, number.end, Form.CARDINAL,
                           FrozenMap({"digits": written, "sign": "", "lead": "", "prefix": "", "suffix": "",
                                      "script": number.script}), recognizer=self.name)


@dataclass(frozen=True)
class Ordinal:
    """`1º`, `2ª`: a whole number and a marker of the `ordinal_marks` table, with no full stop between them. A mark
    of `noun_ordinal_marks` makes an ordinal only before one space and a noun of `ordinal_nouns`, as in `3° piano`
    and `21° secolo`: in other places it is the degree sign of an angle or a coordinate, as in `46° nord`."""
    name: str = "ordinal"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        for number in numbers_in(text, request):
            if number.sign or number.fraction is not None or (number.start and is_word_char(text[number.start - 1])):
                continue
            marker = text[number.end:number.end + 1]
            if marker in data["noun_ordinal_marks"]:
                word = "".join(takewhile(str.isalpha, text[number.end + 2:]))
                noun = text.startswith(" ", number.end + 1) and word in data["ordinal_nouns"]
                marker = marker if noun else ""
            if marker in (*data["ordinal_marks"], *data["noun_ordinal_marks"]) \
                    and is_bounded(text, number.start, number.end + 1):
                yield Span(number.start, number.end + 1, Form.ORDINAL,
                           FrozenMap({"digits": number.integer, "marker": marker, "prefix": "", "suffix": "",
                                      "script": number.script}), recognizer=self.name)


LANGUAGE = LanguageSpec(
    code="it",
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], DateNumbers(), Telephone(declines=True, plans=PLANS), KeptSign(), DateNamed(), DateDayMonth(),
                 DateNumeric(), Clock(), Telephone(plans=PLANS), KeptDecimal(), SHARED["money"],
                 SHARED["kept_money"], SHARED["percent"], UnitRange(), DotDecimal(name="dot_measure", form=Form.MEASURE, measure=True),
                 SHARED["measure"],
                 SHARED["word_measure"], UnitFirstMeasure(stop=True),
                 KeptPair(), PairOperand(), SHARED["expression"], DimensionMark(), GluedDimension(), SHARED["fraction"],
                 Ordinal(), SHARED["roman"], Abbreviation(), LetterCode(), KeptDecimal(name="kept_clock", clock=True),
                 KeptCommaTime(),
                 DotDecimal(), SHARED["decimal"], BeforeWord(), ZeroPadded(), SHARED["cardinal"], SHARED["emoji"], KeptApostrophe(),
                 SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.DATE: speak_date, Form.TIME: speak_time, Form.MONEY: speak_money,
        Form.PERCENT: speak_percent, Form.MEASURE: speak_measure, Form.EXPRESSION: speak_expression,
        Form.FRACTION: speak_fraction, Form.ORDINAL: speak_ordinal, Form.ROMAN: speak_roman,
        Form.ABBREVIATION: speak_abbreviation,
        Form.DECIMAL: speak_decimal, Form.CARDINAL: speak_cardinal, Form.SYMBOL: speak_symbol, Form.EMOJI: speak_emoji,
        Form.TELEPHONE: speak_telephone,
    },
    writers=("numtag", parsers.DATES),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER},
    attach=drop_affixes,  # the one prefix, a word of `time_articles` before a time, is a word of the time reading
    genders=frozenset({M, F}),
    default_gender=M,
    context_words=True,
    options={"date_order": frozenset({"DMY", "MDY", "YMD"}), "clock": frozenset({"24h"}),
             "default_gender": frozenset({"masculine", "feminine"}), "phone_regions": frozenset(PLANS),
             "leading_zeros": frozenset({"written", "digits"}), "numeric_date": frozenset({"date", "numbers"}),
             "letter_code": frozenset({"written", "names", "letters"}),
             "decimal_fraction": frozenset({"digits", "number"}), "punctuation": frozenset({"written", "spoken"})},
    not_applicable=frozenset(OPTIONS) - {"date_order", "clock", "default_gender", "phone_regions", *READING_OPTIONS},
)
