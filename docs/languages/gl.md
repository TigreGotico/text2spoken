# Galician

<!-- agent-hint
covers: what the Galician file reads, its variety, options, sources and limits.
source: text2spoken/lang/gl.py, tests/data/gl.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/gl.md`
see: ca.md, ../how-it-reads.md
-->

The file `text2spoken/lang/gl.py` reads Galician. Its number words come from the numtag writer, which the base install holds.

## What it reads

The file reads cardinals, ordinals, decimals, fractions, money, measures, percentages, abbreviations, symbols, emoji and lexicon entries. A number agrees with the noun after it. The file finds the gender of the noun from its ending, -a feminine and -o masculine, and from a short table of nouns that the ending does not give. A unit and a currency give their own gender.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Teño 3 gatos.` | `gl-ES` | Teño tres gatos. |
| `Hai 22 alumnos e 43 profesores.` | `gl-ES` | Hai vinte e dous alumnos e corenta e tres profesores. |
| `Hai 900 libros.` | `gl-ES` | Hai novecentos libros. |
| `Na parroquia somos 117 veciños.` | `gl-ES` | Na parroquia somos cento dezasete veciños. |
| `No ano 2024.` | `gl-ES` | No ano dous mil vinte e catro. |
| `Custa 1.234 €.` | `gl-ES` | Custa mil douscentos trinta e catro euros. |
| `A cantidade é de 316,72 €.` | `gl-ES` | A cantidade é de trescentos dezaseis euros con setenta e dous céntimos. |
| `Deixoume 1.000 euros.` | `gl-ES` | Deixoume mil euros. |
| `Tocoulle 1.000.000 de euros.` | `gl-ES` | Tocoulle un millón de euros. |
| `Hai 1 000 000 de persoas.` | `gl-ES` | Hai un millón de persoas. |
| `Estamos a -3 graos.` | `gl-ES` | Estamos a menos tres graos. |
| `Gañou por 2,5 puntos.` | `gl-ES` | Gañou por dous coma cinco puntos. |
| `Rebaixáronme o 50 % do prezo.` | `gl-ES` | Rebaixáronme o cincuenta por cento do prezo. |
| `Gasta 1/3 do soldo na vivenda.` | `gl-ES` | Gasta un terzo do soldo na vivenda. |
| `Comeu 2/3 da torta.` | `gl-ES` | Comeu dous terzos da torta. |
| `Tocoulle 2/29.` | `gl-ES` | Tocoulle dous vinte e noveavos. |
| `Custa 21 €.` | `gl-ES` | Custa vinte e un euros. |
| `Custou 20 millóns €.` | `gl-ES` | Custou vinte millóns de euros. |
| `Pagou 10 $.` | `gl-ES` | Pagou dez dólares. |
| `O saco pesa 50 kg.` | `gl-ES` | O saco pesa cincuenta quilogramos. |
| `Agardou 2 h.` | `gl-ES` | Agardou dúas horas. |
| `Agardou 21 h.` | `gl-ES` | Agardou vinte e unha horas. |
| `Agardou 200 h.` | `gl-ES` | Agardou duascentas horas. |
| `Marcaban 35 °C.` | `gl-ES` | Marcaban trinta e cinco graos Celsius. |
| `Vai a 20 km/h.` | `gl-ES` | Vai a vinte quilómetros por hora. |
| `O Dr. Pérez e a Dra. Vidal.` | `gl-ES` | O doutor Pérez e a doutora Vidal. |
| `Falei coa D.ª María.` | `gl-ES` | Falei coa dona María. |
| `No zoolóxico hai leóns, tigres, xirafas etc.` | `gl-ES` | No zoolóxico hai leóns, tigres, xirafas etcétera. |
| `Vexa a páx. 12 e o art. 5.` | `gl-ES` | Vexa a páxina doce e o artigo cinco. |
| `Vexa o § 8 do artigo.` | `gl-ES` | Vexa o parágrafo oito do artigo. |

The conjunction "e" joins the tens and the units, as the Normas ortográficas e morfolóxicas do idioma galego (NOMIG) write them: "vinte e dous", "trinta e unha". No "e" follows a hundred or "mil": the NOMIG write "cento un, cento unha", the Dicionario da Real Academia Galega writes "douscentos doce", and the style guide of the Escola Galega de Administración Pública writes the year "dous mil dez".

A decimal with one digit after the comma reads the whole part, "coma" and the digit: DRAG "coma", "Dous coma cinco puntos (2,5)". A bare decimal with two or more digits reads the Xunta way: Xunta de Galicia, Números racionais, unidade 8, sec. 1.1, "16,725 → dezaseis unidades e setecentas vinte e cinco milésimas". The source covers a bare number only: with a word before or after it, as before a unit, in a percentage and in an amount of money, a decimal reads "coma", as in "1,25 kg". A fraction reads with the names of the NOMIG, from "medio", "terzo" and "cuarto" to "décimo", and "centésimo" and "milésimo", before `de`, `do`, `da`, `dos` or `das`, or at the end of a clause. From 11 to 99, the name of the part is the cardinal and "-avo", as in "dezaseisavo".

An ordinal in figures, a number and `ª`, `.º` or `.ª`, reads the NOMIG ordinal. A number and a bare `º` stays as written, because `º` is also the degree sign. `º` gives the masculine and `ª` the feminine. A compound ordinal takes the gender only on its last element, as NOMIG section 16.2 states.

