# Design

<!-- agent-hint
covers: the numbered design rules that the comments in text2spoken/ cite as `docs/design.md#design-N`.
source: text2spoken/, tests/test_design_citations.py
generated: no
verify: `python scripts/check_doc_page.py docs/design.md`
see: how-it-works.md, adding-a-language.md
-->

This page states the design rules that the code cites. Each section has an anchor `design-N`, where `N` is the section number with a hyphen in place of each full stop.

<a id="design-1"></a>

## 1. What the library does

The library rewrites written forms into the words that a speaker says. `12/03/2024`, `14:30`, `2,50 €`, `Dr.`, `XIV` and `#FF0000` are written forms. A phonemizer reads letters, so each written form must become words first.

The library reads written forms and nothing else. It does not phonemize, diacritize, split sentences or change the case of text that it does not read. It does not guess the language of a word. It does not expand a contraction such as `can't`, because a speaker says it as written. The output is a function of the text, the language tag and the parameters, and never of what is installed beyond the declared dependencies.

<a id="design-2-1"></a>

## 2.1 The tokenizer

The tokenizer is an explicit hook. A caller passes its own tokenizer, and the default is `quebra_frases.span_indexed_word_tokenize`.
A token holds code point offsets into the input text. No span ends inside a token.

<a id="design-2-2"></a>

## 2.2 `NormalizationParams`

`NormalizationParams` is a frozen dataclass. It holds only strings, enums, frozensets, a `FrozenMap` and a bool, so it is hashable and a consumer can cache on it. It holds no callable and no language: `lang` is a separate argument, so one `params` value serves every language.

`None` in an option means the default of the resolved language and region. So `NormalizationParams()` reads every form that the language supports, in the way that its own standard reads it.

| Field | Values | What it changes |
| --- | --- | --- |
| `forms` | any subset of `Form` | Which written forms are read. The other forms stay as written |
| `date_order` | `DMY`, `MDY`, `YMD` | The reading of an ambiguous date such as `12/03/2024`. `en-US` reads it month first, so `12/03/2024` reads "December third twenty twenty-four" |
| `clock` | `12h`, `24h` | `14:30` as "two thirty PM" or "fourteen thirty" |
| `minute_style` | `number`, `phrase` | `2:30` as "two thirty" or "half past two" |
| `decimal_mark` | each mark that the language declares | Whether `3,5` is three and a half or thirty-five |
| `scale` | `short`, `long` | `10^9` as "bilhão" or "mil milhões" |
| `default_gender` | a map from a language code to a gender that the language declares | The gender of a number when the context gives none |
| `register` | `formal`, `colloquial` | Literary or spoken words for numbers, years and clock times |
| `phone_regions` | ISO 3166 region codes | The numbering plans that give evidence for a phone number |
| `lexicon` | language tag, then written form, then spoken words | Brand names and domain terms, claimed before any recognizer |
| `strict` | `True`, `False` | Raise, or keep the written form, when a form or an option cannot be honoured |

`forms` is one frozenset and not one boolean for each form, so a new form needs no new field. The methods `only`, `without` and `plus` give a changed copy. There is no named preset and no `ordinal_style` option.

With `clock="12h"`, the speller says the day period ("PM", "da tarde") when the written time does not show it and the hour is 0 or 13 to 23. In `en-US`, `14:30` gives "two thirty PM" and `2:30` gives "two thirty". A `minute_style` that the caller sets wins over the default of the register. A phrase exists only for a minute that the phrase table of the language file names, such as 15, 30 and 45 in `en`. Any other minute reads as a number.

A lexicon entry matches a whole written form, with its case. The character before the match and the character after it must not be a letter, a digit or a combining mark. When two keys match at one position, the longer key wins. A lexicon span has the form `LEXICON`, so `without(Form.LEXICON)` switches the lexicon off for one call.

<a id="design-2-3"></a>

## 2.3 A parameter that a language cannot honour

