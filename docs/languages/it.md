# Italian

<!-- agent-hint
covers: what the Italian file reads, its varieties, options, sources and limits.
source: text2spoken/lang/it.py, tests/data/it.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/it.md`
see: fr.md, ../how-it-reads.md
-->

The file `text2spoken/lang/it.py` reads Italian. Its cardinals, ordinals, scale nouns and fractions come from the numtag writer, its decimals follow the CLDR RBNF `x.x` rule, and its dates and times from `chronologia`. The base install holds all of them.

## What it reads

The file reads cardinals, ordinals, decimals, fractions, percentages, expressions, Roman numerals, dates, times, telephone numbers, money, measures, titles, abbreviations, symbols, emoji and lexicon entries. The number 1 agrees with its noun when the file knows the gender of the noun: `un` or `uno` before a masculine noun, as the indefinite article, and `una` or `un'` before a feminine one. After a label noun, such as `pagina` or `il binario`, 1 is a label and reads `uno`. After a noun that a determiner makes a label, as `il binario` or `la gara`, it counts the next word only when that word is a CLDR unit name, as in `la gara 1 anno fa`, or a word of `label_counted_nouns`, such as `punto` and `volta`. A unit name that is also an adverb or a preposition, as `ora` ("now") or `secondo` ("according to"), counts too: `il percorso 1 ora circa` reads `un'ora circa`. Only a verb of `adverb_verbs`, such as `è` or `fa parte`, makes it the adverb: `il binario 1 ora è chiuso` reads `uno ora`. `secondo` before an article or a capital is the preposition, as in `il livello 1 secondo la scala`. Before a word with a capital, such as a name or a unit symbol that the file does not list, 1 reads `un`, as in `con 1 Airbus`. The genders come from a list of 59,654 Italian nouns, taken from the English Wiktionary, and from the CLDR unit names. A Roman numeral reads before `secolo` and after the name of a sovereign or pope in `roman_names`, such as `Paolo VI`. It reads as a masculine ordinal up to 39 (`XVII secolo`, "diciassettesimo secolo"; `Giovanni XXIII`, "Giovanni ventitreesimo"). Any other Roman numeral stays as written.

A Roman numeral also reads as an ordinal after a noun of a part of a work (`capitolo`, `volume`, `atto`, `scena`, `canto`, `articolo`, `sezione` and similar; `parte` is not one, because it also heads idioms such as `a parte X e Y`), and the ordinal agrees with the noun, as in the table below. A numeral that `e`, `o` or a comma joins to such a numeral takes the same noun, except a lone `I`, which can be an article: `capitolo I dati` stays as written. A lone numeral before a full stop and a capital letter (`capitolo V. Rossi`) stays.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Il Dr. Rossi ha 10 pazienti.` | `it-IT` | Il dottor Rossi ha dieci pazienti. |
| `La Sig.ra Verdi ha comprato 4 arance.` | `it-IT` | La signora Verdi ha comprato quattro arance. |
| `La Dott.ssa Neri lavora qui da 10 anni.` | `it-IT` | La dottoressa Neri lavora qui da dieci anni. |
| `Il Prof. Gallo ha 2 lezioni.` | `it-IT` | Il professor Gallo ha due lezioni. |
| `Il libro ha 21 pagine.` | `it-IT` | Il libro ha ventuno pagine. |
| `Arrivano tra 1 e 2 ore.` | `it-IT` | Arrivano tra una e due ore. |
| `Costa da 1 e 2 centesimi.` | `it-IT` | Costa da uno e due centesimi. |
| `Non ne voglio né 1 né 2.` | `it-IT` | Non ne voglio né uno né due. |
| `Chiamate il +39 06 1234 5678.` | `it-IT` | Chiamate il più tre nove zero sei uno due tre quattro cinque sei sette otto. |
| `Per informazioni chiama il 112.` | `it-IT` | Per informazioni chiama il uno uno due. |
| `Nel XVII secolo nacque.` | `it-IT` | Nel diciassettesimo secolo nacque. |
| `Fu Paolo VI a venire.` | `it-IT` | Fu Paolo sesto a venire. |
| `Leggi il capitolo IV oggi.` | `it-IT` | Leggi il capitolo quarto oggi. |
| `Leggi i capitoli IV e V.` | `it-IT` | Leggi i capitoli quarto e quinto. |
| `Riceverete 1 anno di abbonamento.` | `it-IT` | Riceverete un anno di abbonamento. |
| `Ho adottato 1 gatta.` | `it-IT` | Ho adottato una gatta. |
| `Porta 1 zaino.` | `it-IT` | Porta uno zaino. |
| `Ho 1 amica a Roma.` | `it-IT` | Ho un'amica a Roma. |
| `Ho visto 1 uomo.` | `it-IT` | Ho visto un uomo. |
| `Il binario 1 è chiuso.` | `it-IT` | Il binario uno è chiuso. |
| `Ha vinto la gara 1 anno fa.` | `it-IT` | Ha vinto la gara un anno fa. |
| `Leggi pagina 1 oggi.` | `it-IT` | Leggi pagina uno oggi. |
| `La partita è finita 1 a 0.` | `it-IT` | La partita è finita uno a zero. |
| `Ne ho visto 1 di loro.` | `it-IT` | Ne ho visto uno di loro. |
| `Sono 2.000.000 persone.` | `it-IT` | Sono due milioni di persone. |
| `La città conta 2.000.000 abitanti.` | `it-IT` | La città conta due milioni di abitanti. |
| `Sono arrivati 108 ospiti.` | `it-IT` | Sono arrivati centootto ospiti. |
| `Nel 2003 si è laureato.` | `it-IT` | Nel duemilatré si è laureato. |
| `Il valore è 3,14.` | `it-IT` | Il valore è tre virgola uno quattro. |
| `Ci sono 1'000 persone.` | `it-CH` | Ci sono mille persone. |
| `La strada è lunga 2.5 km.` | `it-CH` | La strada è lunga due virgola cinque chilometri. |
| `Negli anni '60 si ballava.` | `it-CH` | Negli anni 'sessanta si ballava. |
| `L'interesse è del 9%.` | `it-IT` | L'interesse è del nove per cento. |
| `I 3/4 della popolazione.` | `it-IT` | I tre quarti della popolazione. |
| `Mi dia 1/2 chilo.` | `it-IT` | Mi dia mezzo chilo. |
| `Compra 1/2 lattuga.` | `it-IT` | Compra mezza lattuga. |
| `È la 2ª volta.` | `it-IT` | È la seconda volta. |
| `Il 180º giorno.` | `it-IT` | Il centottantesimo giorno. |
| `Il 108º giorno.` | `it-IT` | Il centoottesimo giorno. |
| `Il 210º giorno.` | `it-IT` | Il duecentesimo decimo giorno. |
| `Un 25enne ha vinto la gara.` | `it-IT` | Un venticinquenne ha vinto la gara. |
| `Due 18enni sono partiti.` | `it-IT` | Due diciottenni sono partiti. |
| `È arrivata 39esima.` | `it-IT` | È arrivata trentanovesima. |
| `Il 26esimo giorno.` | `it-IT` | Il ventiseiesimo giorno. |
| `Il 1° maggio.` | `it-IT` | Il primo maggio. |
| `Nel 21° secolo.` | `it-IT` | Nel ventunesimo secolo. |
| `Abito al 3° piano.` | `it-IT` | Abito al terzo piano. |
| `Il 1/2/2003 è festa.` | `it-IT` | Il primo febbraio duemilatré è festa. |
| `Dall'1 maggio si parte.` | `it-IT` | Dall'uno maggio si parte. |
| `Ci vediamo il 13/11.` | `it-IT` | Ci vediamo il tredici novembre. |
| `Ci vediamo il 12/03/2024 alle 14:30.` | `it-IT` | Ci vediamo il dodici marzo duemilaventiquattro alle quattordici e trenta. |
| `Ci vediamo alle 12:00.` | `it-IT` | Ci vediamo a mezzogiorno. |
| `Ci vediamo alle 1:30.` | `it-IT` | Ci vediamo all'una e trenta. |
| `Il biglietto costa 15 €.` | `it-IT` | Il biglietto costa quindici euro. |
| `Costa 1 £.` | `it-IT` | Costa una sterlina britannica. |
| `Costa 12,50 €.` | `it-IT` | Costa dodici euro e cinquanta centesimi. |
| `Costano € 2 milioni.` | `it-IT` | Costano due milioni di euro. |
| `Costa 1.000.000 €.` | `it-IT` | Costa un milione di euro. |
| `Costa 8,50 euro.` | `it-IT` | Costa otto euro e cinquanta centesimi. |
| `Costa 5 $.` | `it-IT` | Costa cinque dollari. |
| `Costa 20 CHF.` | `it-CH` | Costa venti franchi svizzeri. |
| `Il film dura 1 h.` | `it-IT` | Il film dura un'ora. |
| `Ho camminato 1 km.` | `it-IT` | Ho camminato un chilometro. |
| `4 + 5 = 9` | `it-IT` | quattro più cinque è uguale a nove |
| `Pro Recco 3/6 + 2 rigori.` | `it-IT` | Pro Recco 3/6 più due rigori. |
| `Leggi l'art. 3 della Costituzione.` | `it-IT` | Leggi l'articolo tre della Costituzione. |