An amount reads in the gender of its currency. The file gives the euro and the dollar the masculine. A unit takes its gender from the Dicionario da Real Academia Galega, so the hour takes the feminine, as the table above shows. A number with the group mark before a word with no known gender reads only when its words are the same in both genders. A scale word before the currency takes "de", as in "vinte millóns de euros".

## Varieties

| Tag | Notes |
| --- | --- |
| `gl-ES` (the default variety) | Galician, by the norm of the Real Academia Galega. |

## Options

| Option | Values | Default (`gl-ES`) |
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

| Written | Tag | Spoken | Spoken (`default_gender=FrozenMap({"gl": GrammaticalGender.FEMININE})`) |
| --- | --- | --- | --- |
| `Teño 1.` | `gl-ES` | Teño un. | Teño unha. |
| `Teño 2.` | `gl-ES` | Teño dous. | Teño dúas. |
| `Teño 21.` | `gl-ES` | Teño vinte e un. | Teño vinte e unha. |
| `Teño 300.` | `gl-ES` | Teño trescentos. | Teño trescentas. |

The file always reads the comma as the decimal mark. The full stop, the space, the no-break space and the narrow no-break space are group marks.

## Sources

The rules cite the Normas ortográficas e morfolóxicas do idioma galego of the Real Academia Galega and the Instituto da Lingua Galega, the Dicionario da Real Academia Galega, and the article on abbreviations, symbols and acronyms by Carlos Díaz Abraira in Cadernos de Lingua, the journal of the Real Academia Galega. Currency names, unit names and the names of symbols and emoji come from CLDR 49. The docstring of [`gl.py`](../../text2spoken/lang/gl.py) quotes the source of each rule.

Each row in `tests/data/gl.tsv` cites a source. Guard rows pin text that the file leaves as written, because a wrong reading is worse than none. No native speaker has checked the rows.

## Limits

The file reads no dates, times, ranges, telephone numbers, identifiers, words in capitals letter by letter, idioms, Roman numerals, colours, expressions or web and email addresses. A year in figures reads as a cardinal. `supports("gl")` lists the forms it reads. Galician also leaves these forms as written or reads them in a limited way:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Hai 21 veces.` | `gl-ES` | Hai vinte e un veces. | A noun whose ending gives no gender, and which the table does not hold, takes the masculine. |
| `Viñeron 2.000 persoas.` | `gl-ES` | stays as written | No source of the file gives the gender of a number before "mil", so such a number stays as written before a word. |
| `Estamos a 30º.` | `gl-ES` | stays as written | A bare `º` stays as written, because it is also the degree sign. |
| `O 2.000º visitante.` | `gl-ES` | stays as written | No source of the file gives an ordinal in figures with group marks. |
| `Comeu 1/2 bolo.` | `gl-ES` | stays as written | "medio" agrees with its noun ("media novela"), so 1/2 before a word stays as written. |
| `Chega o 3/4.` | `gl-ES` | stays as written | After `o`, `do` and the other date words, a fraction may be a date, so it stays as written. |
| `Mide 2 1/2 m.` | `gl-ES` | stays as written | A mixed number stays as written. |
| `Custa 0,50 €.` | `gl-ES` | stays as written | No source gives the reading of cents with a whole part of zero, of one decimal digit or of `00`, so such an amount stays as written. |
| `Custa 2,50 $.` | `gl-ES` | stays as written | Cents read only for a currency that has a name for its minor unit, as the euro. |
| `Custa 21 £.` | `gl-ES` | stays as written | CLDR gives the pound no gender, so an amount whose words change in the feminine stays as written. |
| `Custa 20 M€.` | `gl-ES` | Custa vinte M€. | `M€` does not read as "millóns de euros". |
| `Fai -5 €.` | `gl-ES` | Fai menos cinco €. | A negative amount reads the number and keeps the sign. |
| `Sube un +5 %.` | `gl-ES` | stays as written | No source gives the word for the sign `+`, so a number with it stays as written. |
| `Agardou 1,5 h.` | `gl-ES` | stays as written | A decimal whose whole part changes in the feminine stays as written before a feminine unit. |
| `Mide 3 × 4 cm.` | `gl-ES` | stays as written | No source gives the Galician word for the dimension mark. |
| `Gira 90°.` | `gl-ES` | stays as written | The degree sign alone stays as written. |
| `Falou co prof. Díaz.` | `gl-ES` | stays as written | `prof.` is "profesor" or "profesora", and the file does not know the gender. |
| `Un cálculo aprox. do custo.` | `gl-ES` | stays as written | `aprox.` is "aproximado" or "aproximadamente", so it stays as written. |
| `Chegou o 12/03/2024 ás 7:30.` | `gl-ES` | stays as written | chronologia reads no Galician date or time, so a numeric date and a clock time stay as written. |
| `Chama ao 981 123 456.` | `gl-ES` | stays as written | Three groups of three digits may be a telephone number, so they stay as written. |
| `Existen 400 00 casos.` | `gl-ES` | stays as written | A group of two digits after a number is no group of that number, so the run stays as written. |
| `O rei Afonso X.` | `gl-ES` | stays as written | A Roman numeral stays as written. |

---
[← Basque](eu.md) · [Home](../index.md) · [Japanese →](ja.md)
