# API

<!-- agent-hint
covers: each public function, param and record, with say_as, hints, distributions, revision and a custom tokenizer.
source: text2spoken/__init__.py, text2spoken/params.py, text2spoken/core/pipeline.py, text2spoken/core/say_as.py, text2spoken/core/spans.py, text2spoken/core/revision.py, text2spoken/core/tokens.py
generated: no
verify: `python scripts/check_doc_page.py docs/api.md`
see: errors.md
-->

This page gives each function, param and record of text2spoken. Every name on this page imports from `text2spoken`.

| Function | Returns |
| --- | --- |
| `normalize(text, lang, params=None, tokenizer=None, *, say_as=None)` | The spoken text |
| `unread(text, lang, params=None)` | The runs of the text that `normalize` leaves as written, each with its offsets |
| `analyze(text, lang, params=None, tokenizer=None, *, say_as=None)` | An `Analysis` with the tokens and the spans that the library found |
| `render(analysis, hints=None)` | The spoken text of an `Analysis` |
| `supports(lang)` | A `Support` record: the forms, genders and option values of a tag |
| `effective_params(lang, params=None)` | The params of a call, with the language defaults filled in |
| `punct2words(text, lang, names=None)` | The text with each mark of punctuation as its words |
| `words2punct(text, lang, names=None)` | The text with each dictated punctuation word as its mark |
| `distributions(lang)` | The names of the installed distributions that write the output of `normalize` for the language |
| `revision(lang)` | The name and the installed version of each of `distributions(lang)` |

`lang` is a BCP 47 tag, for example `en`, `en-GB` or `pt-PT`. A tag that is not valid raises `InvalidParameterError`. `normalize(text, lang, params)` gives the same text as `render(analyze(text, lang, params))`, except with `params.script_languages`: `analyze` ignores that map, and `normalize` reads each script run apart.

## normalize

```python
>>> from text2spoken import normalize
>>> normalize("Dr Smith paid £3.50 for 2 tickets on 14 March 2024.", "en-GB")
'Doctor Smith paid three pounds and fifty pence for two tickets on the fourteenth of March twenty twenty-four.'
```

`params=None` gives `NormalizationParams()`, the defaults of the language variety. `tokenizer=None` gives the default tokenizer.

## unread

`unread` gives the runs of the text that `normalize` leaves as written: a form that no verbalizer reads, and a digit or a symbol of a form in `forms` that no form claims. Each run is an `UnreadRun` with `start`, `end` and `text`, and `text[run.start:run.end] == run.text` holds for the text that the caller passes. The runs come in text order. The call takes the same arguments as `normalize` with no tokenizer. It does not raise `UnsupportedParameterError` in strict mode, and it logs no warning.

```python
>>> from text2spoken import unread
>>> unread("Il formato A4 costa 5 euro.", "it-IT")
(UnreadRun(start=11, end=13, text='A4'),)
```

## say_as

SSML markup can name the form of a run of text, as in `<say-as interpret-as="ordinal">3</say-as>`. Give the attributes of the element as a `SayAs`. The markup is the evidence for the form, so the run reads in that form with no other evidence:

```python
>>> from text2spoken import SayAs
>>> normalize("123", "en-US")
'one hundred twenty-three'
>>> normalize("123", "en-US", say_as=SayAs(interpret_as="ordinal"))
'one hundred twenty-third'
>>> normalize("01/02/1960", "en-US", say_as=SayAs(interpret_as="date", format="dmy"))
'February first nineteen sixty'
>>> normalize("3981900", "en-US", say_as=SayAs(interpret_as="telephone"))
'three nine eight one nine zero zero'
>>> normalize("W3C", "en-US", say_as=SayAs(interpret_as="characters"))
'double-u three see'
>>> normalize("21 people", "en-US", say_as=SayAs(interpret_as="cardinal"))
'twenty-one people'
```

`SayAs` takes `interpret_as`, `format` and `detail`, as the markup writes them. The library strips the white space at their edges and ignores their case.