Each language file declares the values that it can produce for each option. The core checks `params` against that declaration before it reads any text, and the result follows `strict`.
A language with no grammatical gender gives `default_gender` and a gender in a hint no effect. A gender that a gendered language does not declare raises `UnsupportedParameterError` in both modes.

<a id="design-4-2"></a>

## 4.2 How a form is told apart from another

A form that shares its characters with another form needs evidence, and without evidence the text stays as written. A wrong reading is worse than none.
A word that also comes before a ratio or a quantity, such as `to`, `by` or `about`, is no time word.
The table of forms in [How it reads text](how-it-reads.md) gives the evidence for each form.

<a id="design-4-3"></a>

## 4.3 Digit runs that are not quantities

A run of digits is a phone number only with evidence: a leading `+` or `00` and a country code, a trunk prefix of a region, or a word before the run that names a phone or a code. Without evidence, a run stays a quantity.
A run with evidence reads digit by digit only when nothing joins it to other text. Otherwise the run stays as written.

A thin space (U+2009) or a figure space (U+2007) between two digits reads the same as a narrow no-break space (U+202F) in that language. Unicode Standard Annex #14 gives the figure space as "the preferred space to use in numbers". The SI Brochure (9th edition, section 5.4.4) divides digits into groups of three "by a space". Text that no span claims keeps its own space characters.

<a id="design-4-4"></a>

## 4.4 The fields of each form

Each form has one schema for `Span.fields`. A recognizer emits exactly those fields, and the contract test checks them.
A number in a field is a string of ASCII digits after digit folding. Every form that holds a number has a `prefix` and a `suffix` field: the proclitic and the case ending that the language file declares, or `""`.

<a id="design-4-5"></a>

## 4.5 E-mail and web addresses

An address reads piece by piece from tables of the language file. A run of letters reads as a word or letter by letter, each digit reads by its word in `digit_words`, and each symbol reads by its word in `electronic_symbols`. The words join with single spaces.

<a id="design-4-6"></a>

## 4.6 Runs of capital letters

The `LETTERS` form reads a run of two or more capital letters, as a word or letter by letter. `NormalizationParams()` holds no `LETTERS`, so a run stays as written until the caller turns the form on. A language file can name more forms in `default_forms`, and a call with no params reads them. The Dutch file names `LETTERS`: a phonemizer that reads `NCSC` as a word gives a cluster that no Dutch word has.
A run with a lowercase letter is not a run of this form. A language file can also list the initialisms that its official spelling writes in lowercase, and the form reads each of them letter by letter.

<a id="design-4-7"></a>

## 4.7 Units, currencies, symbols and emoji

The words for units, currencies, symbols and emoji come from the CLDR data of one pinned release, with plural forms and regional variants. A language file does not hand-write these tables.
An emoji sequence that starts with a letter or a digit and touches a letter or a digit on its left stays as written, together with the word that it touches.

A number followed by a unit symbol reads as the number and the unit name in the plural category of the number. Many symbols are also words or letters of running text, such as `in`, `A`, `ms` and `GB`. `GB` is also a word: it names Great Britain as often as gigabytes. So a symbol reads as a unit in one of two cases only. First, it cannot be a plain word: it holds a digit, `/`, a micro sign, `²`, `³`, `‰` or a `°` followed by a letter, or a capital letter after a lowercase letter, as in `kWh`. Second, the language file lists it in `unit_symbols`. A listed symbol that differs from a CLDR symbol of the locale only in case reads as that unit, so `ml` reads as `mL` in `en-US`. A symbol that matches a CLDR symbol only in another case and is not listed is a capitalised name. So `EV`, `MA` and `FT` read no unit, and `Team GB won 29 GB golds.` reads no gigabytes.

<a id="design-5-1"></a>

## 5.1 Types

