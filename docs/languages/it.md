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

A range of two numbers that a hyphen or an en dash joins with no space, followed by one space and a unit, reads as the two numbers one after the other. The unit takes the plural name of the second number, and "un" for 1. A range before a word of `range_words` (`giorni`, `settimane`, `mesi`, `anni`, `gradi`) or before the plural name of a unit symbol (`minuti`, `ore`, `millimetri`) reads the same way, and the word stays as written. A range with no unit or word, a word that the lists leave out, three numbers, a space around the dash, a sign before the range, a letter or a digit that touches it, or a month name after it stays as written or keeps its other reading:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Serve un tubo di 2-3 mm.` | `it-IT` | Serve un tubo di due tre millimetri. |
| `Aggiungi 5-10 g di sale.` | `it-IT` | Aggiungi cinque dieci grammi di sale. |
| `Corri 3-4 km.` | `it-IT` | Corri tre quattro chilometri. |
| `Dura 2-3 giorni.` | `it-IT` | Dura due tre giorni. |
| `Aspetta 5-10 minuti.` | `it-IT` | Aspetta cinque dieci minuti. |
| `Ha comprato 2-3 mele.` | `it-IT` | Ha comprato 2-3 mele. |
| `Finì 2-3.` | `it-IT` | Finì 2-3. |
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
| `2-3 volte` | `it-IT` | stays as written | stays as written |
| `3/4 di litro` | `it-IT` | tre quarti di litro | tre quarti di litro |
| `il 3/4 di litro` | `it-IT` | stays as written | stays as written |
| `del 5-6 volte` | `it-IT` | stays as written | stays as written |
| `vinto 3-1` | `it-IT` | stays as written | stays as written |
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

## Sources

The rules cite the Vocabolario Treccani, the Enciclopedia dell'Italiano Treccani, entry "numerali", and the answers of the Accademia della Crusca. The unit names, the currency names and the symbol names come from CLDR. The gender of a noun comes from `text2spoken/data/wiktionary/it_noun_genders.json`, which `scripts/extract_noun_genders.py` makes from the categories "Italian masculine nouns" and "Italian feminine nouns" of the English Wiktionary (CC BY-SA 4.0). It also lists the words of the categories of Italian prepositions, conjunctions, adverbs, pronouns, determiners and articles. The file `text2spoken/data/wiktionary/LICENSE` gives the licence and the attribution. The docstring of [`it.py`](../../text2spoken/lang/it.py) names the entry of each rule.

Each test row in `tests/data/it.tsv` names a source for its reading. No native speaker has checked any row.

## Limits

Italian leaves these forms as written, or reads them as shown:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Arrivano tra 1 e 2 ore.` | `it-IT` | Arrivano tra 1 e due ore. | 1 before "e" or "o" stays as written: uno takes the gender of its noun, and the noun comes later. |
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
| `Le pagine 5-10.` | `it-IT` | stays as written | A hyphen between two numbers writes a range, and a range reads only before a unit or a word of time or measure. The hyphen is no minus sign, so the text never reads "cinque meno dieci". |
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