| `interpret_as` | `format` | `detail` | The run reads |
| --- | --- | --- | --- |
| `cardinal`, `number` | The decimal mark | The group mark | As a number |
| `ordinal` | | | As an ordinal. A run with no ordinal mark takes the `default_gender` |
| `date` | `dmy`, `mdy` or `ymd`: the order of three fields. `y`: a year of four digits | | As a date or a year |
| `time` | `hms24` or `hms12` | | As a clock time, with the `clock` option of the params. With no `clock` option, `hms24` takes the 24-hour clock where the language has one |
| `telephone` | A country code | | Digit by digit |
| `digits` | | | Digit by digit |
| `characters`, `spell-out`, `letters`, `verbatim` | `characters` | | Letter by letter, and digit by digit |
| `fraction`, `unit`, `currency` | | | As a fraction, a measure or an amount of money |
| `address` | | | A street abbreviation in English and French as its name |

`digits` and `telephone` read in every language that has a word for each digit: the digit words of its language file, else the cardinal of each digit from numtag, else from the CLDR rule set `spellout-numbering`. `characters` reads there too. A language with no table of letter names keeps each letter as written, alone, with a `ParameterNotHonouredWarning`. A language with `unnamed_letters` in its file, as Dutch, also keeps a letter that its table does not name as written, alone, and reads the letters in their composed form (NFC). Dutch does so with `strict` too, and raises no error. Any other language with a table reads a `characters` run only when the table names each letter of it. A text in a script with no names, as Cyrillic in `en-US`, stays as written, and with `strict` the call raises `UnsupportedParameterError`. `ordinal` reads in every language with an ordinal speller: its language file, else the ordinal of numtag, else the CLDR rule set `spellout-ordinal`. In another language the digits of a say-as ordinal stay as written, with a warning. `date` reads in each language whose file offers the `DATE` form, and in four files that offer no `DATE` form: Dutch reads it through chronologia, Catalan and Japanese by the CLDR `long` date pattern, and Korean by the date reading of its file. A language with no file reads it by the CLDR `long` date pattern (see [How it reads](how-it-reads.md)). A `+` before a country code drops, with one logged `WARNING`, in a language with no word for it:

```python
>>> normalize("912 345 678", "nl-NL", say_as=SayAs(interpret_as="telephone"))
'negen één twee drie vier vijf zes zeven acht'
>>> normalize("+351 912", "pl-PL", say_as=SayAs(interpret_as="telephone"))
'trzy pięć jeden dziewięć jeden dwa'
>>> normalize("3", "pl-PL", say_as=SayAs(interpret_as="ordinal"))
'trzeci'
>>> normalize("XK7", "de-DE", say_as=SayAs(interpret_as="characters"))
'X K sieben'
```

`address` reads the abbreviations of a street address in the languages whose file has the keys `address_position` and `address_suffixes`: English and French. The house number and every other word read as plain text:

```python
>>> address = SayAs(interpret_as="address")
>>> normalize("221 Baker St., Springfield, IL 62704", "en-US", say_as=address)
'two hundred twenty-one Baker Street, Springfield, IL sixty-two thousand seven hundred four'
>>> normalize("St. James St.", "en-US", say_as=address)
'Saint James Street'
>>> normalize("123 N. Main St", "en-US", say_as=address)
'one hundred twenty-three North Main Street'
>>> normalize("4 Elm Rd., Apt. 3", "en-US", say_as=address)
'four Elm Road, Apartment three'
>>> normalize("12 av. Foch", "fr-FR", say_as=address)
'douze avenue Foch'
```

An abbreviation reads in its position only. In English, a street suffix reads as the last word of the street part, which ends at a comma, a line break, a secondary unit, a `#` or a number. A direction that ends the street part reads too, and the suffix is then the word before it, as in `2 Park Ave S`. A word that is not a number comes before the suffix, so `12 St` stays as written. `St` reads as `Saint` when a capitalised word of the name follows it, and as `Street` at the end of the street part. A single letter reads as a direction beside the house number when two more words of the street part follow it, so `12 E St` stays `E Street`. A state code in capitals stays as written after a comma or before a ZIP code. In French, the type of street is the first word, or the word after the house number. Neither language reads an abbreviation that its tables do not list, as `ch.` in French. An address with no abbreviation reads as plain text, with no warning.