`Span`, `Token`, `Features` and `Request` are immutable records. The offsets of a `Span` are code point offsets into the whole input text.
`Span.lead` and `Span.trail` hold only punctuation that stays as written. A proclitic or a case ending goes into `fields` as `prefix` or `suffix`.

<a id="design-5-2"></a>

## 5.2 The language file

A language file is `text2spoken/lang/<code>.py`, and `<code>` is a primary language subtag. It holds all the logic and all the tables of the language and its varieties, and it branches on the variety inside.
It exports one name, `LANGUAGE`, a `LanguageSpec`. The contract tests check each clause of the file.

<a id="design-5-3"></a>

## 5.3 What the core offers

The core holds the passes that languages share, such as block protection, number parsing, date field resolution, Roman numerals and the reading of a colour. A language file composes them.

A colour reads by the name of its six `rgb` digits in the `colors` table of the language, and a colour with no name reads its hex digits as the text writes them. The alpha of an eight-digit colour has no reading, and the core logs it as unread.

<a id="design-5-4"></a>

## 5.4 Spellers

Each language file names a speller for each form that speaks a number. The core offers one interface and three implementations, and it never chooses for a language.
When a speller refuses a number, the span stays as written. A correction of a speller output lives in one core table, never in a language file.

<a id="design-5-5"></a>

## 5.5 How a pass composes

A pass finds the tokens, lets each recognizer claim spans in the order that the language file lists, and then lets each verbalizer speak its span. A recognizer sees only the text that no span has claimed.
A form is read once, a pass never reads the output of another pass, and text outside a span does not change.
A reading can end in the fraction of a decimal, read digit by digit. When only spaces part it from a number that reads next, the mark `decimal_break` of the language file goes after the fraction, so that the digits of the two numbers do not join: `de-DE` reads `0,5 2` as "null Komma fünf, zwei". A number whose reading starts with a word, as "minus drei", needs no mark. `de`, `en`, `fr`, `it` and `nl` give the mark.

<a id="design-5-6"></a>

## 5.6 Agreement inside a language file