A title reads as the word that stands before a name, in lowercase, and takes a capital only where a clause starts. When the noun phrase has a feminine determiner, such as `la`, `sig.`, `prof.`, `dott.` and `Dr.` read the feminine word. Possessives and the adjectives of `title_adjectives`, such as `cara` and `vecchia`, may come between the determiner and the title. Any other word ends the noun phrase. In a letter heading, where only adjectives come before the title on its line, the adjective gives the gender, as `Egregia` and `Gentilissima` do. Two adjectives of different genders, or a gendered adjective after another word, as the verb `nota` in `Come nota Prof. Rossi`, leave the title as written:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Il dott. Bruni è in ferie.` | `it-IT` | Il dottor Bruni è in ferie. |
| `Scrivo al sig. Mario Rossi.` | `it-IT` | Scrivo al signor Mario Rossi. |
| `Sig. Rossi, prego.` | `it-SM` | Signor Rossi, prego. |
| `La prof. Gallo insegna latino.` | `it-IT` | La professoressa Gallo insegna latino. |
| `Ho parlato con la nostra Dott. Ferri.` | `it-IT` | Ho parlato con la nostra dottoressa Ferri. |
| `Ho scritto alla sig. Rossi.` | `it-IT` | Ho scritto alla signora Rossi. |
| `La vecchia prof. Neri insegna ancora.` | `it-IT` | La vecchia professoressa Neri insegna ancora. |
| `Questa mattina Prof. Rossi ha parlato.` | `it-IT` | Questa mattina professor Rossi ha parlato. |
| `Egregia Dott. Neri, le scrivo.` | `it-IT` | Egregia dottoressa Neri, le scrivo. |
| `Gentilissima Dott. Neri, le scrivo.` | `it-IT` | Gentilissima dottoressa Neri, le scrivo. |
| `Come nota Prof. Rossi, il dato è basso.` | `it-IT` | Come nota Prof. Rossi, il dato è basso. |

An abbreviation of a book, a contract or a letter reads as its word, in lowercase, and takes a capital only where a clause starts. The capitals of the written form do not carry over, so `FIG. 3` and `fig. 3` read the same. The word replaces the abbreviation and its full stop, so `punctuation="spoken"` reads no "punto" for it. Most abbreviations read only where a condition holds, because the short form is also a word or another abbreviation:

| Written | Reads | Condition |
| --- | --- | --- |
| `vol.`, `art.`, `tab.`, `fig.`, `cap.`, `pag.` | volume, articolo, tabella, figura, capitolo, pagina | A number or a Roman numeral follows, as in `cap. IV`. `cap.`, `vol.` and `art.` read a Roman numeral as an ordinal, as their full words do. `cap.` before a name is "capitano". |
| `voll.`, `artt.`, `tabb.`, `figg.`, `capp.`, `pagg.` | volumi, articoli, tabelle, figure, capitoli, pagine | A digit follows. |
| `n.`, `nn.`, `par.`, `parr.`, `all.`, `ca.` | numero, numeri, paragrafo, paragrafi, allegato, circa | A digit follows. `N. Rossi` stays. |
| `es.` | esempio | `ad` or `per` comes before it, an opening bracket comes before it, or a colon follows it. |
| `ed.` | edizione | An ordinal mark comes before it, as in `3ª ed.`, or a year follows it. |
| `u.s.`, `p.v.`, `c.m.` | ultimo scorso, prossimo venturo, corrente mese | A number or a month name comes before it, as in `il 5 c.m.`. |
| `p. es.`, `p.es.`, `cfr.`, `s.d.`, `N.B.` | per esempio, confronta, senza data, nota bene | None. |
| `sigg.` | signori | A name follows. |

| Written | Tag | Spoken |
| --- | --- | --- |
| `Leggi il vol. 2 della raccolta.` | `it-IT` | Leggi il volume due della raccolta. |
| `Leggi gli artt. 5 e 7 del contratto.` | `it-IT` | Leggi gli articoli cinque e sette del contratto. |
| `Vedi l'art. IV del contratto.` | `it-IT` | Vedi l'articolo quarto del contratto. |
| `Compra frutta, p. es. mele.` | `it-IT` | Compra frutta, per esempio mele. |
| `Ti ho scritto il 3 u.s. per la consegna.` | `it-IT` | Ti ho scritto il tre ultimo scorso per la consegna. |
| `Abito in via Roma n. 5.` | `it-IT` | Abito in via Roma numero cinque. |
| `Il cap. Bianchi comanda la nave.` | `it-IT` | Il cap. Bianchi comanda la nave. |
| `Una mela, es. questa.` | `it-IT` | Una mela, es. questa. |
| `Edizione riveduta, 3ª ed.` | `it-IT` | Edizione riveduta, terza edizione. |

The keys `s.d.`, `u.s.`, `p.v.`, `c.m.` and `ed.` are in `sentence_final`: before a capital letter or at the end of the text, the full stop of the sentence stays, as in the last example above. The conditions are the lists of `abbreviation_guards`. A key with a list reads only where one condition of the list holds, and a key with no list reads everywhere.

Sources: Vocabolario Treccani, entries "vol", "art", "tab", "pagina", "esempio", "cfr", "sig", "u.s.", "p.v.", "c.m." and "s.d."; Enciclopedia dell'Italiano Treccani (2010), "Abbreviazioni"; E. Bustreo, *Tesi di laurea step by step*, Hoepli 2015, table "Abbreviazioni".

A day and a month, as `13/11`, read as a date only after a word of `date_words`, such as `il` and `dal`, and only when the day is above 12. With a day of 12 or below, the pair can be a fraction, a time signature, a day range or a rating, as in `il 4/4`, so it stays as written. `24/7` also stays as written:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Dal 31/3 il museo è chiuso.` | `it-IT` | Dal trentuno marzo il museo è chiuso. |
| `Ci vediamo il 5/6.` | `it-IT` | Ci vediamo il 5/6. |
| `Il 24/7 è un orario continuo.` | `it-IT` | Il 24/7 è un orario continuo. |

A unit symbol of two letters or more reads after a number written in words, as it reads after digits. The words come from numtag. A single letter (`m`, `g`, `l`, `h`, `s`) stays as written there, as in `Le prime due s.`, because it may end a word. Some symbols read before a number and keep their place: `kg`, `mg`, `cm`, `mm`, `hl` and `ml`. The unit takes the plural name whatever the number. `min`, `km`, `dl` and `cl` before a number stay as written: `min` may be "minimo" (`Età min 18.`), `km` may mark a road position (`Dal km 12 al km 15.`), `dl` may cite a decreto-legge (`Visto dl 34 del 2020.`) and `cl` may name a class. A number with a leading zero, as in `Peso kg 070.`, is a code, so the symbol stays. After an article or an articulated preposition, as in `Al cm 5.`, the symbol also stays, because the plural name would not agree. No source gives these readings, so the rows name them as design choices.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Misura cinque mm.` | `it-IT` | Misura cinque millimetri. |
| `Pesa venticinque kg.` | `it-IT` | Pesa venticinque chilogrammi. |
| `Peso kg 70.` | `it-IT` | Peso chilogrammi settanta. |
| `Lunghezza mm 1.` | `it-IT` | Lunghezza millimetri uno. |

A mark of `dimension_marks`, as `x`, with one space on each side reads "per" between two numbers or two measures, as it does in `12x8 mm`. With a number or a measure on one side only, it stays as written. Two or more digit runs that a mark joins with no space and with no unit, as in `10x15` and `10x15x20`, read the same way. The pair stays as written when a letter, a sign or a decimal touches it, as in `a3x2`, `1920x1080p` and `3,5x2`, and when its first run is 0, as in the hexadecimal number `0x1F`:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Misura 30 cm x 20 cm.` | `it-IT` | Misura trenta centimetri per venti centimetri. |
| `Sono 3 x 2 pezzi.` | `it-IT` | Sono tre per due pezzi. |
| `I raggi x sono utili.` | `it-IT` | I raggi x sono utili. |
| `Premi x 2 volte.` | `it-IT` | Premi x due volte. |
| `Ho stampato una foto 10x15.` | `it-IT` | Ho stampato una foto dieci per quindici. |
| `La scatola è 10x15x20.` | `it-IT` | La scatola è dieci per quindici per venti. |
| `Il file 1920x1080p resta.` | `it-IT` | Il file 1920x1080p resta. |
| `Il valore 0x1F resta.` | `it-IT` | Il valore 0x1F resta. |
| `Il valore è 3,5x2.` | `it-IT` | Il valore è 3,5x2. |

A range of two numbers that a hyphen or an en dash joins with no space, followed by one space and a unit, reads as the two numbers one after the other. The unit takes the plural name of the second number, and "un" for 1. A range before a word of `range_words` (`giorni`, `settimane`, `mesi`, `anni`, `gradi`) or before the plural name of a unit symbol (`minuti`, `ore`, `millimetri`) reads the same way, and the word stays as written. A range of two whole numbers with no unit, as `2012-2014`, `3-4` or the score `5-0`, reads the same way, with no word between the numbers. A range where a number has more than four digits or a leading zero, three numbers, a space around the dash, a sign before the range, a letter or a digit that touches it, or a month name after it stays as written or keeps its other reading:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Serve un tubo di 2-3 mm.` | `it-IT` | Serve un tubo di due tre millimetri. |
| `Aggiungi 5-10 g di sale.` | `it-IT` | Aggiungi cinque dieci grammi di sale. |
| `Corri 3-4 km.` | `it-IT` | Corri tre quattro chilometri. |
| `Dura 2-3 giorni.` | `it-IT` | Dura due tre giorni. |
| `Aspetta 5-10 minuti.` | `it-IT` | Aspetta cinque dieci minuti. |
| `Ha comprato 2-3 mele.` | `it-IT` | Ha comprato due tre mele. |
| `Finì 2-3.` | `it-IT` | Finì due tre. |
| `Dal 2012-2014 visse a Roma.` | `it-IT` | Dal duemiladodici duemilaquattordici visse a Roma. |
| `Ne prendo 3-4, poi basta.` | `it-IT` | Ne prendo tre quattro, poi basta. |
| `La partita finì 5-0.` | `it-IT` | La partita finì cinque zero. |
| `Lo 05-10 resta.` | `it-IT` | Lo 05-10 resta. |
| `Il 12-03-2020 piove.` | `it-IT` | Il dodici marzo duemilaventi piove. |
| `Il tubo da 2-3-4 mm.` | `it-IT` | Il tubo da 2-3-4 mm. |
| `Il 2-3 giugno piove.` | `it-IT` | Il 2-3 giugno piove. |

## Spelling letter by letter

The say-as `characters` reading gives the name of each letter and the word of each digit. The names of 17 letters come from the Vocabolario Treccani. The names of `b`, `e`, `i`, `j`, `l`, `n`, `o`, `u` and `a` come from the Wikipedia article "Alfabeto italiano", a silver source. The file offers no `LETTERS` form: a run of capitals stays as written unless the caller marks it.

```python
>>> from text2spoken import normalize, SayAs
>>> normalize("CGIL", "it-IT", say_as=SayAs(interpret_as="characters"))
'ci gi i elle'
>>> normalize("B12", "it-IT", say_as=SayAs(interpret_as="characters"))
'bi uno due'
```

## Varieties

| Tag | Decimal mark | Group mark |
| --- | --- | --- |
| `it-IT` (the default variety) | Comma | Full stop |
| `it-CH` | Full stop | `'` |
| `it-SM` | Comma | Full stop |

The marks of each variety come from CLDR. The varieties read the same words. In `it-CH`, a decimal point reads as a decimal. Three forms stay as written. Three digits after the point may be a thousands group. A letter right after the digits, as in `802.11g`, makes the name of a standard or a model. An hour and two digits that no amount, measure or percentage claims may be a clock time.

## Options