The rest of the text reads as plain text, as `people` does in the first examples. Any other value, such as `name`, gives the plain reading and a `ParameterNotHonouredWarning`. A format or a detail that the language cannot use is dropped with the same warning. When the text holds nothing of the form, as `abc` with `cardinal`, the call gives the plain reading and logs one `WARNING`. With `strict=True`, these cases raise `UnsupportedParameterError` (see [Errors and warnings](errors.md)). `analysis.request.say_as` shows the say-as that the call read, or `None`.

## analyze and render

`analyze` finds the spans and reads nothing. `render` reads the spans of an `Analysis`. A frontend that knows more about a sentence than the library, such as the gender of a noun, calls the two steps and gives `render` a hint:

```python
>>> from text2spoken import analyze, render
>>> analysis = analyze("Gate 7 opens at 9:15.", "en-US")
>>> [(span.start, span.end, span.form) for span in analysis.spans]
[(5, 6, <Form.CARDINAL: 'cardinal'>), (16, 20, <Form.TIME: 'time'>)]
>>> render(analysis)
'Gate seven opens at nine fifteen.'
```

An `Analysis` has these fields:

| Field | Value |
| --- | --- |
| `text` | The input text |
| `blocks` | The `[[...]]` blocks as `(start, end)` offsets. No span enters a block |
| `tokens` | The tokens, as `Token` values |
| `spans` | The spans in text order, with no overlap, as `Span` values |
| `request` | The tag, the variety, the language file and the effective params of the call. `analysis.request.params` equals `effective_params(lang, params)` |

A `Span` has `start` and `end`, the code point offsets of the span in the text, its `form`, and the `fields` that the form reads. `lead` and `trail` hold punctuation at the edges that stays as written, and `recognizer` names the recognizer that found the span. A span with `keep=True` claims its characters and keeps them as written.

### Grammatical agreement

In many languages a number agrees with its noun. `hints` maps the start offset of a span to `Features`, for example a grammatical gender:

```python
>>> from text2spoken import Features, GrammaticalGender
>>> analysis = analyze("Comprei 2 e paguei 3 €.", "pt-PT")
>>> render(analysis)
'Comprei dois e paguei três euros.'
>>> render(analysis, {8: Features(gender=GrammaticalGender.FEMININE)})
'Comprei duas e paguei três euros.'
```

`Features` has the fields `gender` (a `GrammaticalGender`), `animacy` (an `Animacy`), `noun_class`, `number` (`"singular"`, `"plural"` or `"dual"`), `case`, `numeral_system` and `definite`. Each field is `None` by default. A language names its own cases, noun classes and numeral systems, such as `"genitive"`.

For a German number and a Russian cardinal, a hint replaces all the features that the context of the span gives, so the hint gives each feature that the reading needs. Other readings, such as an Arabic number or a Russian decimal, keep each context feature that the hint does not set. In Russian, the hint below needs the case as well as the gender:

```python
>>> analysis = analyze("в 1 квартире", "ru-RU")
>>> render(analysis, {2: Features(gender=GrammaticalGender.FEMININE, case="prepositional")})
'в одной квартире'
>>> render(analysis, {2: Features(gender=GrammaticalGender.FEMININE)})
'в одна квартире'
```

