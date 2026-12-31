# How it reads text

<!-- agent-hint
covers: the rules that hold for every form, the list of forms, and the reading of a language with no file.
source: text2spoken/core/recognizers.py, text2spoken/core/spellers.py, text2spoken/data/rbnf_corrections.json, text2spoken/data/attributive_nouns.json, text2spoken/data/date_readings.json
generated: no
verify: `python scripts/check_doc_page.py docs/how-it-reads.md`
see: numbers.md, api.md
-->

This page explains why a text reads as it does, and what stays as written. text2spoken finds each written form that it can read, such as a number, a date or a sum of money, and replaces it with words. The rest of the text stays as it is, character for character.

| Written | Spoken (`en-GB`) |
| --- | --- |
| `Dr Smith paid £3.50 for 2 tickets on 14 March 2024.` | Doctor Smith paid three pounds and fifty pence for two tickets on the fourteenth of March twenty twenty-four. |

This page gives the rules that hold for every form, and the list of forms. One page for each group of forms gives examples, options and limits:

| Page | Forms |
| --- | --- |
| [Numbers](numbers.md) | Cardinals, ordinals, decimals, fractions, ranges, expressions, Roman numerals, telephone numbers, identifiers, idioms |
| [Dates and times](dates-and-times.md) | Dates, clock times, years |
| [Money, units and symbols](money-units-and-symbols.md) | Money, measures, percentages, symbols, colours |
| [Addresses, letters and emoji](addresses-letters-and-emoji.md) | E-mail and web addresses, runs of capital letters, abbreviations, emoji |

## It does not guess

A form that the library cannot read for sure stays as written, and the library logs a WARNING on the `text2spoken` logger. A wrong reading is worse than none. A form is unsure when it has two readings that the context does not choose between. A form with one reading that a speaker reads with ease is not unsure: when it stays as written, that is a bug. Here `1:23:45` can be a clock time or a duration, and nothing in the sentence chooses, so it stays:

```python
>>> from text2spoken import Form, NormalizationParams, normalize
>>> normalize("The time was 1:23:45.", "en-GB")
'The time was 1:23:45.'
```

Set `NormalizationParams(strict=True)` to get an error instead of the warning. [Errors and warnings](errors.md) gives each case.

## The same input gives the same output

The output depends only on the text, the tag, the params and the tokenizer. A second pass changes nothing: `normalize(normalize(text, lang), lang)` gives the same text as one pass. [The second pass](second-pass.md) gives the known exceptions to this rule.

## The forms

<!-- agent-hint: the forms of one language come from its file, so read supports(lang).forms and not this table. -->

Each written form has a `Form` value. `NormalizationParams().forms` holds every form except `LETTERS` and `EMOJI`, which are off by default. A call with no params reads the default forms of the language, and Dutch adds `LETTERS` to them. A language reads only the forms that its file offers. `supports(lang).forms` lists them, and each language page names them. Each character of the text belongs to one form at most. When two forms find the same characters, the form whose recognizer comes first in the language file claims them, and the other form does not read them.

| Form | What it reads | Default |
| --- | --- | --- |
| `LEXICON` | An entry of the `lexicon` param | On |
| `CARDINAL` | A whole number: `12`, `1.234`, `-5` | On |
| `ORDINAL` | `1º`, `3.ª`, `1st` | On |
| `DECIMAL` | `3,5`, `0.5`, `.5` | On |
| `FRACTION` | `1/2`, `3/4` | On |
| `RANGE` | `18-25`, `10-20` | On |
| `EXPRESSION` | `5+3`, `2 × 2` | On |
| `DATE` | `12/03/2024`, `2024-03-12`, `15 de maio de 2025` | On |
| `TIME` | `às 14:30`, `14h30`, `9am`, `10 p.m.` | On |
| `YEAR` | A year that a word or a suffix marks: `in 1999`, `im Jahr 1999` | On |
| `MONEY` | `$5`, `2,50 €` | On |
| `MEASURE` | `10kg`, `25°C`, `5 km/h` | On |
| `PERCENT` | `20%`, `4,5 %` | On |
| `TELEPHONE` | `+351 912 345 678`, read digit by digit | On |
| `IDENTIFIER` | A digit run after a word that names a code, read digit by digit. No language file reads it | On |
| `LETTERS` | A run of capital letters: `NATO`, `BMW`, `MP3` | Off |
| `ABBREVIATION` | `Dr.`, `n.º`, `etc.` | On |
| `IDIOM` | `24/7`, `50/50`, from a table of the language | On |
| `ROMAN` | `Luís XIV`, `XX. mendea`, `século XIX`, `Henry VIII` | On |
| `COLOR` | `#FF0000` | On |
| `ELECTRONIC` | An e-mail or web address: `ann@example.com`, `www.example.org` | On |
| `SYMBOL` | A character with a CLDR name, such as `©`, `§` or `→`, when no other form claims it | On |
| `EMOJI` | An emoji, by its CLDR name | Off |