| Option | Values | Default (`it-IT`) |
| --- | --- | --- |
| `date_order` | `DMY`, `MDY`, `YMD` | `DMY` |
| `clock` | `24h` | `24h` |
| `minute_style` | changes nothing | - |
| `decimal_mark` | changes nothing | - |
| `scale` | changes nothing | - |
| `default_gender` | `feminine`, `masculine` | `masculine` |
| `phone_regions` | `AE`, `BR`, `EG`, `ES`, `FR`, `GB`, `IT`, `PT`, `SA`, `US` | `IT` |
| `register` | changes nothing | - |
| `leading_zeros` | `digits`, `written` | `written` |
| `numeric_date` | `date`, `numbers` | `date` |
| `letter_code` | `letters`, `names`, `written` | `written` |
| `decimal_fraction` | `digits`, `number` | `digits` |
| `punctuation` | `spoken`, `written` | `written` |

`default_gender` sets the gender of a 1 with no word after it:

| Written | Tag | Spoken | Spoken (`default_gender=FrozenMap({"it": GrammaticalGender.FEMININE})`) |
| --- | --- | --- | --- |
| `Ne ho 1.` | `it-IT` | Ne ho uno. | Ne ho una. |

## Reading text as it was spoken

A transcript of speech writes numbers, codes and units in the way a speaker says them. Italian has five options for this reading. Each is off by default, and each works alone.

### Numbers with leading zeros

By default a run of digits that starts with `0` stays as written. With `leading_zeros="digits"`, a run of two to four digits that starts with one or more zeros reads each zero as a digit word, then the rest as a cardinal. A time, a decimal, a date and a long run of digits, such as a telephone number, read as they do by default.

| Written | Tag | Spoken | Spoken (`leading_zeros="digits"`) |
| --- | --- | --- | --- |
| `06` | `it-IT` | stays as written | zero sei |
| `Il 06 del mese.` | `it-IT` | Il 06 del mese. | Il zero sei del mese. |
| `007` | `it-IT` | stays as written | zero zero sette |
| `00` | `it-IT` | stays as written | zero zero |
| `0123` | `it-IT` | stays as written | zero centoventitré |
| `07:30` | `it-IT` | stays as written | stays as written |
| `0,7` | `it-IT` | zero virgola sette | zero virgola sette |

### Numeric dates

By default a date of three numbers reads with the name of the month. With `numeric_date="numbers"`, a date written with `/`, `.` or `-` between the numbers, with a 2-digit or a 4-digit year, reads as its three numbers in the order written. Each number reads as a cardinal. The day loses its zero, and a month or a year with a leading zero keeps each zero as a digit word. The file inserts no word between the numbers. `date_order` tells which number is the day, so with `MDY` the first number is the month. A date that does not exist, such as `31/04/2026`, stays as written.

| Written | Tag | Spoken | Spoken (`numeric_date="numbers"`) |
| --- | --- | --- | --- |
| `08/04/2026` | `it-IT` | otto aprile duemilaventisei | otto zero quattro duemilaventisei |
| `8/4/2026` | `it-IT` | otto aprile duemilaventisei | otto quattro duemilaventisei |
| `21.04.2026` | `it-IT` | ventuno aprile duemilaventisei | ventuno zero quattro duemilaventisei |
| `8-4-26` | `it-IT` | stays as written | otto quattro ventisei |
| `31/04/2026` | `it-IT` | stays as written | stays as written |

With the option on, three more shapes read as their numbers. The day loses its zero and the month keeps it, as above.

- Three numbers that spaces part, with a year from 1000 to 2999, as `09 6 2026`. Three numbers that follow a word of `no_date_words` (a telephone word or "pagina") stay as written. Three numbers before a space and a digit also keep the default reading, because they may be a telephone number.
- A month of two digits from 01 to 12 and a year from 1000 to 2999 with `/`, `.` or `-`, as `03/2026`. A month of one digit stays as written, so `1/2000` stays a fraction.
- A day and a month with no year and with `/`, `.` or `-`, as `20-7`. The pair reads when a word of `date_cues` comes before it (`del`, `dal`, `al`, `il`, `data`, `giorno` and their elided forms) or when the month has two digits and starts with `0`. A pair with `.` always needs the word, because `alle 08.04` is a clock time. It must be a day from 1 to 31 and a month from 1 to 12. Without such evidence the pair keeps its default reading, because a pair of numbers may be a fraction, a range or a score. A pair of `kept_day_months`, a pair before a form of di of `of_words`, and a pair before a month name, a unit symbol or unit name, `%`, `per cento` or a word of `no_date_after` stay as written. A pair that a hyphen parts reads only after a cue of `date_cues_dash` (`del`, `dal`, `al`, `data`, `giorno`), because it is more often a range.

| Written | Tag | Spoken | Spoken (`numeric_date="numbers"`) |
| --- | --- | --- | --- |
| `in data 09 6 2026.` | `it-IT` | stays as written | in data nove sei duemilaventisei. |
| `del 14 07 2026, invariato` | `it-IT` | stays as written | del quattordici zero sette duemilaventisei, invariato |
| `10 20 2026` | `it-IT` | stays as written | stays as written |
| `tel 02 6 2026` | `it-IT` | stays as written | stays as written |
| `del 03/2026, non` | `it-IT` | stays as written | del zero tre duemilaventisei, non |
| `12/2025` | `it-IT` | stays as written | dodici duemilaventicinque |
| `1/2000` | `it-IT` | stays as written | stays as written |
| `del 20-7 scorso` | `it-IT` | stays as written | del venti sette scorso |
| `il 3/12` | `it-IT` | stays as written | il tre dodici |
| `dal 20-7 al 3/8` | `it-IT` | stays as written | dal venti sette al tre otto |
| `01/06` | `it-IT` | un sesto | uno zero sei |
| `2-3 volte` | `it-IT` | due tre volte | due tre volte |
| `3/4 di litro` | `it-IT` | tre quarti di litro | tre quarti di litro |
| `il 3/4 di litro` | `it-IT` | stays as written | stays as written |
| `del 5-6 volte` | `it-IT` | stays as written | stays as written |
| `vinto 3-1` | `it-IT` | vinto tre uno | vinto tre uno |
| `del 2-3 giugno` | `it-IT` | stays as written | stays as written |
| `dose del 5-10 mg` | `it-IT` | dose del cinque dieci milligrammi | dose del cinque dieci milligrammi |
| `il 10-12 per cento` | `it-IT` | stays as written | stays as written |
| `il 20-7` | `it-IT` | stays as written | stays as written |
| `in data 3-12` | `it-IT` | stays as written | in data tre dodici |

### Letter and digit codes

By default a letter with digits, as `L4`, stays as written. With `letter_code="names"` or `"letters"`, a token that holds only single letters and digit runs, with at least one of each, reads as words: `A4`, `3D`, `B2B`, `H1N1`, `4K` and `b800`. Each letter reads as its name and each digit run reads as a number, so `T12` reads `ti dodici` and `b800` reads `bi ottocento`. A zero at the start of a run reads as a digit word, so `T02` reads `ti zero due`. The letter can be a capital or not. With `letter_code="letters"`, the letter stays as the bare lowercase letter and only the digit runs read as numbers: `L4` reads `l quattro`. Codes that a hyphen or one space parts read one after the other.

A token with two letters in a row, as `USB3x`, `CO2`, `mp3`, `2nd` and `10am`, stays as written, because a run of letters can be a word. A token stays as written when another form reads it, as the measure `5m` and the dimension `3x2`. A digit run, one letter of `unit_symbols`, and a digit run, as `15h30`, stay as written. A token in an e-mail address, a link, a hex colour, a hashtag or a name with `_` stays as written. The KIParla corpus conventions for the transcription of speech write the letter names as separate words and the digits as words: "the Italian letter-names as separate words, digits as words: `elle due`, not `l due`".

| Written | Tag | Spoken | Spoken (`letter_code="names"`) |
| --- | --- | --- | --- |
| `L4` | `it-IT` | stays as written | elle quattro |
| `l4` | `it-IT` | stays as written | elle quattro |
| `D12` | `it-IT` | stays as written | di dodici |
| `C7` | `it-IT` | stays as written | ci sette |
| `T1` | `it-IT` | stays as written | ti uno |
| `S1` | `it-IT` | stays as written | esse uno |
| `L4-L5` | `it-IT` | stays as written | elle quattro elle cinque |
| `l5 s1` | `it-IT` | stays as written | elle cinque esse uno |
| `A4` | `it-IT` | stays as written | a quattro |
| `3D` | `it-IT` | stays as written | tre di |
| `B2B` | `it-IT` | stays as written | bi due bi |
| `H1N1` | `it-IT` | stays as written | acca uno enne uno |
| `b800` | `it-IT` | stays as written | bi ottocento |
| `15h30` | `it-IT` | stays as written | stays as written |
| `USB3x` | `it-IT` | stays as written | stays as written |

A code of a letter of `letter_code_letters` (`l`, `s`, `c`, `t` and `d`) can have two levels, with a comma between them: the letter, one or two digits, a comma and one or two digits, as `L4,5`. Any other token before a comma and a digit, as `A4,5`, stays as written. The comma reads as nothing, and the two numbers read one after the other. A third level, or a third digit after the comma, as in `L4,555`, stays as written.

| Written | Tag | Spoken | Spoken (`letter_code="names"`) | Spoken (`letter_code="letters"`) |
| --- | --- | --- | --- | --- |
| `L4,5.` | `it-IT` | stays as written | elle quattro cinque. | l quattro cinque. |
| `L4,05` | `it-IT` | stays as written | elle quattro zero cinque | l quattro zero cinque |
| `L4,555` | `it-IT` | stays as written | stays as written | stays as written |
| `1,5` | `it-IT` | uno virgola cinque | uno virgola cinque | uno virgola cinque |

### Decimal fractions

By default the digits after the decimal mark read one by one. With `decimal_fraction="number"`, a fraction of two or three digits reads as a cardinal, and each zero at its start reads as a digit word. A fraction of one digit or of four digits or more reads as it does by default.

| Written | Tag | Spoken | Spoken (`decimal_fraction="number"`) |
| --- | --- | --- | --- |
| `12,11` | `it-IT` | dodici virgola uno uno | dodici virgola undici |
| `370,100` | `it-IT` | trecentosettanta virgola uno zero zero | trecentosettanta virgola cento |
| `0,05` | `it-IT` | zero virgola zero cinque | zero virgola zero cinque |
| `0,50` | `it-IT` | zero virgola cinque zero | zero virgola cinquanta |
| `2,5` | `it-IT` | due virgola cinque | due virgola cinque |

With the option, a number that a point parts, as `3.4`, reads as the number with a comma does, in a variety whose decimal mark is the comma. The default reading keeps it as written. A number stays as written when three digits follow the point, because they may be a thousands group, when its first group starts with `0` and has more digits, as `06.45`, or a space and a digit follow it, because it may be part of a telephone number, when a sign of `symbols` follows it, as in `3.4%`, when a currency sign comes before it, as in `€ 3.50` (a currency word, as in `EUR 3.4`, makes no difference), when it follows a word of `date_cues` or of `version_words` (`versione`, `release`), when it starts a line and a capital letter follows it, as in a section number, and when another group of digits, a letter or a digit touches it, as in `2.3.1`. A clock time after a time word, as in `alle 8.30`, keeps its reading. A unit after the number makes a measure.