A hint is data. It does not change which forms the library finds. A hint for a span whose reading takes no features has no effect. A hint at an offset where no span starts gives a `HintWarning`, or `UnsupportedParameterError` in strict mode. A language with no genders ignores a gender in a hint. [Errors and warnings](errors.md#genders) gives the case of a gender that a language does not have.

`GrammaticalGender` has the values `MASCULINE`, `FEMININE`, `NEUTER` and `COMMON`. `Animacy` has the values `ANIMATE`, `INANIMATE` and `PERSONAL`. `supports(lang).genders` and `supports(lang).animacies` give the values that a language reads.

## supports

`supports(lang)` returns a `Support` record:

| Field | Value |
| --- | --- |
| `tag` | The tag with its region, such as `en-GB` for `en` |
| `code` | The code of the language file, such as `en` |
| `forms` | The `Form` values that the language reads |
| `genders`, `animacies`, `noun_classes`, `numeral_systems` | The values of each dimension that the language reads. Each is empty when the language has no such distinction. `animacies`, `noun_classes` and `numeral_systems` default to empty in `LanguageSpec` |
| `options` | The values that each option can take in the language |
| `not_applicable` | The options that change nothing in the language |
| `context_words` | `False` when no reading of the language looks at the words around a span |

## effective_params

`effective_params(lang, params)` gives the params that apply to a call. Each `None` becomes the default of the language variety. A value that the language cannot produce becomes the value that applies instead, with a `ParameterNotHonouredWarning`:

```python
>>> from text2spoken import NormalizationParams, effective_params
>>> effective_params("en-US").date_order
'MDY'
>>> effective_params("pt-BR").scale
'short'
```

A test can assert the effective params of a call, with no log to read.

## punct2words and words2punct

`punct2words` changes only the punctuation of a text. Each mark that `punctuation="spoken"` reads becomes its words. A number, a date, a time and an abbreviation stay as written. `words2punct` is the reverse: each word of the `punctuation_names` table of the language becomes its mark. A line break that the text has after a name stays after the mark. A name that also means a count, as `due punti` in `due punti in classifica`, reads as its mark. Both read the table of the language. A language with no table raises `UnsupportedParameterError`. Italian has a table.

```python
>>> from text2spoken import punct2words, words2punct
>>> punct2words("Ciao, come stai? Bene (credo).", "it")
'Ciao virgola come stai punto interrogativo Bene aperta parentesi credo chiusa parentesi punto'
>>> punct2words("Costa 3,5 euro, non di più.", "it")
'Costa 3,5 euro virgola non di più punto'
>>> punct2words("Arriva alle 15.30. Poi parte.", "it")
'Arriva alle 15.30 punto Poi parte punto'
>>> punct2words("Prima riga\nSeconda riga", "it")
'Prima riga a capo Seconda riga'
>>> words2punct("ciao virgola come stai punto interrogativo", "it")
'ciao, come stai?'
>>> words2punct("e barra o", "it")
'e/o'
>>> words2punct("a trattino b", "it")
'a - b'
>>> words2punct("riga a capo riga", "it")
'riga\nriga'
```

`punct2words` makes the same decision about each mark as `normalize(text, lang, NormalizationParams(punctuation="spoken"))`. A mark that a number, a date, an abbreviation or an address owns stays.

`names` is a map from a mark to its words, for one language. It replaces the entries of the table for that call, in both functions:

```python
>>> names = {"(": "apri tonda", ")": "chiudi tonda"}
>>> punct2words("ok (si)", "it", names)
'ok apri tonda si chiudi tonda'
>>> words2punct("ok apri tonda si chiudi tonda", "it", names)
'ok (si)'
```

`words2punct` matches whole words, with no regard for case, and the longest name first: "punto e virgola" before "punto". It spaces the marks as written text is spaced:

| Mark | Spacing |
| --- | --- |
| `.` `,` `;` `:` `)` `?` `!` `...` `…` | No space before, one space after, none at the end of the text |
| `(` | One space before, none after |
| `/` between two words | No space on either side |
| `-` | One space on each side |
| line break | No space on either side |

Other words keep their gap and their case. The function does not change the capital letters.

A text that holds only marks of the table, and no word that is a command in another sense, makes a round trip: `words2punct(punct2words(text, "it"), "it") == text`. Two marks have two characters for one name. "..." and "…" both read "puntini di sospensione", and the name comes back as `...`. In the same way `–` and `—` both read "trattino", and the name comes back as `-`.

These limits apply to `words2punct`:

- A `virgola` inside a number stays as words, as in "tre virgola cinque" and "3 virgola 5". The number reader of numtag finds the number. A `virgola` after a number, as in "venti virgola poi", is a comma.
- The function does not guess the sense of a word. "punto" as a noun, as in "il punto di vista", becomes `.`. The function is for text that is made of dictated commands.
- A word with a mark attached, such as "punto," stays as written.

## revision

`distributions(lang)` gives the names of the installed distributions that write the output of `normalize` for the language. `text2spoken` is the first name. `revision(lang)` gives each of these names with its installed version. A caller that keeps spoken text, such as a voice dataset or a phonemizer cache, keeps the revision with it. When the revision of the installed library is different, `normalize` can give a different text, and the revision tells which versions to install to get the same text:

```python
>>> from text2spoken import distributions, revision
>>> distributions("pt-PT")
('text2spoken', 'linguatag', 'quebra-frases', 'unicode-rbnf', 'numtag', 'chronologia')
>>> revision("pt-PT")[:5]
't2s2:'
>>> "chronologia" in distributions("en-US")
False
>>> revision("pt") == revision("pt-PT")
True
```

The value is `t2s2:` and one `name==version` for each distribution, with `;` between them.

Every language reads through `text2spoken`, `linguatag` (the tag rules), `quebra-frases` (the default tokenizer) and `unicode-rbnf` (the CLDR plural rules). The `writers` field of each language file names its number and date writers, such as `numtag`. A tag whose `distributions(tag)` names `chronologia` reads its dates through it. Tetun (`tdt`) reads dates, times and numbers through the `pt-PT` writers, so it lists `numtag` and `chronologia`. A language with no file reads its numbers through one of two writers. It reads through `numtag` when `numtag.writer_languages()` lists the language, and a number above the maximum of `numtag` stays as written. It reads through `unicode-rbnf` when `numtag` has no writer for the language and CLDR has spell-out rules for it. Other languages keep their numbers as written.

`revision` reads the package metadata of each distribution. It reads no code file and starts no process.

## Params

`NormalizationParams` is a frozen dataclass. A field that is `None` takes the default of the language variety. The dataclass is hashable, so a caller can cache on it, and one value serves every language.

| Field | Values |
| --- | --- |
| `forms` | The `Form` values to read. The default holds every form except `LETTERS` and `EMOJI`. A call with no params reads the default forms of the language, and Dutch adds `LETTERS` to them. `params.only(Form.CARDINAL)`, `params.without(Form.TIME)` and `params.plus(Form.LETTERS)` give a changed copy |
| `date_order` | `DMY`, `MDY`, `YMD`: the order of an ambiguous date such as `12/03/2024` |
| `clock` | `12h`, `24h` |
| `minute_style` | `number`, `phrase`: `2:30` as "two thirty" or "half past two" |
| `decimal_mark` | One character, the decimal mark of the written numbers |
| `scale` | `short`, `long`: `10^9` as a billion or a thousand million |
| `default_gender` | A `FrozenMap` of language code to `GrammaticalGender` |
| `register` | `formal`, `colloquial` |
| `leading_zeros` | `written`, `digits`: a number with leading zeros stays as written, or reads each zero as a digit word and the rest as a number. Italian only: [Italian](languages/it.md#reading-text-as-it-was-spoken) |
| `numeric_date` | `date`, `numbers`: a numeric date such as `08/04/2026` reads with the name of the month, or as its three numbers in the order written. Italian only: [Italian](languages/it.md#reading-text-as-it-was-spoken) |
| `letter_code` | `written`, `names`, `letters`: a token of single letters and digit runs, as `L4` or `3D`, stays as written, reads the names of the letters and the numbers, or keeps the bare lowercase letters and reads the numbers. Italian only: [Italian](languages/it.md#reading-text-as-it-was-spoken) |
| `decimal_fraction` | `digits`, `number`: the digits after the decimal mark read one by one, or a fraction of 2 or 3 digits reads as a number, also after a point. Italian only: [Italian](languages/it.md#reading-text-as-it-was-spoken) |
| `punctuation` | `written`, `spoken`: a mark of punctuation stays as written, or reads as the words that a speaker dictates for it. A mark that another reading owns, as the decimal comma of `3,5` or the stop of `dott.`, keeps that reading. Italian only: [Italian](languages/it.md#punctuation-read-aloud) |
| `unit_names` | `everyday`, `full`: a unit reads by the name of everyday speech, as `70 kg` *soixante-dix kilos*, or by its name in full, *soixante-dix kilogrammes*, the default. [French](languages/fr.md#everyday-unit-names) and [English](languages/en.md#everyday-readings-that-are-off-by-default) only |
| `label_numbers` | `cardinal`, `short`: the number of a room, a flight or a road reads as a cardinal, the default, or as people say a label, as `Room 101` *room one oh one*. [English](languages/en.md#everyday-readings-that-are-off-by-default) only |
| `phone_regions` | ISO 3166 region codes for telephone number plans. [Numbers](numbers.md#telephone-numbers) shows the evidence that reads a phone number |
| `lexicon` | A `FrozenMap` of language tag to a `FrozenMap` of written form to spoken words. [Usage](usage.md#add-your-own-words) gives the matching rules |
| `punctuation_names` | A `FrozenMap` of language tag to a `FrozenMap` of mark to spoken words. It replaces the words of a mark, or adds a mark, when `punctuation` is `spoken`. A line break is the key `"\n"`. An entry for `it` applies to every Italian tag, and an entry for the full tag replaces it mark by mark |
| `noun_gender` | A `FrozenMap` of language tag to a `FrozenMap` of noun to `GrammaticalGender`. The number before the noun agrees with this gender. An entry for `pt` applies to `pt-PT` and `pt-BR`, and an entry for the full tag replaces it noun by noun |
| `script_languages` | A `FrozenMap` of ISO 15924 script code to language tag. `normalize` reads each run of a mapped script in its language, and the rest in `lang`. A number joins the run of the letter after it. `FrozenMap({"Latn": "en"})` reads the English of Levantine text in English. A number before a word of the other script, as `page 25, مرحبا`, reads in the language of that word. Japanese needs `Hira`, `Kana` and `Hani` mapped; `Hani` is shared by Chinese, Japanese and Korean. A word that mixes two scripts is cut where the script changes |
| `strict` | `True` raises an error where the default mode logs a warning |

```python
>>> from text2spoken import Form
>>> normalize("Due 12/03/2024.", "en-GB", NormalizationParams(date_order="MDY"))
'Due the third of December twenty twenty-four.'
>>> normalize("Pagou 1000000000 €.", "pt-PT", NormalizationParams(scale="short"))
'Pagou um bilião de euros.'
>>> normalize("Meet at 2:30.", "en-GB", NormalizationParams(minute_style="phrase"))
'Meet at half past two.'
```

`default_gender` holds one gender for each language, keyed by the code of the language file. It gives the gender of a number when the context gives none:

```python
>>> from text2spoken import FrozenMap
>>> normalize("Comprei 2.", "pt-PT", NormalizationParams(default_gender=FrozenMap({"pt": GrammaticalGender.FEMININE})))
'Comprei duas.'
```

`noun_gender` gives the gender of a noun that the language file does not name, or replaces the gender that it names. The language file reads the word as written, then in lower case. In Portuguese, a determiner right before the number, the `currency_noun_gender` table, and the names of `roman_masculine_names` before a Roman numeral come before the parameter. The parameter comes before the other tables:

```python
>>> genders = FrozenMap({"pt": FrozenMap({"mãe": GrammaticalGender.FEMININE})})
>>> normalize("Tenho 1 mãe.", "pt-PT", NormalizationParams(noun_gender=genders))
'Tenho uma mãe.'
```

`FrozenMap` is an immutable, hashable mapping, sorted by key. `FrozenMap({"pt": FrozenMap({"ACME": "ácmi"})})` builds a lexicon.

## Your own tokenizer

The `tokenizer` argument takes a callable `(text, lang)` that returns a sequence of `Token(start, end, text)`. Give it when your pipeline already splits text into tokens, so that the spans and the context words follow your tokens. With no tokenizer, the library uses its default, `default_tokenizer`.

```python
>>> import re
>>> from text2spoken import Token
>>> def by_space(text, lang):
...     return [Token(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", text)]
>>> normalize("Pay $5 now.", "en-US", tokenizer=by_space)
'Pay five dollars now.'
```

Each offset counts Unicode code points of the text as the caller gives it. A token must match the text at its offsets, and the tokens must be in order with no overlap. A tokenizer that breaks one of these rules raises `TokenizerError`. A token can set `clause_end=True` to mark the end of a clause, so that no reading looks at the words after it. `Tokenizer` is the protocol of such a callable.

## The tables of a language file

To print the data of a language file as JSON, give a BCP 47 tag. The command prints the language file that `normalize` selects for that tag:

```bash
python -m text2spoken.export en
```

If the tag is not valid, or if no language file reads the tag, the command writes one error line and exits with code 1.

---
[← Threads and servers](threads-and-servers.md) · [Home](index.md) · [Errors and warnings →](errors.md)