## A language with no file

A tag whose language has no file reads cardinal numbers and decimals, and keeps all other forms as written. Each number word has one owner. A language that `numtag` writes, as `numtag.writer_languages()` lists, reads the words of `numtag`, up to the largest number that `numtag.capabilities` gives for the form. A larger cardinal or decimal reads the CLDR spell-out rules where CLDR has them, and stays as written elsewhere. The core drops a comma that a writer or a rule puts between two number words, because a voice reads it as a pause. A language with a `numtag` lexicon for its script reads that lexicon, so `sr-ME` reads Serbian in Latin letters. A language that `numtag` writes with no ordinal form reads no ordinal. In Maltese, 2 to 19 and 100 take the form that stands before a noun, as `ħames sigħat`, only before a noun of `text2spoken/data/attributive_nouns.json`. Before any other word a Maltese number takes the counting form, as `ħamsa`. Every other language reads the CLDR spell-out rules, and the table `text2spoken/data/rbnf_corrections.json` corrects the CLDR words that are wrong, with a source for each. A CLDR rule set with no rule for a magnitude reads no number of that magnitude. `numtag` has a maximum for each form too: the Serbian ordinals end at 999, so a say-as ordinal of 1000 or more stays as written, with a warning. A language with neither reads only the lexicon: Breton reads no number. A CLDR rule set with no ordinal rule set gives no ordinal, so a say-as ordinal in Welsh or Latvian stays as written, with a warning.

A number reads in the decimal mark and the group mark that CLDR gives the locale, for the digits of each script. Each mark has one role in a locale, so `1.234` is one thousand two hundred and thirty-four in Turkish and `3,500` is three and a half in Norwegian Bokmål. Where the CLDR number pattern of the locale has a second group size, as `#,##,##0.###` in Hindi, Tamil and Indian English, `1,00,000` is one number. Groups of three read there too.

The owner of the number words reads a decimal: `numtag` or the `x.x` rule of the CLDR spell-out rules. A fraction of zeros, as in `3.0`, stays as written too, because each owner reads it as the integer, without the zeros.

| Written | Tag | Spoken |
| --- | --- | --- |
| `3.5` | `hi` | तीन दशमलव पाँच |
| `3,500` | `hi` | तीन हज़ार पाँच सौ |
| `1,00,000` | `hi` | एक लाख |
| `3,5` | `nb` | tre komma fem |
| `3,500` | `nb` | tre komma fem null null |
| `1.234` | `tr` | bin iki yüz otuz dört |
| `1,5` | `cs` | jedna celá pět |
| `3.0` | `hi` | stays as written |

A minus before a number reads when its owner has a word for it. A hyphen between two numbers, after a letter or before a percent sign is no minus. A minus after a number or after a dash can mark a range or a code, so the minus and its number stay as written. A minus next to a currency symbol stays as written with the amount. A negative number grouped with spaces that are no group mark of the locale, as in `-1 000`, stays as written whole:

| Written | Tag | Spoken |
| --- | --- | --- |
| `-5` | `uk` | мінус пʼять |
| `-3.5` | `hi` | ऋण तीन दशमलव पाँच |
| `сьогодні -5 градусів` | `uk` | сьогодні мінус пʼять градусів |
| `код A-5` | `uk` | код A-пʼять |
| `знижка -5%` | `uk` | stays as written |
| `від 5 -10 градусів` | `uk` | stays as written |
| `Баланс: -50 €` | `uk` | stays as written |
| `температура -1 000 градусів` | `uk` | stays as written |

