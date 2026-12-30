# Numbers

<!-- agent-hint
covers: how cardinals, ordinals, decimals, fractions, ranges, Roman numerals, telephone numbers and idioms read.
source: text2spoken/core/recognizers.py, text2spoken/core/numbers.py, text2spoken/core/roman.py, text2spoken/lang/
generated: no
verify: `python scripts/check_doc_page.py docs/numbers.md`
see: dates-and-times.md, languages/en.md, languages/pt.md
-->

This page shows how text2spoken reads numbers: cardinals, ordinals, decimals, fractions, ranges, expressions, Roman numerals, telephone numbers, identifiers and idioms. The page [How it reads text](how-it-reads.md#the-forms) lists the forms, and `supports(lang).forms` gives the forms of one language.

## Cardinal numbers

| Written | Tag | Spoken |
| --- | --- | --- |
| `I have 12 cats and 1,234 dogs.` | `en-GB` | I have twelve cats and one thousand two hundred and thirty-four dogs. |
| `Room 101.` | `en-GB` | Room one hundred and one. |
| `Room 101.` | `en-US` | Room one oh one. |
| `Score -5 points.` | `en-GB` | Score minus five points. |
| `Tenho 12 gatos e 1.234 cães.` | `pt-PT` | Tenho doze gatos e mil duzentos e trinta e quatro cães. |
| `Tenho 2 casas.` | `pt-PT` | Tenho duas casas. |
| `Hay 21 casas.` | `es-ES` | Hay veintiuna casas. |
| `Он купил 2 книги.` | `ru-RU` | Он купил две книги. |

The group mark and the decimal mark come from the language variety, so `1,234` is one number in English and `1.234` is one number in Portuguese. A number agrees with its noun in the languages that have grammatical gender or case. The language pages give the rules of each language, and [API](api.md#grammatical-agreement) shows how a caller gives the gender.

A number above the largest named scale of the language stays as written, and the logger `text2spoken` writes one warning for it.

The `scale` option chooses the word for 10^9 where the language has both:

| Written | Spoken (`pt-PT`) | Spoken (`pt-PT`, `scale="short"`) |
| --- | --- | --- |
| `Pagou 1000000000 €.` | Pagou mil milhões de euros. | Pagou um bilião de euros. |

## Ordinal numbers

| Written | Tag | Spoken |
| --- | --- | --- |
| `She came 1st.` | `en-GB` | She came first. |
| `Ficou em 3.º lugar.` | `pt-PT` | Ficou em terceiro lugar. |
| `Am 3. Mai.` | `de-DE` | Am dritten Mai. |

## Decimals

| Written | Tag | Spoken |
| --- | --- | --- |
| `It weighs 3.5 kg.` | `en-GB` | It weighs three point five kilograms. |
| `Add .5 cups.` | `en-US` | Add zero point five cups. |
| `Mede 3,5 metros.` | `pt-PT` | Mede três vírgula cinco metros. |

The `decimal_mark` option sets the decimal mark of the written numbers, where the language offers more than one.

## Fractions

| Written | Tag | Spoken |
| --- | --- | --- |
| `Eat 1/2 of it.` | `en-GB` | Eat one-half of it. |
| `Coma 3/4 do bolo.` | `pt-PT` | Coma três quartos do bolo. |

### Mixed numbers

A mixed number is a whole part, one space or no-break space, and a proper fraction, as in `2 1/2`. It reads as one number in a language whose file gives the reading. Every other language keeps it as written and logs a warning.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Add 2 1/2 cups.` | `en-GB` | Add two and a half cups. |
| `It is 7 5/8 long.` | `en-US` | It is seven and five-eighths long. |
| `Wir kennen uns seit 2 1/2 Jahren.` | `de-DE` | Wir kennen uns seit zweieinhalb Jahren. |
| `O resultado é 2 1/2.` | `pt-PT` | O resultado é dois e meio. |
| `Tenho 2 1/2 maçãs` | `pt-PT` | stays as written |
| `Add 1/2 lbs.` | `en-US` | Add one-half pound. |
| `Add 2 1/2 tbsp.` | `en-US` | Add two and a half tablespoons. |

English reads every proper fraction. German reads a half as one word. Portuguese, Spanish, French, Italian and Dutch read a half with no word after it: "dois e meio", "dos y medio", "deux et demi", "due e mezzo", "twee en een half". In these languages the noun that the number counts stands between the two parts, as in "uma página e meia", or changes the form of the half, so a mixed number before a word stays as written. A mixed number also stays as written after a sign, next to a symbol, before a unit, and with a leading zero in a field. English is the exception for the units of `fraction_units`, which read after a fraction and after a mixed number. French reads a unit after a half, a third or a quarter alone, as in `1/2 l`. Text that only looks like a mixed number gives no mixed number, and each number in it reads as it reads alone: a date such as `2 1/2/2024`, a score or a ratio before the fraction, as in `3-2 1/2`, and a longer run of digit groups, as in `5 1 1/2`.

## Ranges

| Written | Tag | Spoken |
| --- | --- | --- |
| `Ages 18-25 only.` | `en-GB` | Ages eighteen to twenty-five only. |
| `Dos 18-25 anos.` | `pt-PT` | Dos dezoito a vinte e cinco anos. |

## Expressions

| Written | Tag | Spoken |
| --- | --- | --- |
| `Compute 5+3 now.` | `en-GB` | Compute five plus three now. |
| `Calcula 2 × 2.` | `pt-PT` | Calcula dois vezes dois. |

## Roman numerals

A language that offers the `ROMAN` form, such as English, reads a Roman numeral when the text shows that it is a number. The evidence is a name, a century, or a noun of a series:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Luís XIV reinou.` | `pt-PT` | Luís Catorze reinou. |
| `No século XIX.` | `pt-PT` | No século dezanove. |
| `Dos séculos XI, XII e XIII.` | `pt-PT` | Dos séculos onze, doze e treze. |
| `Leia o capítulo V.` | `pt-PT` | Leia o capítulo quinto. |
| `A D. XIV.` | `pt-PT` | A Dom Catorze. |
| `O papa Pio X reinou.` | `pt-PT` | O papa Pio Décimo reinou. |
| `Veja o artigo X.` | `pt-BR` | Veja o artigo dez. |
| `Henry VIII had six wives.` | `en-GB` | Henry the Eighth had six wives. |
| `John Smith III spoke.` | `en-US` | John Smith the Third spoke. |
| `World War II ended.` | `en-GB` | World War Two ended. |
| `Super Bowl LVII was close.` | `en-US` | Super Bowl Fifty-Seven was close. |
| `XX. mendean.` | `eu-ES` | hogeigarren mendean. |

Portuguese reads an ordinal up to ten and a cardinal from eleven, and in pt-BR a numeral after `artigo` reads as an ordinal only up to nine. English reads "the" and an ordinal after a regnal title and a name, after a name of a monarch or a pope, and after a given name and a surname, and a cardinal after a noun of a series. Any other English numeral stays as written. The [English](languages/en.md#roman-numerals) and [Portuguese](languages/pt.md#roman-numerals) pages give the rules and their sources.

A numeral stays as written when the text does not show that it is a number:

| Written | Tag | Spoken | Why |
| --- | --- | --- | --- |
| `Malcolm X spoke.` | `en-GB` | stays as written | A numeral of one letter after a name needs a regnal title before the name. |
| `The book I read.` | `en-GB` | stays as written | `I` is the pronoun. |
| `Fly to Washington DC.` | `en-GB` | stays as written | No rule names `Washington`, so the acronym `DC` stays as written. |
| `Tome vitamina C.` | `pt-PT` | stays as written | One letter reads only as `I`, `V` or `X` after a noun that takes numbers and never letters. |
| `No Grupo I, houve duas goleadas.` | `pt-PT` | stays as written | A group is labelled with letters too, so one letter after `Grupo` stays as written. |
| `Eu LI o livro.` | `pt-PT` | stays as written | A numeral right after a pronoun does not read. |
| `EU VI O FILME.` | `pt-PT` | stays as written | `VI` is a word in a clause in capitals. |
| `Use the Linux CLI.` | `en-US` | stays as written | No rule names `Linux`. |
| `Rocky II was a hit.` | `en-US` | stays as written | No rule names `Rocky`, so a title of a work keeps its numeral. |
| `No Grupo II, CD Tondela venceu.` | `pt-PT` | No Grupo segundo, CD Tondela venceu. | No link word closes a list, so `CD` is no member of it. |
| `485, V, III e VI, do CPC.` | `pt-PT` | quatrocentos e oitenta e cinco, V, III e VI, do CPC. | A comma parts each numeral from the word before it, so a numeral up to ten stays as written, and no century or noun of a series starts the list. |
| `I bought a Mazda CX-5.` | `en-US` | I bought a Mazda CX five. | `CX` (110) is above 30, so the code reads its digits. |

Portuguese reads the ordinal after any capitalised word, as for a name, because telling a title from a name needs context that the library does not have:

| Written | Tag | Spoken | Note |
| --- | --- | --- | --- |
| `Vi o Avatar II.` | `pt-PT` | Vi o Avatar Segundo. | Limit: a title of a work reads as a name. |

## Telephone numbers

A telephone number reads digit by digit:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Call +44 20 7946 0958.` | `en-GB` | Call plus four four two zero seven nine four six zero nine five eight. |
| `Call +351 912 345 678.` | `pt-PT` | Call mais três cinco um nove um dois três quatro cinco seis sete oito. |

A run of digits reads as a telephone number on any of four kinds of evidence:

- a `+` or `00` prefix and a country code;
- a trunk prefix of a region in the `phone_regions` param;
- a phone shape of the language, such as `(212) 555-0123`;
- a phone word before the run, such as `Call`.

Only function words may stand between the phone word and the run. An abbreviation counts by its reading, and so does a `1` whose digit word is a function word, as `un` in French. A word in square brackets counts as a function word. So the run reads on the first pass as it reads on a second pass:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Call i.e. 0304.32.75 now.` | `en-GB` | Call that is zero three zero four three two seven five now. |
| `Ligue para o [1] 21 3456 7890.` | `pt-PT` | Ligue para o [um] dois um três quatro cinco seis sete oito nove zero. |

`phone_regions=None` takes the region of the tag, when the language has a numbering plan for it. With no plan for a region, the other three kinds of evidence still apply:

| Written | Spoken (`en-GB`) | Spoken (`en-GB`, `phone_regions=frozenset()`) |
| --- | --- | --- |
| `Room 02079460958.` | Room zero two zero seven nine four six zero nine five eight. | stays as written |
| `Call 02079460958.` | Call zero two zero seven nine four six zero nine five eight. | Call zero two zero seven nine four six zero nine five eight. |

A run with no evidence reads as numbers only when each part between its dashes, slashes and brackets is one number. One number is one group, or a head of 1 to 3 digits and then groups of exactly 3 digits. A run of 7 to 15 digits in other groups stays as written, because a reading group by group gives numbers that the text does not hold:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Order no. 1234 5678 shipped.` | `en-GB` | stays as written |
| `It ran from 1939-1945.` | `en-GB` | It ran from nineteen thirty-nine to nineteen forty-five. |
| `Il y a 12 345 678 habitants.` | `fr-FR` | Il y a douze millions trois cent quarante-cinq mille six cent soixante-dix-huit habitants. |

## Identifiers

The `IDENTIFIER` form is for a digit run after a word that names a code, read digit by digit. No language file has a recognizer for it, so no text reads as an identifier.

## Idioms

An idiom is a written form that a table of the language reads as a whole:

| Written | Tag | Spoken |
| --- | --- | --- |
| `Open 24/7.` | `en-GB` | Open twenty-four seven. |
| `It is 50/50.` | `en-GB` | It is fifty-fifty. |

---
[← How it reads text](how-it-reads.md) · [Home](index.md) · [Dates and times →](dates-and-times.md)