| Written | Tag | Spoken | Spoken (`decimal_fraction="number"`) |
| --- | --- | --- | --- |
| `Il valore è 3.4.` | `it-IT` | Il valore è 3.4. | Il valore è tre virgola quattro. |
| `Il tubo è lungo 3.4 mm.` | `it-IT` | Il tubo è lungo 3.4 mm. | Il tubo è lungo tre virgola quattro millimetri. |
| `Il valore è 12.75.` | `it-IT` | Il valore è 12.75. | Il valore è dodici virgola settantacinque. |
| `Costa 1.500 euro.` | `it-IT` | Costa millecinquecento euro. | Costa millecinquecento euro. |
| `Versione 2.3.1.` | `it-IT` | Versione 2.3.1. | Versione 2.3.1. |
| `Il valore è 8.30.` | `it-IT` | Il valore è 8.30. | Il valore è otto virgola trenta. |
| `Parto alle 8.30.` | `it-IT` | Parto alle otto e trenta. | Parto alle otto e trenta. |

### The four options in one call

The options are independent. To turn all four on, give them in one `NormalizationParams`:

```python
>>> from text2spoken import NormalizationParams, normalize
>>> transcript = NormalizationParams(leading_zeros="digits", numeric_date="numbers", letter_code="names", decimal_fraction="number")
>>> normalize("il 06 del mese, L4-L5 e l5 s1 il 08/04/2026, 12,11", "it-IT", transcript)
'il zero sei del mese, elle quattro elle cinque e elle cinque esse uno il otto zero quattro duemilaventisei, dodici virgola undici'
```

The text can be in lower case with no punctuation:

```python
>>> normalize("l4 l5 il 06 del mese il 21.04.2026", "it-IT", transcript)
'elle quattro elle cinque il zero sei del mese il ventuno zero quattro duemilaventisei'
```

### Punctuation read aloud

A speaker who dictates a text says the marks of punctuation. With `punctuation="spoken"`, each mark that has a name in the table `punctuation_names` reads as its words. The words stand apart, with one space on each side, and no mark that was read stays in the output. The other words keep their capital letters. A mark with no name, such as `«`, `»` or an apostrophe, stays as written.

| Mark | Words | Mark | Words |
| --- | --- | --- | --- |
| `.` | punto | `?` | punto interrogativo |
| `,` | virgola | `!` | punto esclamativo |
| `;` | punto e virgola | `/` | barra |
| `:` | due punti | `-`, `–`, `—` | trattino |
| `(` | aperta parentesi | line break | a capo |
| `)` | chiusa parentesi | `...`, `…` | puntini di sospensione |

The names come from the Enciclopedia dell'Italiano Treccani, the Vocabolario Treccani and the Nuovo De Mauro, as the docstring of [`it.py`](../../text2spoken/lang/it.py) shows. "aperta parentesi", "chiusa parentesi" and "a capo" are the commands of a dictation and not names from a dictionary.

| Written | Tag | Spoken | Spoken (`punctuation="spoken"`) |
| --- | --- | --- | --- |
| `Nessun errore (vedi sopra).` | `it-IT` | Nessun errore (vedi sopra). | Nessun errore aperta parentesi vedi sopra chiusa parentesi punto |
| `Come stai? Bene!` | `it-IT` | Come stai? Bene! | Come stai punto interrogativo Bene punto esclamativo |
| `Diametro: 3,5 cm, invariato.` | `it-IT` | Diametro: tre virgola cinque centimetri, invariato. | Diametro due punti tre virgola cinque centimetri virgola invariato punto |
| `Il dott. Rossi arriva alle 15.30; poi parte.` | `it-IT` | Il dottor Rossi arriva alle quindici e trenta; poi parte. | Il dottor Rossi arriva alle quindici e trenta punto e virgola poi parte punto |
| `e/o` | `it-IT` | stays as written | e barra o |
| `Sì - disse - va bene.` | `it-IT` | stays as written | Sì trattino disse trattino va bene punto |
| `Aspetta... forse.` | `it-IT` | stays as written | Aspetta puntini di sospensione forse punto |
| `Guasto nel tratto L5-S1.` | `it-IT` | Guasto nel tratto L5-S1. | Guasto nel tratto L5-S1 punto |
| `Vitamina B12. Poi basta.` | `it-IT` | Vitamina B12. Poi basta. | Vitamina B12 punto Poi basta punto |
| `a) primo; b) secondo` | `it-IT` | stays as written | a chiusa parentesi primo punto e virgola b chiusa parentesi secondo |
| `frutta, verdura, ecc.` | `it-IT` | frutta, verdura, eccetera. | frutta virgola verdura virgola eccetera punto |
| `nessuna novità oggi. non piove più.` | `it-IT` | nessuna novità oggi. non piove più. | nessuna novità oggi punto non piove più punto |
| `diametro di 5 mm. non altre misure.` | `it-IT` | diametro di cinque millimetri. non altre misure. | diametro di cinque millimetri punto non altre misure punto |
| `a dx. e a sx. regolare.` | `it-IT` | stays as written | a dx. e a sx. regolare punto |