A language with no file reads no noun genders. A number before a noun takes the default form of `numtag` (Bulgarian and Slovene: see below), or the first CLDR cardinal rule set of `spellout-cardinal`, `spellout-cardinal-masculine` and `spellout-numbering`, whatever the gender of the noun. Agreement with the noun needs a language file that gives the genders. The genders of a language with no file are the genders of its ordinals, and only a say-as ordinal reads them (see below).

A Bulgarian whole number takes the masculine form of `numtag`: `2 лева` reads `два лева`. It reads wrong in these cases:

- Before a feminine or a neuter noun, when the last word is 1 or 2: `2 евро` reads `два евро`, and Bulgarian says `две евро`.
- Before a noun that names men, when the last word is 2 to 6: `22 учители` reads `двайсет и два учители`, and Bulgarian says `двайсет и двама учители`.
- With no noun, when the last word is 1 or 2: `2 + 2 = 4` reads `два + два = четири`, and Bulgarian says `две + две = четири`.

A Bulgarian decimal takes the neuter, the gender of `цяло`, whatever the noun: `2,5 лева` reads `две цяло и пет лева`. Its decimals read wrong in these cases:

- A last 1 or 2 before a masculine noun: `1,2 процента` reads `едно цяло и две процента`, and Bulgarian says `едно цяло и два процента`.
- Two or more decimals, which read one by one: `1,25` reads `едно цяло и две пет`, and Bulgarian says `едно цяло и двайсет и пет`.

A Slovene number does not agree with its noun in gender or in case, and a wrong form gives no warning. A whole number with the last word 2 takes `dva`, the form before a masculine noun: `2 evra` (2 euros) reads `dva evra`. A last word 1, 3 or 4 is `ena`, `tri` or `štiri`, the forms of counting.

Below one hundred thousand, a whole number with any other last word has an accepted form before its noun, except before a noun that has only a plural, such as `vrata` (door). `s 5 evri` (with 5 euros) reads `s pet evri`, and the more usual form is `s petimi evri`. The last word decides, not the last digit. `22 evrov` (22 euros) reads `dvaindvajset evrov`, where 22 is one word, and this is correct. `102 uri` (102 hours) reads `sto dva uri`, where the last word is 2, and this is wrong. These are the common wrong readings:

- Before a masculine noun, when the last word is 1: `1 evro` (1 euro) reads `ena evro`, and Slovene says `en evro`.
- Before a masculine noun that is the subject, when the last word is 3 or 4: `3 evri` (3 euros) reads `tri evri`, and Slovene says `trije evri`, or `štirje evri` for 4. The accusative, the case of a direct object or of a duration, is correct: `imam 3 evre` (I have 3 euros) reads `imam tri evre`.
- Before a feminine noun in the accusative, when the last word is 1: `čakam 1 uro` (I wait 1 hour) reads `čakam ena uro`, and Slovene says `čakam eno uro`.
- Before a neuter singular noun, when the last word is 1: `1 mesto` (1 town) reads `ena mesto`, and Slovene says `eno mesto`.
- Before a feminine or a neuter noun, when the last word is 2: `2 uri` (2 hours) reads `dva uri`, and Slovene says `dve uri`.
- Before a noun in any other case, as after `z` (with), when the last word is 1 to 4: `z 2 evroma` (with 2 euros) reads `z dva evroma`, and Slovene says `z dvema evroma`.
- In a sum with no noun, when the last word is 2: `2 + 2 = 4` reads `dva + dva = štiri`. Many speakers say this, but the standard form is `dve + dve = štiri`.
- From one million up, the word for the million can be wrong too when the number is not the subject: `imam 3.000.000 evrov` (I have 3,000,000 euros) reads `imam trije milijoni evrov`, and Slovene says `imam tri milijone evrov`.

A Slovene decimal always has the word `cela`, the form after 1. It reads wrong in these cases:

