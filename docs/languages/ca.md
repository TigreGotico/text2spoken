# Catalan

<!-- agent-hint
covers: what the Catalan file reads, its varieties, options, sources and limits.
source: text2spoken/lang/ca.py, tests/data/ca.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/ca.md`
see: de.md, ../how-it-reads.md
-->

The file `text2spoken/lang/ca.py` reads Catalan. Its number words come from the numtag writer, which the base install holds.

## What it reads

The file reads cardinals, ordinals, decimals, fractions, money, measures, percentages, clock times, abbreviations, symbols, emoji and lexicon entries. A number agrees in gender with the noun, the unit or the currency after it. With no noun, a number reads in the masculine, or in the gender that the caller gives in `default_gender`.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Hi ha 22 alumnes i 43 professors.` | `ca-ES` | Hi ha vint-i-dos alumnes i quaranta-tres professors. |
| `Vam comptar 977 ocells.` | `ca-ES` | Vam comptar nou-cents setanta-set ocells. |
| `Deixa'm 1.000 euros.` | `ca-AD` | Deixa'm mil euros. |
| `Hi ha 1.000.000 de persones.` | `ca-ES` | Hi ha un milió de persones. |
| `Som a -3 graus.` | `ca-ES` | Som a menys tres graus. |
| `El 7è pis i la 3a planta.` | `ca-ES` | El setè pis i la tercera planta. |
| `El 1r. classificat.` | `ca-ES` | El primer classificat. |
| `El valor és 3,14.` | `ca-ES` | El valor és tres coma u quatre. |
| `La nota mitjana és 2,50.` | `ca-ES` | La nota mitjana és dos coma cinc zero. |
| `El 40% de la població activa.` | `ca-ES-valencia` | El quaranta per cent de la població activa. |
| `Ho vol 3/4 de la població.` | `ca-ES` | Ho vol tres quarts de la població. |
| `Va obtenir 1/3 dels vots.` | `ca-ES` | Va obtenir un terç dels vots. |
| `Comencen l'1 de juny.` | `ca-ES` | Comencen l'u de juny. |
| `Va arribar el 21 de juny.` | `ca-ES` | Va arribar el vint-i-u de juny. |
| `L'any 2001.` | `ca-ES` | L'any dos mil u. |
| `Costa 21 €.` | `ca-ES` | Costa vint-i-un euros. |
| `Costa 20 milions €.` | `ca-ES` | Costa vint milions d'euros. |
| `Costa 37,05 €.` | `ca-ES` | Costa trenta-set euros amb cinc cèntims. |
| `Vam pagar 10 $.` | `ca-ES-valencia` | Vam pagar deu dòlars. |
| `Pesa 3 kg.` | `ca-ES` | Pesa tres quilograms. |
| `Són les 20.05.` | `ca-ES` | Són les vuit i cinc. |
| `Són les 20.30.` | `ca-ES` | Són dos quarts de nou. |
| `Va arribar a les 5.15 del matí.` | `ca-ES` | Va arribar a un quart de sis del matí. |
| `Són les 5.15.` | `ca-ES` | És un quart de sis. |
| `Fa 2 h que espere.` | `ca-ES` | Fa dues hores que espere. |
| `Som a 19 °C.` | `ca-AD` | Som a dinou graus Celsius. |
| `Va a 20 km/h.` | `ca-ES` | Va a vint quilòmetres per hora. |
| `El Dr. Puig i la Dra. Vidal.` | `ca-ES` | El doctor Puig i la doctora Vidal. |
| `Porta pomes, peres, etc.` | `ca-ES` | Porta pomes, peres, etcètera. |
| `Vegeu la pàg. 24 i el núm. 5.` | `ca-ES` | Vegeu la pàgina vint-i-quatre i el número cinc. |
| `Vegeu el § 3.` | `ca-ES` | Vegeu el paràgraf tres. |
| `Vegeu els §§ 3 i 4.` | `ca-ES` | Vegeu els paràgrafs tres i quatre. |

A hyphen joins the tens and the units, and the units and the hundreds, as the Ortografia catalana of the IEC writes them. An ordinal is the number and the last letter of its word: `r`, `n`, `t` and `è` give the masculine, and `a` gives the feminine. In `ca-ES-valencia`, `é` also gives the masculine, and `5è` reads in the Valencian form. A full stop after the letter belongs to the ordinal when a lowercase word follows.