The functions `punct2words` and `words2punct` change only the punctuation, in both directions, with the same table. [API](../api.md#punct2words-and-words2punct) gives them.

A mark reads as punctuation only when no other reading owns it. The option reads a mark in the text between the spans that the other readings claim. These marks keep their reading:

| Written | Tag | Spoken | Spoken (`punctuation="spoken"`) |
| --- | --- | --- | --- |
| `3,5` | `it-IT` | tre virgola cinque | tre virgola cinque |
| `1.200` | `it-IT` | milleduecento | milleduecento |
| `S.p.A.` | `it-IT` | stays as written | stays as written |
| `vedi art. 5` | `it-IT` | vedi articolo cinque | vedi articolo cinque |
| `vedi n. 3` | `it-IT` | vedi numero tre | vedi numero tre |
| `alle 15.30` | `it-IT` | alle quindici e trenta | alle quindici e trenta |
| `il 12/03/2024` | `it-IT` | il dodici marzo duemilaventiquattro | il dodici marzo duemilaventiquattro |
| `1/2 litro` | `it-IT` | mezzo litro | mezzo litro |
| `L4-L5` | `it-IT` | stays as written | stays as written |
| `italo-americano` | `it-IT` | stays as written | stays as written |
| `120 km/h` | `it-IT` | centoventi chilometri orari | centoventi chilometri orari |
| `mm. 5` | `it-IT` | millimetri cinque | millimetri cinque |
| `scrivi a a.b@c.it` | `it-IT` | stays as written | stays as written |

A full stop after an ordinary word reads "punto", whatever the case of the next word, so a text whose sentences start in lowercase reads as well. The full stop of an abbreviation that no table holds stays in three cases. It stays after a single letter, as in `Mario R. Rossi`, unless a line break follows it. It stays after 2 to 4 letters with no vowel, as in `cfr.`, `dx.` and `pp.`. It stays between two letters or digits, as in `S.p.A.`. A full stop after a code, as in `L5-S1.` or `B12.`, or after a measure, as in `5 mm.`, ends a sentence and reads "punto". The full stop of an abbreviation that the file reads, as in `ecc.`, reads "punto" when the end of the text, a line break or a capital letter follows it. Before a lowercase word it keeps the default reading. A full stop, a comma or a colon between two digits stays. A slash reads "barra" only between two letters and only when it does not join two units. A hyphen or a dash reads "trattino" only with a space on each side. The marks inside an e-mail address or a web address stay, and a mark after the address reads.

A line break reads "a capo". A run of line breaks that only spaces and tabs part reads "a capo" once, because a gap between paragraphs is one command. `\n` and `\r\n` count the same. A full stop before a line break gives "punto a capo". The spaces and tabs around a mark go away, and the white space at the start and at the end of the text stays.

The param `punctuation_names` replaces the words of a mark for one call. It is a `FrozenMap` of language tag to a `FrozenMap` of mark to words, as `lexicon` is. An entry for `it` applies to every Italian tag, and an entry for the full tag replaces it mark by mark. A mark that the table lacks can also take words. The param changes nothing when `punctuation` is `written`.

```python
>>> from text2spoken import FrozenMap, NormalizationParams, normalize
>>> names = FrozenMap({"it": FrozenMap({"(": "apri parentesi", ")": "chiudi parentesi", "\n": "nuova riga"})})
>>> dictation = NormalizationParams(punctuation="spoken", punctuation_names=names)
>>> normalize("Nessun errore (vedi sopra).", "it-IT", dictation)
'Nessun errore apri parentesi vedi sopra chiudi parentesi punto'
>>> normalize("Diametro: 3,5 cm.\nConsegna tra 6 mesi.", "it-IT", dictation)
'Diametro due punti tre virgola cinque centimetri punto nuova riga Consegna tra sei mesi punto'
```

The option works with the four other options and with `lexicon` in one call:

```python
>>> params = NormalizationParams(leading_zeros="digits", numeric_date="numbers", letter_code="names", decimal_fraction="number", punctuation="spoken", lexicon=FrozenMap({"it": FrozenMap({"ACME": "acme"})}))
>>> normalize("Il 08/04/2026, linea L4 (0,125 cm), sala 06: vedi ACME.", "it-IT", params)
'Il otto zero quattro duemilaventisei virgola linea elle quattro aperta parentesi zero virgola centoventicinque centimetri chiusa parentesi virgola sala zero sei due punti vedi acme punto'
```

### A unit symbol with a full stop

By default, and with no option, a symbol of `unit_first_symbols` that carries a full stop before a number, as in `mm. 5`, reads as the unit before the number, as `mm 5` does. A space and a digit must follow the stop. A number before the symbol keeps the stop as the end of a sentence.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Spessore mm. 5.` | `it-IT` | Spessore millimetri cinque. |
| `Dose ml. 10 al giorno.` | `it-IT` | Dose millilitri dieci al giorno. |
| `Misura 5 mm. 3 volte.` | `it-IT` | Misura cinque millimetri. tre volte. |
| `Spessore mm.5.` | `it-IT` | Spessore mm.cinque. |
| `Al mm. 5.` | `it-IT` | Al mm. cinque. |

## Rules and sources

The rules of this section and the sources that support them are those that `text2spoken/lang/it.py` follows.

### Cardinals

Cardinals, ordinals and fractions come from the numtag writer. Its forms agree with the Enciclopedia dell'Italiano Treccani, "numerali", Pronuncia e grafia. A compound in uno keeps its full form, as "ventuno", "centouno" and "ventunomila", and the same section allows both forms before a noun: "Nei composti (ventuno, trentuno, ecc.) accompagnati da un nome, questo è invariabile se il numerale segue il nome, ma può essere apocopato se il numerale precede il nome". 108 reads "centootto": "con cento seguito da una decina o da un'unità, l'elisione è poco comune con uno, otto e undici [...] (29) centootto [raramente centotto]". 1003 reads "milletré": "I composti di tre vanno accentati". CLDR RBNF `it` writes "centotto" and "milletre" for these numbers. The Accademia della Crusca, consulenza 1077, agrees: "108: centootto, meno bene centotto", and "21.000: ventunomila o ventunmila: entrambe le forme vanno bene".

### The number one

Of the cardinals, only uno changes with the noun (Treccani, "numerali", Cardinali: "In italiano sono invariabili, a eccezione di uno, che varia secondo il genere [...] e che al femminile assume la forma una"). Without a noun, 1 reads "uno" (Vocabolario Treccani, "uno", 1: "il numero uno, a pagina uno"), or "una" when the caller gives `default_gender` feminine. Before a noun, uno takes the form of the indefinite article ("numerali": "Il numerale cardinale uno subisce apocope là dove la subirebbe l'articolo indeterminativo"). Before a masculine noun the article is un, unless the noun takes lo (Vocabolario Treccani, "uno": "l'uso della quale è regolato dalle stesse norme che regolano l'uso dell'art. determ. masch. sing. il, rispetto alla sua variante lo: un uomo, un osso, un cane, uno scolaro, uno zoccolo"). The Vocabolario Treccani, "articolo", gives where lo stands, and un and uno "si usano rispettivamente negli stessi casi di il e di lo": "b) davanti alle consonanti gl(i), gn, sc(i), z [...] c) davanti ai gruppi consonantici s + cons., ps-, pn-, x". `lo_onsets` lists these onsets, and an s before a consonant takes uno too, so `1 zaino` reads as "uno zaino" and `1 studente` "uno studente". Before a feminine noun the article is una, "che davanti a vocale di regola si elide (una casa, una spazzola, un'isola, un'amica)", but not before a semiconsonant: "in tutti i casi una per il femm. (una iena, una uosa)" (the same entry). The Accademia della Crusca, consulenza 82, gives the same rule: "si avrà un'aiola, un'eresia, un'ora, un'isola, un'udienza". So `1 ora` reads as "un'ora".

The gender of a noun comes from the noun list `data/wiktionary/it_noun_genders.json`, which `scripts/extract_noun_genders.py` makes from the categories "Italian masculine nouns" and "Italian feminine nouns" of the English Wiktionary. The Italian Wiktionary has no category for the gender of a noun. A word of both categories, as "cantante", is in the list with no gender. So `1 anno` reads as "un anno", `1 gatta` "una gatta" and `1 uomo` "un uomo". A scale word is a masculine noun (Vocabolario Treccani, "milione": "s. m."; "un m. di sterline"). A unit name of CLDR that the list leaves out, such as "metro", takes its CLDR gender. The list comes first: CLDR gives "miglio" the feminine of its plural, and the Vocabolario Treccani, "miglio", gives "s. m. [...] (pl. le mìglia)", so `1 miglio` reads as "un miglio". A month name after a number writes a date, as in `1 maggio`. A noun of the list that is also a function word is a noun after 1, as in `1 via di fuga`: "una via di fuga" (Vocabolario Treccani, "via": "aprirsi una v. nella foresta"). The words of `partitive_words`, `score_words` and `kept_links` come first, so `1 di loro` reads as "uno di loro".

1 before another lowercase word reads by what that word is. Before a word of `partitive_words` it is the pronoun (Vocabolario Treccani, "uno": "in costruzioni partitive: uno di loro e una di voi"; "si alzò uno dei presenti"), so `1 di loro` reads as "uno di loro" and `1 delle città` "una delle città". Before or after a preposition of `score_words` ("a", "su", "contro") it is a score, a ratio or a pronoun, read as the bare number (Vocabolario Treccani, "vincere": "v. per quattro a due"; "contro": "scommettere dieci c. uno"): `1 a 0` reads as "uno a zero", `2 a 1` "due a uno" and `1 contro 3` "uno contro tre". A preposition takes no article, so 1 before it is no article. Before another word it takes the masculine article form, as in `1 altro libro`: "un altro libro". Before a conjunction of `kept_links` ("e", "o", "oppure", "né") its noun comes later. When a number and a noun come after the conjunction, 1 takes the gender of that noun, also of its regular plural: `tra 1 e 2 ore` reads as "tra una e due ore" and `tra 1 e 3 anni` "tra uno e tre anni". When no noun comes after the conjunction and the number, 1 reads as a number with no noun, "uno" (Vocabolario Treccani, "uno", 1: "il numero uno, a pagina uno"): `da 1 e 2 centesimi` reads as "da uno e due centesimi", `1 o 2.` "uno o due." and `né 1 né 2` "né uno né due". A noun that is also a function word is a noun here: `1 o 2 specie` reads as "una o due specie". 1 stays as written when a word that is not in the noun list comes after the number, as in `tra 1 e 2 follower`, when a word of `time_words` comes before it, as in `ore 1 e 15`, because the hour is feminine, and when an article comes before it, as in `tra il 1 e il 2 di`: the file has no rule for the elided form "l'uno". A number right after a label noun is a label, and reads the bare "uno" (Vocabolario Treccani, "uno": "il numero uno, a pagina uno"; "numero": "il n. 5, il n. 11"). A label noun is a noun of `label_nouns`, a noun of the list after a determiner of `label_determiners`, elided forms included, as in `il binario 1` and `l'articolo 1`, or an abbreviation of `label_abbreviations`, as in `art. 1`. The clitic in `C'era 1 sola persona` is no determiner. A noun of the list with no determiner may be a participle or a verb, as "visto" in `Ho visto 1 film`, so it is no label. A noun of the list with a capital inside a sentence starts a name, as `Formula` in `il mondiale di Formula 1`, and is a label noun. After a label noun other than an abbreviation or a noun of `label_nouns`, the number counts the next word when that word is a CLDR unit name or a noun of `label_counted_nouns`: `la gara 1 anno fa` reads as "la gara un anno fa", `Marco 1 settimana fa` "Marco una settimana fa" and `il film 1 volta` "il film una volta". Before any other word it stays a label, because the word may be a verb that is also a noun: `il binario 1 porta a Roma` reads as "il binario uno porta a Roma". A unit name that is also a function word, as "ora" (an adverb and the noun for the hour) and "secondo" ("according to"), is counted too, as in `il percorso 1 ora circa`: "il percorso un'ora circa". Only a verb of `adverb_verbs` right after it makes it the adverb, and 1 stays a label: `il binario 1 ora è chiuso` reads as "il binario uno ora è chiuso". The list holds forms of essere (Vocabolario Treccani, "essere": "pres. sóno, sèi, è, siamo") and "fa parte" ("parte": "Far parte di qualche cosa", "essere uno dei componenti"), so `la linea 1 ora fa parte della rete` reads as "uno ora", and `il cane 1 ora fa` "un'ora fa". "secondo" before an article or a capital is the preposition ("secondo", prep.: "agire s. la legge"), as in `il livello 1 secondo la scala`, and 1 stays a label. 1 before a word with a capital, as a name or a unit symbol that the file does not list, takes the masculine article form "un", unless a label noun comes before it: `con 1 Airbus` reads as "con un Airbus", and `fino a 1 Gbps` "fino a un Gbps".

### Scale words

A scale word before a noun takes "di" (Treccani, "numerali", Cardinali: milione, miliardo "devono essere [...] seguiti – qualora precedano un altro nome – dalla preposizione di"; Vocabolario Treccani, "milione": "un m. di volte", "un m. di amici"), also when it comes from digits: `1.000.000 €` reads as "un milione di euro" and `3.000.000 km` "tre milioni di chilometri". The word after the scale word takes "di" when it is a noun of the list of either gender or of both, or the regular plural of one: `2.000.000 abitanti` reads as "due milioni di abitanti". A function word takes no "di": `2.000.000 adesso` reads as "due milioni adesso". `function_words` holds the words of the Wiktionary categories of prepositions, conjunctions, adverbs, pronouns, determiners and articles. Before any other word the number stays as written: a word that is a noun and a function word, as "ieri" and "specie", a verb, as in `I 2.000.000 erano`, and a noun that the list does not hold, as in `10.000.000 follower`. `scale_words` holds the scale nouns of numtag.

### Decimals and signs

A decimal reads the CLDR RBNF `it` rule `x.x: ←← virgola →→` of `spellout-numbering`: the whole part, "virgola", then each digit of the decimal part, so `3,14` reads as "tre virgola uno quattro" and the zero of `2,50` stays. The minus sign reads "meno" (RBNF `-x: meno →→`; Vocabolario Treccani, "meno": "il termometro segna m. quattro (-4)"), and the plus sign "più" ("più": "stamattina il termometro segna appena più tre (+ 3)").

### Ordinals

An ordinal is written with "il piccolo segno esponenziale ‹º› per il genere maschile o ‹ª› per il genere femminile" ("numerali", Pronuncia e grafia), as the CLDR RBNF `it` rules `digits-ordinal-masculine` and `digits-ordinal-feminine` write it. The Vocabolario Treccani, "ordinale", gives the rule of the ordinals after decimo: they "si formano dal tema del corrispondente cardinale ital. con l'aggiunta della terminazione -èsimo: così undicesimo, [...] ventitreesimo, [...] centunesimo, [...] millesimo, duemillesimo, [...] diecimillesimo". So 108 reads "centoottesimo", from "centootto", and 180 "centottantesimo". The same entry gives the separate form for the ordinals "per i quali l'altro tipo sarebbe sentito come poco eufonico: centesimo decimo, millesimo primo, millesimo secondo, millesimo decimo, millesimo undecimo o undicesimo, ecc. (in questi casi la grafia staccata è preferita)". numtag writes the separate forms for this group: "centesimo decimo" for 110, "duecentesimo decimo" for 210, "trecentesima decima" in the feminine, "millesimo primo" for 1001 and "millesimo undicesimo" for 1011. Outside the group it writes one word, as "duemiladecimo" for 2010. No source gives an ordinal from a million up, so an ordinal above 999999 stays as written until a sourced form exists.

The degree sign writes an ordinal too (Vocabolario Treccani, "primo": "Numerale ordinale (indicato con 1° se si utilizzano cifre arabiche"; "centesimo": "in scrittura numerica 100°"). It also writes an angle and a coordinate, as in `46° nord` and `90° rispetto al suolo`, so `noun_ordinal_marks` makes an ordinal only before one space and a noun of `ordinal_nouns`, each of which the Vocabolario Treccani writes after an ordinal: "anniversario" ("cinquantenario": "Cinquantesimo anniversario"), "anno" ("frequentare il terzo a. del liceo"), "capitolo" ("l'ottavo c. dei «Promessi Sposi»"), "edizione" ("prima, seconda, sesta e."), "giorno" ("decimo": "il d. giorno del mese"), "grado" ("3° g."), "piano" ("primo p., secondo p. [...], terzo p."), "posto" ("è al terzo p. nella classifica generale"), "secolo" ("il 4° o IV sec. a. C.", "19° secolo") and "volume" ("secondo, terzo v."). The ordinal agrees with the noun: `3° edizione` reads as "terza edizione". In other places the degree sign and its number stay as written. Before a month name, `1°` writes the first day of the month, and reads as a date.

An ordinal suffix can follow the digits with no space, as in `75esimo` and `400esima`. The Enciclopedia dell'Italiano Treccani, "numerali", Ordinali, names these "grafie miste come 75esimo, 400esima". The Treccani grammar, "Aggettivi numerali ordinali", gives the form: from undicesimo on, the ordinals "si formano con il suffisso -esimo aggiunto all'aggettivo numerale cardinale senza la vocale finale", but "Nei composti con tre la -e finale si conserva" ("ventitré ▶ ventitreesimo") and "Nei composti con sei la -i finale si conserva" ("ventisei ▶ ventiseiesimo"). So `26esimo` reads as "ventiseiesimo", `39esima` as "trentanovesima", and the plural `21esimi` as "ventunesimi". From 1 to 10 the ordinals have their own forms, so `glued_ordinal_suffixes` reads only from 11 on.

The suffix `-enne` makes an age adjective from a cardinal. The Vocabolario Treccani, "-enne", gives words "come quindicenne, ventenne, ecc., nelle quali significa «che ha (due, tre, dieci, quindici, venti, ecc.) anni»". The cardinal loses its last vowel: "diciottenne" ("der. di diciotto"), and "ventenne" lists "ventunènne, ventiduènne, ... ventiseènne (o ventiseiènne)". "trentenne" gives "trentaseenne (meno bene trentaseienne)", so a number that ends in 6 takes the form with no `i`. `age_suffixes` reads `-enne` and the plural `-enni` from 11 to 99: `25enne` reads as "venticinquenne" and `18enni` as "diciottenni". No source gives the form for a number that ends in 3, so `23enne` and `43enne` stay as written.

### Fractions

A fraction is "formati da un aggettivo numerale cardinale e da un ordinale (un terzo, due quinti, quattro decimi, ecc.)" ("numerali", Frazionari), and 1/2 is "un mezzo" (Vocabolario Treccani, "mezzo", 5: "un mezzo, una metà"). The ordinal is plural after a numerator other than one, and a denominator above 100 other than 1000 stays as written: `7/1000` reads as "sette millesimi". Before a noun, mezzo is an adjective that agrees with it ("numerali", Frazionari: "mi darebbe mezzo chilo di patate e mezza lattuga?"), so 1/2 before a noun of the noun list reads "mezzo" or "mezza", and before another lowercase word it stays as written. Every other fraction has "il valore di nomi" ("numerali", Frazionari), so the noun it counts follows "di", as in `I 3/4 della popolazione`. Before a word that is not "di" or one of its forms, as in `2/3 milioni`, `l'anno scolastico 23/24 in via` or `onde alte 3/4 metri`, the slash writes a range, a pair or a score, and the fraction stays as written. The Vocabolario Treccani, "barra", 7, gives the slash these uses: "per separare il numeratore e il denominatore d'una frazione", "per separare due o più termini di un'alternanza" and "per separare due o più numeri costituenti altrettanti termini di un'espressione composta (per es.: c. c. p. 5/7128, conto corrente postale 7128 dell'ufficio regionale 5)". Before "di" with no article, the noun after "di" tells the uses apart. A unit name of CLDR names the measure that the fraction divides, as the Vocabolario Treccani, "frazione", 2a, writes it: "ogni ora o f. di ora", "per una f. di secondo". So `3/4 di litro` reads as "tre quarti di litro". Another noun, as in `tredici milioni più 6/7 di bonus`, may be the noun of two amounts whose scale word or unit the text leaves out, "sei o sette milioni di bonus", so the pair stays as written. With an article the noun is the whole, "una esigua f. dell'assemblea" (the same entry), and the fraction reads. A fractional numeral counts parts of a whole: "I numerali frazionari indicano una frazione, ovvero una parte o più parti di una quantità intera" ("numerali", Frazionari). A pair with the numerator 0, as `servizi sperimentali 0/6.`, counts no part, so the slash writes one of its other uses and the pair stays as written. "e" joins "due parti del discorso che nella proposizione compiono il medesimo ufficio" (Vocabolario Treccani, "e", 1), so a pair after another pair and "e" or "o" has the form of the first pair. The first pair stays as written before "e", so the second stays as written too, as `16/19` in `ore 10/13 e 16/19.`, unless a word after it reads it, as "della" in `tra 1/3 e 2/3 della popolazione`. `half_links` names the words after which 1/2 is still the noun "un mezzo" ("mezzo", 1: "ancora un mezzo di vino"). A mixed number of a half reads the whole part, "e" and the noun "mezzo", "metà di un intero" (Wikizionario, "mezzo", sostantivo 1: "È alto un metro e mezzo", "Sono le otto e mezzo"); Accademia della Crusca, "Mezzo / mezza", allows both "le tre e mezzo, cioè le tre più il mezzo" and "le tre e mezza, sottintendendo ora", so the half is "mezzo" in every gender. The noun that the number counts stands between the whole part and the half, as "un metro e mezzo" writes it, so `2 1/2 metri` stays as written. No source gives the reading of a mixed number of another fraction, so it stays as written.

### Percentages and expressions

A percentage is the number and "per cento" (Vocabolario Treccani, "per cento": "n per cento (simbolo: n%)").

An expression reads its operators by the Vocabolario Treccani: "più" ("quattro più cinque è uguale a nove (in simboli: 4 + 5 = 9)"), "meno" ("tredici meno otto è uguale a cinque"), "per" ("a × b [...] si legge: a per b") and "è uguale a" for `=`. The dimension mark `×` of a measure reads "per" too. A slash pair before an operator and a whole number, as in `Pro Recco 3/6 + 2 rigori`, is no operand that the file reads: the slash may write a fraction, "termini di un'alternanza" or "termini di un'espressione composta" (Vocabolario Treccani, "barra", 7), and here it writes a score. The pair stays as written, and the operator and the number read: "3/6 più due rigori" ("più": "più tre (+ 3)").

### Units

Unit words and the gender of each unit come from CLDR 49 (`cldr-units-full`, the `long` patterns of the variety): `5 km` reads as "cinque chilometri". CLDR gives `duration-hour` the feminine gender, and the article form una elides as before a noun, so `1 h` reads as "un'ora". A unit name of the noun list takes the gender of the list, so `1 mi/h` reads as "un miglio all'ora" ("miglio" is masculine, as above). A unit with no CLDR gender takes the gender of its first word in the noun list. A symbol that cannot be a plain word, such as `km/h` or `°C`, reads with no list. `unit_symbols` names the symbols made only of letters that read as units. `spaced_unit_symbols` names the symbols that read only after a space, so `30 s` reads as "trenta secondi" and a decade as `anni 80s` stays as written. `number_word_units` names the symbols that read after a number written in words, which numtag reads: `cinque mm` reads as "cinque millimetri" and `tre virgola cinque cm` "tre virgola cinque centimetri". A symbol after any other word stays as written. It holds no single letter, as in `Le prime due s.`, because a letter may end a word. `unit_first_symbols` names the symbols that read before a number, in lowercase: `mm 5` and `mm. 5` read "millimetri cinque". It holds no `min` ("minimo", as in `età min 18`), no `km` (a road position, as in `dal km 12`), and no `dl` or `cl` (`dl 34` may cite a decreto-legge, `cl 5` a class). A number with a leading zero, as in `kg 070`, is a code. After a word of `label_determiners`, as in `al cm 5`, the symbol stays as written. The unit takes the plural name whatever the number, as `mm 1` shows.

`unit_aliases` reads two written forms as a CLDR unit. `mcg` reads as `µg`, the microgram: the Ministero della Salute, Raccomandazione n. 18, names "μg [...] come anche mcg" and asks for "microgrammi" in full. `mL` reads as `ml`, because the same text writes "ml o mL". `cc` stays as written: after a number it is also the Codice civile, as in `art. 2043 cc`.

### Ranges

A hyphen or an en dash between two whole numbers, with no space, writes a range, a span of years or a score. The source of this reading is a design rule for spoken input, not a grammar. A speaker who reads such a pair says the two numbers and no word between them, so the file puts no word there. It does not add "a" or "da ... a", because the written text does not show which of them the speaker uses. So `2012-2014` reads as "duemiladodici duemilaquattordici" and `5-0` as "cinque zero". A number with more than four digits or a leading zero, a pair after a word of `phone_words`, or a pair with a word of `code_words` (as `tel.`, `numero` or `ISBN`) in the two words before it, can be part of a code or a telephone number, so the pair stays as written. A month name after the pair, or a cue of `date_cues` or a weekday before a pair that can be a day and a month, can make a date, so the pair keeps its date reading or stays as written.

### Roman numerals

A Roman numeral before `secolo`, or after a masculine name of `roman_names`, reads as an ordinal (Accademia della Crusca, consulenza 1077: "*XVII secolo* sta per *diciassettesimo secolo*"; "con nomi di re o papi [...] l'ordinale si pospone: *Enrico VIII*"). So `XXI secolo` reads as "ventunesimo secolo" and `Giovanni XXIII` "Giovanni ventitreesimo". No source gives a feminine name an ordinal, so `Elisabetta II` stays as written.

A Roman numeral after a noun of `roman_nouns_after` reads as an ordinal that agrees with the noun: `capitolo IV` reads as "capitolo quarto" and `sezione III` "sezione terza". `roman_feminine_nouns` names the feminine nouns. Crusca 1077 says that in figures the ordinals "sono spesso rappresentati con i numeri romani" and that the ordinal follows "quando si vuole sottolineare una certa sequenza numerica"; Treccani, "numerali", gives "atto secondo, scena quarta". Only atto and scena are printed with their ordinals in the sources. The other nouns of a part of a work (capitolo, volume, tomo, libro, canto, articolo, paragrafo, titolo, sezione) extend that rule (design choice). `parte` is not listed: it also heads idioms such as `a parte X e Y`. A numeral that `e` or `o` or a comma joins to a numeral after such a noun belongs to the same noun, so `capitoli IV e V` reads as "capitoli quarto e quinto" and `sezioni I, II e III` "sezioni prima, seconda e terza"; a lone `I` stays, because it is as often an article (`roman_article_numerals`), as in `capitolo I dati`. Above 39 and before a full stop and a capital letter (`capitolo V. Rossi`) a lone numeral stays as written.

### Currencies

Currency names and currency symbols come from CLDR 49 (`cldr-numbers-full`, `currencies.json` of the variety): `15 €` reads as "quindici euro", because CLDR `it` gives the euro one name for every plural category, and the Vocabolario Treccani, "euro", marks it "s. m. [...] invar.". The word "euro" after an amount reads as the sign does, so `8,50 euro` reads as `8,50 €`. `currency_symbols` names the ISO 4217 codes that read, because a symbol of letters reads only from that list. CLDR gives a currency no gender, so 1 takes the gender of the first word of the currency name in the noun list: "un euro", "una sterlina britannica". `$` and `USD` read as "dollaro", as the German and English files read them: the word also names the dollar of other countries (Vocabolario Treccani, "dollaro": "Anche unità monetaria di altri paesi [...]: d. canadese, australiano"). An amount next to `¥` stays as written, with its number, because CLDR `it` gives the sign to the yen and the yuan; the core `kept_money` keeps it. Two decimals read as the minor unit after "e", so `10,50 €` reads as "dieci euro e cinquanta centesimi", and other decimals read as a decimal number before the currency name. The minor unit of the euro and of the franc is the centesimo (Vocabolario Treccani, "centesimo", 2b: "Moneta che vale la centesima parte di un'euro, di una lira o di altra unità monetaria"), of the dollar the cent (the same entry: "cent negli Stati Uniti d'America"), and of the pound the penny ("penny": "pl. pence [...] usato in ital. al masch. [...] alla 100a parte della sterlina"). `currencies` gives these names, and the gender of a name that the noun list does not hold. A scale word takes "di" before the currency name, also after an amount in digits: `€ 2 milioni` and `2.000.000 €` read "due milioni di euro".

### Symbols

A character that no other form claims reads by its CLDR 49 annotation name (`cldr-annotations-full` and `cldr-annotations-derived-full`) of the variety.

### Titles and abbreviations

A title reads as its full word before a name, in the short form that the word takes there (Vocabolario Treccani, "signore", 2: "il signor Rossi [...] al sig. Mario Rossi"; "dottore", 2: "si abbrevia in dott. o dr.", and "il dottor Graziano"; "professore": "il professor Mario Rossi"). The feminine forms do not shorten: "sig.ra" ("signora": "Alla sig.ra Luisa Rossi"), "sig.na" ("signorina": "Alla sig.na Claudia Bianchi"), "dott.ssa" ("dott.": "abbreviando dottoressa in dott.ssa") and "prof.ssa" ("prof.": "per il femm. professoressa si usa o prof. o, volendo evitare equivoco, prof.ssa"). Those entries also let the short form name a woman: "Le stesse abbreviazioni si possono usare anche con riferimento a donna" ("dott."), and "per il femm. professoressa si usa o prof." ("prof."). So `prof.`, `dott.` and `Dr.` read the feminine word, "professoressa" or "dottoressa", when the determiner of their noun phrase is a word of `feminine_determiners`, as in `la prof. Gallo`, and the masculine word in other places. Between the determiner and the title may come words of `possessives` and `title_adjectives`, and any other word ends the noun phrase, as in `Questa mattina Prof. Rossi`. An adjective of `title_adjectives` with a gender gives the title that gender in a letter heading, where only adjectives come between the start of the line and the title: `Egregia Dott. Neri` reads as "Egregia dottoressa Neri" (Accademia della Crusca, consulenza 33625: "è corretto scrivere sia Egregio signor Bianchi sia Egregia dottoressa Rossi"; Vocabolario Treccani, "egregio": "Si adopera spec. negli indirizzi e nelle intestazioni delle lettere"). The list holds the superlatives of the heading too: "Il superl. gentilìssimo è spesso usato negli indirizzi e nell'intestazione delle lettere" ("gentile"), "illustrissimo" "nelle intestazioni epistolari", and "chiarissimo" "in partic. ai professori universitarî". Two adjectives of different genders, a determiner and an adjective of another gender, or an adjective after another word that stops the walk leave the title as written: in `Come nota Prof. Rossi` and `Lo nota Prof. Rossi` the word "nota" is a verb. `la nostra Dott. Ferri` reads as "la nostra dottoressa Ferri", and `La cara prof. Marini` "La cara professoressa Marini". The Vocabolario Treccani, "sig.", gives only "Abbreviazione di signore", and "signora" gives "sig.ra" for the feminine. After a feminine determiner `sig.` reads as "signora", the title that agrees with the determiner, as in `La sig. Rossi`. The word is lowercase, as these entries write it, and takes a capital only where a clause starts. "ecc." reads "eccetera" ("ecc.": "Abbreviazione di eccetera"), "art." before a number "articolo" ("art.": "Abbreviazione grafica di articolo"), and "pag." before a number "pagina" ("pagina": "vedi a pagina (abbrev. p. o pag.) 40").

### Varieties and number marks

it-IT and it-SM write the decimal comma and the group mark `.`, and it-CH the decimal point and the group mark `'` (CLDR 49 number symbols of `it`, `it_SM` and `it_CH`). In it-CH a decimal point reads as a decimal, as in `2.5 km`, `3.14159` and `CHF 12.50`, except in the forms that Italian text also writes with the point. A point before three digits may be a thousands group, as in `1.000` (CLDR `it`), and a lone point before three digits fits both readings (CGPM 2003, Resolution 10: the decimal marker "shall be either the point on the line or the comma on the line"). An hour up to 24, the point and two digits up to 59 may be a clock time, as in `alle 8.00` of FLORES-200 devtest, when no amount, measure or percentage claims it. These forms stay as written, and so does a number with a letter right after its digits, as `802.11g` of FLORES-200 devtest: the letters make the name of a standard or a model, not a unit. In every variety, a number with a decimal comma right after a word of `time_words`, as `ore 15,00`, stays as written when it may be a clock time: a clock time reads only with `:` or `.`, and no source gives the comma as a mark of the clock.

A sign after an opening bracket and before one space and a decimal or a number with a mark after it, as `(- 2,8%)`, stays as written with the number and its form: the space parts the sign from the number, so it may be a minus or a dash. So does a whole number with one word or symbol after it before the closing bracket, as `(- 9 km)`: as a minus the sign gives "meno nove chilometri", and as a dash "nove chilometri". A whole number alone after the sign, as `(+ 2)`, reads as a cardinal, as in a language with no file.

1 with a sign reads "uno". Before a plural noun, as in `-1 gradi`, that is the form the sources give: "meno uno gradi". uno takes the form of the indefinite article only before a noun that the article can stand before ("numerali": "Il numerale cardinale uno subisce apocope là dove la subirebbe l'articolo indeterminativo"), and the article stands before no plural noun. The full form stands with a plural unit name in the Vocabolario Treccani, "uno": "nel registrare la quantità delle merci: olio, litri uno". The reading "meno un grado" needs the singular noun, and text outside a span stays as written. An acute or a grave accent next to a letter, as in `l´Italia`, stands for an apostrophe or a quotation mark and stays as written.

### Dates and clock times

The words of a date, a clock time and a year come from `chronologia.spoken` (`design.md#design-5-4`), and so do the month names. A numeric date reads in the order day, month, year. In `25 dicembre 2024` the day and the month read as a date, and the year as a cardinal. The first day of a month is an ordinal: the Accademia della Crusca, consulenza 1077, "per il giorno iniziale di un mese si usa l'ordinale: il primo ottobre (o il 1° ottobre)", and consulenza 86, "il 1/2/2003 (cioè il primo febbraio duemilatré)". Consulenza 86 quotes Luca Serianni, Grammatica italiana, IV.60: "Per i giorni del mese si usa l'ordinale per il giorno iniziale [...], ma il cardinale per i giorni successivi". The same answer chooses the article of a date by its reading: "si considera il modo in cui tali date vengono pronunciate e quindi si scriverà il 1/2/2003", and "l'11/10/1989 [...] (seguendo la pronuncia della data: l'undici ottobre millenovecentoottantanove)". An elided article before 1 thus writes the reading "uno". Consulenza 1077 names that reading and that spelling as one form: "il primo ottobre (o il 1° ottobre) è meglio di *l'uno ottobre o *l'1 ottobre; va però notato che quest'ultimo uso, seppure sconsigliabile, è in crescita". The Vocabolario Treccani, "uno", gives the cardinal after the elided article: "l'ordine è dell'uno (più spesso del primo) del mese (cioè del giorno 1)". So day 1 after an elided article reads "uno", and the article stays as written: `dall'1 dicembre` reads as "dall'uno dicembre", and `l'1/2/2003` "l'uno febbraio duemilatré". `l'1° maggio` writes the ordinal mark after an article that the ordinal does not take, so it stays as written. A day above 12 and a month with a slash and no year, right after a definite article or a preposition joined with one of `date_words`, read as a date too: `il 13/11` reads as "il tredici novembre". With a day of 12 or below the pair may be a fraction, a time signature, a day range or a rating, as in `Il 3/4 è una frazione`, `il 4/4`, `del 3/4 luglio` and `il 5/10 in pagella`, so it stays as written. So do `24/7` (`kept_day_months`) and a pair before a form of di and a word, as in `il 31/12 del quinto anno`. A year reads as one cardinal word, as "duemilaventidue" (the Accademia della Crusca, consulenza 20176, which reports the media form "venti ventidue anziché [...] duemilaventidue"). A clock time with `:` or `.` reads after a word of `time_words`, as in `alle 14:30`: "alle quattordici e trenta". A whole hour 0 or 12 reads "mezzanotte" or "mezzogiorno" (Vocabolario Treccani, "mezzanotte": "in partic. a mezzanotte", "verso m."), and before it "alle", "dalle" and "delle" become "a", "da" and "di": `alle 12:00` reads as "a mezzogiorno". The hour 1 is "l'una": the Accademia della Crusca, consulenza 236, "mostrano pressoché generalizzato l'uso di l' / all'una", so `alle 1:30` reads as "all'una e trenta". `time_articles` gives these forms. After "le", which cannot stand before mezzogiorno, 0 and 12 read the 24-hour form: `Sono le 12:00` reads as "Sono le dodici".

### Telephone numbers

A run of digits with phone evidence reads digit by digit. Wikipedia, "Telephone numbers in Italy": "Italian regulations prescribe no fixed rules for grouping the digits of telephone numbers for printing or display. [...] a telephone number is likely to be written or pronounced differently by different people". No source gives one spoken grouping, so the file follows es and de and reads every digit alone. A leading `+` reads as "più" and `00` "zero zero", then the country code digit by digit: "The country code for calling Italy from abroad is 39" and "the international call prefix is 00". The plan of Italy holds no trunk prefix, because the `0` of a landline number belongs to the number: "Since 1998, the leading 0 of landline numbers has to be included also when calling from abroad". The phone words come from the Wikizionario: "telefono" ("dispositivo elettronico per lo scambio a distanza di voce e suoni con segnali elettrici", "Numero di telefono 159"), "telefonino" ("telefono cellulare"), "cellulare" ("telefono portatile per lo scambio a distanza di voce e suoni"), "fax" ("abbreviazione di telefax"), "telefonare" ("comunicare con un telefono"), "telefona" ("seconda persona singolare dell'imperativo di telefonare"), "chiamare" (synonym "telefonare") and "chiama" ("seconda persona singolare dell'imperativo di chiamare"). The short codes are the numbers of Wikipedia, "Telephone numbers in Italy": "112" (Carabinieri), "113" (Polizia di Stato), "114" (helpline for children), "115" (Vigili del Fuoco), "117" (Guardia di Finanza) and "118" (regional emergency service). The shapes follow the same page: "Landline numbers start with the digit 0 and are 6 to 11 digits long", "Mobile telephone numbers start with the digit 3 and are generally ten digits long", with "the space character, the dot, full stop, and the hyphen" as marks. A run joins a named run after "e" ("usato per enfatizzare l'ultimo elemento di una lista") or "o" ("oppure"). The article "il" and the articulated preposition "al" of `function_words` may stand between a phone word and a short code, as in `chiama il 112` and `telefona al 113` (Wikizionario, "il": "articolo determinativo maschile singolare"; "al": "contrazione di a ed il"). Two years that a dash or a space joins, a number of three digits before or after a year, a number with full-stop groups, and a group that starts with `00` before a dash and thousands groups have no phone evidence: `00` is the international call prefix, not the start of an area code.

### Letter names

`letter_names` gives the name of each letter, for the say-as `characters` reading of a run. Vocabolario Treccani gives 17 of the names, each in the entry of the letter: c ci, d di, f effe, g gi, h acca, k cappa, m emme, p pi, q cu, r erre, s esse, t ti, v vu, w vu doppia, x ics, y ipsilon and z zeta (for example "Nome della consonante C, e del segno che la rappresenta"). Wikipedia, "Alfabeto italiano", is the only source of b bi, e e, i i, j i lunga, l elle, n enne, o o and u u: a silver source. The Treccani entry for "a" gives no Italian name for the letter, only "il suo nome greco alfa", so "a" reads "a" from the same Wikipedia table. Treccani lists "kappa", "vi", "doppia vu" and "i greca" as other names; the table holds the first one given. A digit of a run reads as a digit word. The file offers no `LETTERS` form, because it holds no syllable sets that tell an acronym from a spelled sigla.

`letter_code_letters` names the letters that the option `letter_code` reads before 1 or 2 digits, as in `L4`. A transcript of speech writes the letter names as separate words and the digits as words. The KIParla transcription conventions say so: "the Italian letter-names as separate words, digits as words: `elle due`, not `l due`, `l 2`, or `LD`."

### Option keys

`date_cues` names the words after which `DateNumbers` reads a day and a month with no year as numbers, as in `del 20-7`. `no_date_words` names the words after which three numbers that spaces part are no date, as in `tel 02 6 2026`. `no_date_after` names the words that make a pair of numbers a count, as in `del 5-6 volte`. `date_cues_dash` names the cues for a pair that a hyphen parts, which is more often a range than a date. The keys only reach the option `numeric_date`.

### Punctuation names

`punctuation_names` gives the words of each mark for the option `punctuation`. The names come from the Enciclopedia dell'Italiano Treccani: "Il punto (o punto fermo)", "Il punto e virgola", "due punti", "parentesi tonde ‹(› ‹)›", "Il punto interrogativo", "Il punto esclamativo (detto talvolta anche punto ammirativo)", "La virgola" and "la lineetta (o trattino lungo: ‹–›) e il trattino"; from the Vocabolario Treccani, "puntino": "puntini di sospensione"; and from the Nuovo De Mauro, "barra": "segno grafico costituito da una lineetta verticale o obliqua". A hyphen with a space on each side reads "trattino" and so do the two dashes, which the Enciclopedia calls "lineetta"; this is a design choice, as are "aperta parentesi" and "chiusa parentesi", which are dictation commands, and "a capo" for a line break. The Enciclopedia uses "a capo" in "l’“a capo” alla fine di ogni turno" for the break, not as a command. 

## Sources

The rules cite the Vocabolario Treccani, the Enciclopedia dell'Italiano Treccani, entry "numerali", and the answers of the Accademia della Crusca. The unit names, the currency names and the symbol names come from CLDR. The gender of a noun comes from `text2spoken/data/wiktionary/it_noun_genders.json`, which `scripts/extract_noun_genders.py` makes from the categories "Italian masculine nouns" and "Italian feminine nouns" of the English Wiktionary (CC BY-SA 4.0). It also lists the words of the categories of Italian prepositions, conjunctions, adverbs, pronouns, determiners and articles. The file `text2spoken/data/wiktionary/LICENSE` gives the licence and the attribution. The section [Rules and sources](#rules-and-sources) quotes the entry of each rule.

Each test row in `tests/data/it.tsv` names a source for its reading. No native speaker has checked any row.

## Limits

Italian leaves these forms as written, or reads them as shown:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Scegli tra il 1 e il 2 di marzo.` | `it-IT` | Scegli tra il 1 e il due di marzo. | 1 after an article and before a conjunction stays as written: the file has no rule for the elided form "l'uno". |
| `Siamo a 46° nord.` | `it-IT` | stays as written | `°` before a word that is not a noun of `ordinal_nouns` writes an angle or a coordinate, and `°` alone reads no unit. |
| `È il 2500000º cliente.` | `it-IT` | stays as written | An ordinal above 999999 stays as written, because no source gives its form. |
| `Il totale è 6.000 franchi.` | `it-CH` | stays as written | In `it-CH` three digits after the point may be a thousands group. |
| `La riunione è 8.00.` | `it-CH` | stays as written | In `it-CH` an hour and two digits after the point may be a clock time. With a time word, as in `alle 8.00`, it reads as a time. |
| `Il 3,5% dei voti.` | `it-CH` | stays as written | `it-CH` reads no decimal comma. |
| `Costa 2.500 ¥.` | `it-IT` | stays as written | `¥` belongs to the yen and the yuan in CLDR, so an amount next to it stays as written. |
| `Le corsie sono larghe 3,50 metri.` | `it-IT` | Le corsie sono larghe tre virgola cinque zero metri. | The digits after the decimal mark read one by one, as the CLDR spell-out rule reads them. |
| `Il dott. Rossi, tel. 02 123456, arriva` | `it-IT` | Il dottor Rossi, tel. zero due uno due tre quattro cinque sei, arriva | With `punctuation="spoken"` the stop of `tel.` reads "punto", because the word has a vowel and no table holds it. A caller adds `tel.` to `lexicon`. |
| `Vitamina C.` | `it-IT` | Vitamina C. | With `punctuation="spoken"` the stop after a single capital letter stays, because it may end an initial. The sentence end of this text then reads no "punto". |
| `Antonio oggi compie 41 anni.` | `it-IT` | Antonio oggi compie quarantuno anni. | A compound in uno keeps its full form. Before a noun the short form "quarantun anni" is also correct. |
| `Un m di corda.` | `it-IT` | stays as written | `un` or `una` before a single-letter symbol may be an article, so the symbol stays. A symbol of two letters or more reads, as in `Un mm di pioggia.` |
| `Dista duecento m.` | `it-IT` | stays as written | A single-letter symbol after a number word stays, as it may be a letter. |
| `Età min 18.` | `it-IT` | Età min diciotto. | `min` before a number may be "minimo". |
| `Dal km 12 al km 15.` | `it-IT` | Dal km dodici al km quindici. | `km` before a number marks a road position. |
| `Al cm 5.` | `it-IT` | Al cm cinque. | After an article or an articulated preposition the symbol stays as written. |
| `Guarda la m.` | `it-IT` | stays as written | A symbol after a word that is no number stays as written. |
| `Peso KG 70.` | `it-IT` | Peso KG settanta. | Only a lowercase symbol reads before a number. |
| `Lunghezza m 5.` | `it-IT` | Lunghezza m cinque. | A single-letter symbol reads before no number. |
| `Ha 10.000.000 follower.` | `it-IT` | stays as written | A number that ends in a scale word reads before a noun of the noun list, its regular plural and a function word that is no noun. The loanword "follower" is in neither list, and a word that no list holds may be a verb. |
| `Il negozio apre alle ore 15,00.` | `it-IT` | stays as written | After a time word, an hour, a comma and two digits up to 59 may be a clock time, and the file reads a clock time only with `:` or `.`. |
| `Ci sono onde alte 3/4 metri.` | `it-IT` | stays as written | A fraction is a noun, so the noun it counts follows "di", as in `I 3/4 della popolazione`. Before another word, as `metri`, `milioni` or `per cento`, two numbers with a slash write a range, a pair or a score, and the text does not show which. 1/2 before a noun reads "mezzo". |
| `Più 6/7 di bonus.` | `it-IT` | stays as written | Before "di" with no article, a fraction reads only before a unit name, as in `3/4 di litro`. Another noun may count two amounts, here six or seven million. |
| `Il 3/4 è una frazione.` | `it-IT` | stays as written | With `numeric_date="numbers"` it reads "Il tre quattro è una frazione." A cue word before two numbers with a slash makes a date, and a fraction after a cue word is not told from a day and a month. |
| `Servizi sperimentali 0/6.` | `it-IT` | stays as written | A fraction counts one or more parts of a whole, and 0 counts none. The slash writes a range, a pair or a score. |
| `Ore 10/13 e 16/19.` | `it-IT` | stays as written | Two pairs joined by "e" have one form. The first pair stays as written before "e", so the second stays as written too. |
| `l´Italia è bella.` | `it-IT` | stays as written | An acute or a grave accent next to a letter stands for an apostrophe or a quotation mark, so it reads no symbol name. |
| `Il dato scende (- 2,8%) oggi.` | `it-IT` | stays as written | A space parts the sign from the number after a bracket, so the sign may be a minus or a dash. A number with a unit, as `(- 9 km)`, also stays as written. A whole number alone, as `(+ 2)`, reads "(+ due)". |
| `Una temperatura di -1 gradi.` | `it-IT` | Una temperatura di meno uno gradi. | 1 with a sign reads "uno". The reading "meno un grado" needs the singular noun, and the file changes no word outside a number. |

---
[← French](fr.md) · [Home](../index.md) · [German →](de.md)