Gender, animacy and noun class are separate fields, and a language file declares the values that it has. A number word agrees by this order: the hint, then the noun that the form names, then `default_gender`.
Section [2.3](#23-a-parameter-that-a-language-cannot-honour) gives the result for a value that the language does not declare.

<a id="design-6"></a>

## 6. Language tags and the loader

`resolve` checks that the tag is a BCP 47 tag, standardizes it, adds the default region to a bare tag, selects the language file by the primary subtag, and selects the variety inside the file with `closest_lang`.
The full tag reaches every verbalizer through `Request.tag`.

<a id="design-6-1"></a>

## 6.1 A language with no file

A tag with no language file reads cardinals, decimals and a minus sign, with the words of numtag, of ovos-number-parser or of the CLDR RBNF rules, and the marks of CLDR.
It reads no ordinal, no clock time, no money, no percent, no measure, no numeric date and no fraction, so each of those stays as written.

The core reads a minus before a number: `-5` and `−5` read, and `5-10`, `A-5` and `-5%` do not. A minus that may mark something else stays as written. A minus after a number or a dash marks a range or a code, as in `5 -10`. A minus next to a currency symbol belongs to the amount, as in `Saldo: -50 €` and `€ -50`, and the core keeps money as written, so the whole amount stays.

<a id="design-7-1"></a>

## 7.1 Portuguese: gender, variety and context

`pt.py` serves `pt-PT`, `pt-BR` and the other varieties through `closest_lang`.
A currency names its minor unit, and the variety does not change that name.

<a id="design-8"></a>

## 8. Portability

The library is pure Python. It keeps no global state that changes output, does no work at import and uses no network.
A regular expression in language data uses a portable subset: no lookbehind, no lookahead, no backreference and no shorthand class, so each pattern ports as data.

<a id="design-10"></a>

## 10. Failure policy and errors

A recognizer declines a span when the written form allows more than one reading and the context does not choose one. A declined span stays as written.
When a speller or a verbalizer declines a claimed span, the text stays as written and one log warning names the form, the span and the reason. In strict mode the call raises `UnsupportedParameterError`.

<a id="design-11"></a>

## 11. Stable results

`normalize` is deterministic and idempotent: a second call on the output gives the same output.
A reading holds words only, so a second pass finds no digit and no symbol to read.

<a id="design-12"></a>

## 12. Dependencies

The library builds on `numtag`, `chronologia`, `unicode_rbnf`, `linguatag` and `quebra-frases` where their output
is right.
The colour tables are lowercase, with one name per colour in each language. A colour with no name in the table reads
its hex digits as the text writes them. `scripts/seed_colors.py` seeds them from one
palette of `ovos-color-parser`, and the runtime does not import that package.

<a id="design-12-1"></a>

## 12.1 Revision

`text2spoken.revision(lang)` gives a revision for the normalization stage. It must change when the output can change, and it may stay equal when the output cannot change.
The value is `"t2s1:"` and a SHA-256 in hex.

<a id="design-13"></a>

## 13. Test strategy

Real sentences are the tests, and each expected value comes from a source outside the code.

- **Rows.** One TSV for each language: `tests/data/<code>.tsv` with `id`, `tag`, `form`, `text`, `expected`, `source` and `checked_by`. A row is a sentence that a person writes, not a lone token. Each language has rows for each form that it declares, in each variety that it declares, and rows that must stay unread: `16:9`, `3:16`, `#decade` and `13/13/2024`.
- **Expected values.** Each comes from a cited rule, from arithmetic done by hand, or from a native speaker. No expected value comes from a run of the code. `checked_by` names the native speaker, or says `unchecked`.
- **Citations.** The `source` column of a row cites a section of this page as `design.md#design-N`, and a test checks that each citation has an anchor.

<a id="design-15"></a>

## 15. Target readings

Each row gives a written form, its tag and the reading that the library gives.

| Input | Tag | Reading, with its rule |
| --- | --- | --- |
| `Dr. Smith paid 20% at 14:30.` | `en-US` | `... at two thirty PM.` `at` is a time word, and the default of `en-US` is `clock="12h"` with `minute_style="number"`. With `24h`, the reading is "fourteen thirty" |
| `Born 12/03/2024.` | `en-GB` | `Born the twelfth of March twenty twenty-four.` The day comes first. No weekday is added |
| `12/03/2024` | `pt-PT` | `doze de março de dois mil e vinte e quatro` |
| `1/2` | `pt-PT` | `um meio`. `1/2 kg` as `meio quilo` needs a native check |
| `It costs $5.` | `en` | `It costs five dollars.` The `MONEY` form |
| `5+3 is 8.` | `en` | `five plus three is eight.` The `EXPRESSION` form |
| `.5`, `-5` | `en` | `zero point five`, `minus five` |
| `1.2345` | `en` | `one point two three four five`, with `places=4` |
| `3,5 kilo.` | `eu` | `hiru koma bost kilo.` The decimal mark of `eu` |
| `Hazten da %20.` | `eu` | `Hazten da ehuneko hogei.` The percent sign before the number |
| `O dr. Silva.` | `pt-PT` | `O doutor Silva.` The `abbreviations_any_case` table |
| `1 casa e 2 casas.` | `pt-PT` | `uma casa e duas casas.` Agreement, section 5.6 |
| `٣ سيارات` | `ar` | `ثلاث سيارات`. Gender polarity |
| `A cor é #FF0000 e o quarto #20.` | `pt-PT` | `A cor é vermelho e o quarto número vinte.` The colour table gives `vermelho`. `número vinte` needs a native check |
| `Luís XIV.`, `XX. mendean` | `pt-PT`, `eu` | `Luís Catorze.`, `hogeigarren mendean` |
| `16:9`, `3:16`, `24/7`, `50/50` | `en` | `16:9` reads only near a word that shows a ratio, and `3:16` stays as written. `24/7` and `50/50` read from the `en` idiom table |
| `can't`, `I'd` | `en` | Unchanged. The library reads no contraction |
| `Write to ann@example.com.` | `en` | `Write to ann at example dot com.` The `ELECTRONIC` form of section 4.5 |
| A postal address | any | Unchanged. No rule source reads it |

<a id="design-16"></a>

## 16. Rulings

A unit symbol, in its written case, and an operator such as `×`, `x`, `*`, `/`, `+` or `=` block a year, as in `in 2048 MB`, `in 1800 MHz` and `in 1920 × 1080 pixels`. A capitalised name does not block a year, as in `In 1999 Smith won.` and `In 1995 MA voters chose him.` `GB` is no unit of `en.py`, because it names Great Britain as often as gigabytes: `In 2012 GB won 29 golds.` reads no gigabytes. `MHz`, `GHz` and `MB` stay units.

<a id="design-17"></a>

## 17. Reading a form that the caller names (say-as)

A say-as names the form of one run of text. The markup is the evidence that a recognizer of section [4.2](#42-how-a-form-is-told-apart-from-another) asks for.
A say-as that cannot be read gives the plain reading and one log warning.

<a id="design-17-4"></a>

## 17.4 How a say-as reads

1. **Resolve.** The core strips the white space from `interpret_as` and `format` and casefolds them. It looks the value up in a table of values, with the aliases `number`, `spell-out`, `letters` and `verbatim`, and reads the `format` and the `detail` for that value (section 17.5).
2. **Claim first.** The recognizers of the language for the form of the say-as run before every other recognizer, the lexicon included, whatever `params.forms` holds. The author named the form for this run, and that is more specific than a consumer lexicon. So `characters` reads under the default forms, and a say-as date reads with `params.without(Form.DATE)`.
3. **Take the markup as evidence.** The markup serves as evidence for the candidates that the evidence rule of section 4.2 refuses, when their fields are valid for the form. The token rule of section 2.1 still applies, so no span ends inside a word. A span whose fields disagree with the format is no candidate: a numeric date in another field order, and a time outside the hours of `hms12`. With `telephone`, a span that a recognizer keeps as written for want of evidence of a phone number is a candidate, because the markup is that evidence: `912 345 678` reads digit by digit in `en`, where the plain reading keeps it as a grouped number. With `telephone`, `digits` and `characters`, no space joins groups of digits, because the markup asks for every digit. Each other value keeps such a span as written.
4. **Read the rest.** Every recognizer of `params.forms` then runs on the characters that no say-as span claimed, with the params of the call with no say-as. Three rules keep the other text as the plain reading reads it:
   - A say-as span that waits on a joined digit (section 4.2), such as a run that a letter or a digit touches, holds its characters against the other say-as spans only. So with `digits`, `Flight 12 at 10:30` reads the time.
   - A say-as span that cuts a span of the plain analysis is no candidate. So a URL, an e-mail address or a phone number reads whole.
   - A say-as span over the word next to a span that the plain analysis keeps as written is no candidate. That word is the evidence that keeps the span, as `Call` keeps `112` in `Call 112+1.`
5. **Speak.** The verbalizer of the language speaks each span. Four core readings take the place of a verbalizer for the spans that the say-as recognizers make: a bare ordinal, `digits`, `characters` and `telephone` (section 17.5).
6. **Decline.** When no span of the say-as is claimed, or the verbalizer declines a say-as span, the call gives the plain reading and one log warning (section 17.6).

One `normalize` call reads one say-as.

<a id="design-17-5"></a>

## 17.5 The map of each value

Each `interpret-as` value maps to one form, with its `format` and `detail`. A value whose form the language does not read is unsupported in that language.
A language with no file reads a `date` through the CLDR `long` date pattern of its locale.

---
[← Development](development.md) · [Home](index.md)