- When the last word before the decimal comma is not 1. Slovene says `celi` after 2, `cele` after 3 and 4, and `celih` after 0 and after 5 or more: `3,5` reads `tri cela pet`, and Slovene says `tri cele pet`. `0,5` reads `nič cela pet`, and Slovene says `nič celih pet`.
- When the last word before or after the comma is 2, and the reading is `dva`. Slovene says `dve` there, whatever the noun. The reading follows the default of `numtag`, `dva` or `dve`, which `numtag.spell("2", "sl", first=True)` shows. With `dva`, `1,2 kilograma` is read as `ena cela dva kilograma`, and Slovene says `ena cela dve kilograma`.
- When there are two or more decimals and the first is not 0, because the decimals read one by one: `9,35` reads `devet cela tri pet`, and Slovene says `devet celih petintrideset`.

To get the correct form in Bulgarian or in Slovene, write the number in words in the text: `две евро` stays `две евро`, and `trije evri` stays `trije evri`.

SSML `say-as` markup reads more forms in a language with no file, because the markup gives the evidence (see [API, say_as](api.md#say_as)). `digits` and `telephone` read each digit by its cardinal from the same owner, and `characters` keeps each letter alone, as written. `ordinal` reads the ordinal of `numtag` where it has an ordinal form, else the CLDR rule set `spellout-ordinal`, else `spellout-ordinal-masculine`, else `spellout-ordinal-common`. Where `numtag` reads the ordinal in more than one gender, as for Polish, or CLDR has an ordinal rule set for more than one gender, as for Hindi, `default_gender` chooses the gender:

```python
>>> from text2spoken import SayAs, normalize
>>> normalize("912 345 678", "uk", say_as=SayAs(interpret_as="telephone"))
'девʼять один два три чотири пʼять шість сім вісім'
>>> normalize("3", "fi", say_as=SayAs(interpret_as="ordinal"))
'kolmas'
>>> normalize("3", "hi", say_as=SayAs(interpret_as="ordinal"))
'तीसरा'
>>> from text2spoken import FrozenMap, GrammaticalGender, NormalizationParams
>>> feminine = NormalizationParams(default_gender=FrozenMap({"pl": GrammaticalGender.FEMININE}))
>>> normalize("3", "pl", feminine, say_as=SayAs(interpret_as="ordinal"))
'trzecia'
```

A `date` reads through `chronologia.spoken` when chronologia writes the tag, as for Polish, Czech, Slovak, Slovene, Croatian, Bulgarian, Finnish, Estonian, Hungarian, Persian, Hebrew, Azerbaijani and West Frisian. A language file can read a date itself, as the Danish file does. Another tag reads by the CLDR `long` date pattern of the language, with the month name of CLDR and the numbers of the same owner. Where the grammar of the language gives a form that the pattern does not show, `data/date_readings.json` gives it, with its source. Its entries apply only when chronologia does not write the tag: the Polish day is an ordinal, the Czech day takes the genitive, and the Ukrainian day is a neuter ordinal, with the year as a genitive ordinal and `р.` read as `року`. Occitan puts the day first. A pattern with a field or an abbreviation that has no words and no entry in that file gives the plain reading:

```python
>>> normalize("2026-11-09", "pl", say_as=SayAs(interpret_as="date"))
'dziewiątego listopada dwa tysiące dwudziestego szóstego roku'
>>> normalize("2026-11-09", "cs", say_as=SayAs(interpret_as="date"))
'devátého listopadu dva tisíce dvacet šest'
>>> normalize("2026-11-09", "sk", say_as=SayAs(interpret_as="date"))
'deviateho novembra dvetisícdvadsaťšesť'
>>> normalize("2026-03-15", "hu", say_as=SayAs(interpret_as="date"))
'kétezerhuszonhat március tizenötödike'
>>> normalize("09/11/2026", "da", say_as=SayAs(interpret_as="date", format="dmy"))
'niende november to tusind og seksogtyve'
```

## Turn forms on and off

`only` reads the forms that you name and no other:

```python
>>> normalize("Pay $5 on 12/03/2024 for 3 items.", "en-US", NormalizationParams().only(Form.CARDINAL))
'Pay $5 on 12/03/2024 for three items.'
```

`NormalizationParams().without(Form.SYMBOL)` turns one form off, and `NormalizationParams().plus(Form.LETTERS)` turns one on. [Usage](usage.md#turn-a-form-off-or-on) shows more.

---
[← Usage](usage.md) · [Home](index.md) · [Numbers →](numbers.md)