A day or a year of a date takes "u", as "vint-i-u" and "dos mil u", not "un", because it shows order and not quantity (CPNL, [Els numerals](https://www.cpnl.cat/gramatica/24/6-els-numerals); IEC, Manual d'estil, chapter XII, sections 2.2.1.3 and 4.2.1; AVL, [Gramàtica normativa valenciana](https://www.upv.es/entidades/spnl/wp-content/uploads/2023/11/gramatica_normativa_valenciana.pdf)). The file reads these numbers as a day or a year:

- a number from 1 to 31 before `de` or `d'` and the name of a month, also in a list or a range of days, as `de l'1 al 21 de juny`;
- a number from 1 to 31 after `el dia` or `del dia`;
- a number from 1000 to 2999 after `l'any` or after the name of a month;
- the day and the year of a say-as `date`.

After `el dia`, `l'any` or a month, a number keeps "un" when the next word may be what it counts, as in `El dia 21 alumnes van venir`. That word is `mil` or a word in -s, and after 1 any word, so `El dia 1 comença` takes no "u". A capitalized word, a function word such as `a` or `és`, and `de`, `del` or `d'` count as no noun.

These numbers also take "un": another year, as in `Va néixer el 1931` or `els anys 2001 i 2021`, and the first day of a range with a dash, as in `1 - 21 de juny`. A number with no noun before a date reads as a range of days, so `En quedaven 21 al 31 de desembre` takes "vint-i-u".

Each digit after the decimal comma reads alone, so the zero of `2,50` stays. The digit 1 then reads "u", the name of the number. A fraction reads as a cardinal and the name of the part. From 5 the part is the ordinal (GIEC 17.2.2), and `ca-ES-valencia` takes the part names of the AVL dictionary. A fraction reads before `de`, `del`, `dels` or `d'`, or at the end of a clause.

An amount reads in the gender of its currency. The file gives the euro and the dollar the masculine. A unit takes its gender from CLDR, so the hour takes the feminine, as the table above shows. A number with the group mark before a noun of unknown gender reads only when its words are the same in both genders. A scale word before the currency takes "de", as in "vint milions d'euros". A scale noun before any other noun also takes "de", because the GIEC, section 17.2.1.2d, puts the preposition between a scale noun and the noun that it counts. A number whose words end in another number word takes no "de".

## Noun gender

A number before a noun takes the gender of the noun. The `noun_gender` table gives the gender of a noun and its plural, from the Diccionari de la llengua catalana (DIEC2) of the IEC. A singular noun that the table does not hold and that ends in -a is feminine, the main feminine class of the GIEC, section 7.2.1.2. The table holds the masculine nouns in -a, such as "problema", "dia" and "idioma" (GIEC, section 7.2.1.1). A noun that DIEC2 marks as masculine and feminine, such as "poeta", is in `common_gender_nouns` and gives no gender, so the number before it reads as a number with no noun. A plural in -es can be masculine or feminine, so only the table gives its gender. A number other than 1 agrees only with a word in -s. A word of `function_words`, such as a preposition or an adverb, is no noun.

## Varieties

| Tag | Notes |
| --- | --- |
| `ca-ES` (the default variety) | Catalan of Spain, by the norm of the IEC. |
| `ca-AD` | Andorra. The words are those of `ca-ES`. |
| `ca-ES-valencia` | Valencian. The words are the forms of the IEC, which the AVL accepts. |

| Written | Tag | Spoken |
| --- | --- | --- |
| `Vam fer 8 km.` | `ca-ES-valencia` | Vam fer huit quilòmetres. |
| `Aproven 4/5 dels alumnes.` | `ca-ES-valencia` | Aproven quatre quints dels alumnes. |
| `Aproven 4/5 dels alumnes.` | `ca-ES` | Aproven quatre cinquens dels alumnes. |
| `El 5è curs i la 5a fila.` | `ca-ES-valencia` | El cinqué curs i la cinquena fila. |

The Diccionari normatiu valencià of the AVL gives "huit", "dèsset" and "cinqué" first, and "vuit", "disset" and "cinquè" as accepted forms. `ca-ES-valencia` reads the first set, and the other varieties read the second. The varieties take their currency and unit names from the CLDR data of their own locale.

## Options

| Option | Values | Default (`ca-ES`) |
| --- | --- | --- |
| `date_order` | changes nothing | - |
| `clock` | changes nothing | - |
| `minute_style` | changes nothing | - |
| `decimal_mark` | changes nothing | - |
| `scale` | changes nothing | - |
| `default_gender` | `feminine`, `masculine` | `masculine` |
| `phone_regions` | changes nothing | - |
| `register` | changes nothing | - |

`default_gender` sets the gender of a number that stands with no noun:

| Written | Tag | Spoken | Spoken (`default_gender=FrozenMap({"ca": GrammaticalGender.FEMININE})`) |
| --- | --- | --- | --- |
| `En tinc 1.` | `ca-ES` | En tinc un. | En tinc una. |
| `En tinc 2.` | `ca-ES` | En tinc dos. | En tinc dues. |
| `En tinc 200.` | `ca-ES` | En tinc dos-cents. | En tinc dues-centes. |

The file always reads the comma as the decimal mark and the full stop as the group mark.

## Sources

The rules cite the Ortografia catalana of the Institut d'Estudis Catalans, the Diccionari normatiu valencià of the Acadèmia Valenciana de la Llengua and the guide "Abreviacions" of the Generalitat de Catalunya. Currency names, unit names and the names of symbols and emoji come from CLDR 49. The docstring of [`ca.py`](../../text2spoken/lang/ca.py) quotes the source of each rule.

Each row in `tests/data/ca.tsv` cites a source. Guard rows pin text that the file leaves as written, because a wrong reading is worse than none. No native speaker has checked the rows.

## Limits

The file reads no dates, ranges, telephone numbers, identifiers, words in capitals letter by letter, idioms, Roman numerals, colours, expressions or web and email addresses. A year in figures reads as a cardinal. `supports("ca")` lists the forms it reads. Catalan also leaves these forms as written or reads them in a limited way:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Té 2.000 cases.` | `ca-ES` | stays as written | A feminine number before "mil" stays as written. |
| `Té 1.234 llibres.` | `ca-ES` | stays as written | A number with the group mark whose words change in the feminine stays as written before a noun of unknown gender. |
| `En tinc 21.` | `ca-ES` | En tinc vint-i-un. | numtag writes "vint-i-un" where the name of the number is "vint-i-u". |
| `En va venir 91.` | `ca-ES` | En va venir noranta-un. | The same: the Ortografia catalana writes "noranta-u". |
| `Els 1rs i les 2es.` | `ca-ES` | stays as written | A plural ordinal stays as written. |
| `La 2.a edició.` | `ca-ES` | stays as written | An ordinal with a full stop before its letter stays as written. |
| `Espera 1/2 hora.` | `ca-ES` | stays as written | "mig" agrees with its noun ("mitja hora"), so 1/2 before a word stays as written. |
| `Vam quedar el 3/4.` | `ca-ES` | stays as written | After `el`, `del` and the other date words, a fraction may be a date, so it stays as written. |
| `Costa 2,5 €.` | `ca-ES` | stays as written | An amount with one decimal, or a currency with no minor unit in the file, stays as written. |
| `Costa 2 £.` | `ca-ES` | stays as written | CLDR gives the pound no gender, so an amount whose words change in the feminine stays as written. |
| `Costa 20 M€.` | `ca-ES` | Costa vint M€. | `M€` and `MEUR` do not read as "milions d'euros". |
| `Fa -5 €.` | `ca-ES` | Fa menys cinc €. | A negative amount reads the number and keeps the sign. |
| `Puja un +5 %.` | `ca-ES` | stays as written | No source gives the word for the sign `+`, so a number with it stays as written. |
| `Un objectiu de 35 mm.` | `ca-ES` | stays as written | CLDR names the millimetre "mil·límetre" and the millilitre "mil·lilitre", and the library reads no name with the middle dot. CLDR gives `m` to the month and to the metre, so it does not read either. |
| `Una sala de 3 × 4 cm.` | `ca-ES` | stays as written | No source gives the Catalan word for the dimension mark. |
| `La Prof. Oliver.` | `ca-ES` | stays as written | `Prof.` is "professor" or "professora", and the file does not know the gender. |
| `Vegeu ∞.` | `ca-ES` | stays as written | A CLDR name with the apostrophe ’, as "signe d’infinit", does not read. |
| `El 12/03/2024.` | `ca-ES` | stays as written | chronologia reads no Catalan numeric date, so a numeric date stays as written. |
| `Les 20.30 és l'hora.` | `ca-ES` | Les vuit i trenta és l'hora. | A quarter reads in the quarter system only after a lowercase "les". After "Les" it reads as minutes. |
| `Va fer les 3.15 km.` | `ca-ES` | stays as written | A unit or a currency after the number shows that it is no time. |
| `Són les 1.05.` | `ca-ES` | stays as written | One o'clock takes the article "la", so "les" with the hour 1 or 13 and minutes other than a quarter stays as written. |
| `Hi ha 1 000 000 de persones.` | `ca-ES` | stays as written | A number with spaces between its groups stays as written. |
| `Truca al 93 123 45 67.` | `ca-ES` | Truca al 93 123 quaranta-cinc seixanta-set. | The file reads no telephone numbers. Two groups that a space parts stay as written, and each other group reads as a cardinal. |
| `El rei Lluís XIV.` | `ca-ES` | stays as written | A Roman numeral stays as written. |

---
[← Arabic](ar.md) · [Home](../index.md) · [Greek →](el.md)
