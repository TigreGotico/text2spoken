# Design

<!-- agent-hint
covers: the numbered design rules that the comments in text2spoken/ cite as `docs/design.md#design-N`.
source: text2spoken/, tests/test_design_citations.py
generated: no
verify: `python scripts/check_doc_page.py docs/design.md`
see: how-it-works.md, adding-a-language.md
-->

This page states the design rules that the code cites. Each section has an anchor `design-N`, where `N` is the section number with a hyphen in place of each full stop.

<a id="design-2-1"></a>

## 2.1 The tokenizer

The tokenizer is an explicit hook. A caller passes its own tokenizer, and the default is `quebra_frases.span_indexed_word_tokenize`.
A token holds code point offsets into the input text. No span ends inside a token.

<a id="design-2-3"></a>

## 2.3 A parameter that a language cannot honour

Each language file declares the values that it can produce for each option. The core checks `params` against that declaration before it reads any text, and the result follows `strict`.
A language with no grammatical gender gives `default_gender` and a gender in a hint no effect. A gender that a gendered language does not declare raises `UndefinedGrammaticalGender` in both modes.

<a id="design-4-2"></a>

## 4.2 How a form is told apart from another

A form that shares its characters with another form needs evidence, and without evidence the text stays as written. A wrong reading is worse than none.
A word that also comes before a ratio or a quantity, such as `to`, `by` or `about`, is no time word.
The table of forms in [How it reads text](how-it-reads.md) gives the evidence for each form.

<a id="design-4-3"></a>

## 4.3 Digit runs that are not quantities

A run of digits is a phone number only with evidence: a leading `+` or `00` and a country code, a trunk prefix of a region, or a word before the run that names a phone or a code. Without evidence, a run stays a quantity.
A run with evidence reads digit by digit only when nothing joins it to other text. Otherwise the run stays as written.

<a id="design-4-4"></a>

## 4.4 The fields of each form

Each form has one schema for `Span.fields`. A recognizer emits exactly those fields, and the contract test checks them.
A number in a field is a string of ASCII digits after digit folding. Every form that holds a number has a `prefix` and a `suffix` field: the proclitic and the case ending that the language file declares, or `""`.

<a id="design-4-5"></a>

## 4.5 E-mail and web addresses

An address reads piece by piece from tables of the language file. A run of letters reads as a word or letter by letter, each digit reads by its word in `digit_words`, and each symbol reads by its word in `electronic_symbols`. The words join with single spaces.

<a id="design-4-6"></a>

## 4.6 Runs of capital letters

The `LETTERS` form reads a run of two or more capital letters, as a word or letter by letter. The form is off by default, so a run stays as written until the caller turns the form on.
A run with a lowercase letter is not a run of this form.

<a id="design-4-7"></a>

## 4.7 Units, currencies, symbols and emoji

The words for units, currencies, symbols and emoji come from the CLDR data of one pinned release, with plural forms and regional variants. A language file does not hand-write these tables.
An emoji sequence that starts with a letter or a digit and touches a letter or a digit on its left stays as written, together with the word that it touches.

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

<a id="design-5-4"></a>

## 5.4 Spellers

Each language file names a speller for each form that speaks a number. The core offers one interface and three implementations, and it never chooses for a language.
When a speller refuses a number, the span stays as written. A correction of a speller output lives in one core table, never in a language file.

<a id="design-5-5"></a>

## 5.5 How a pass composes

A pass finds the tokens, lets each recognizer claim spans in the order that the language file lists, and then lets each verbalizer speak its span. A recognizer sees only the text that no span has claimed.
A form is read once, a pass never reads the output of another pass, and text outside a span does not change.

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
When a speller or a verbalizer declines a claimed span, the text stays as written and one log warning names the form, the span and the reason. In strict mode the call raises `UnreadFormError`.

<a id="design-11"></a>

## 11. Stable results

`normalize` is deterministic and idempotent: a second call on the output gives the same output.
A reading holds words only, so a second pass finds no digit and no symbol to read.

<a id="design-12"></a>

## 12. Dependencies

The library builds on `ovos-number-parser`, `ovos-date-parser`, `unicode_rbnf` and `quebra-frases` where their output
is right, and a parser import happens inside the function that needs it.
The colour tables are lowercase, with one name per colour in each language. `scripts/seed_colors.py` seeds them from one
palette of `ovos-color-parser`, and the runtime does not import that package.

<a id="design-12-1"></a>

## 12.1 Revision

`text2spoken.revision(lang)` gives a revision for the normalization stage. It must change when the output can change, and it may stay equal when the output cannot change.
The value is `"t2s1:"` and a SHA-256 in hex.

<a id="design-17"></a>

## 17. Reading a form that the caller names (say-as)

A say-as names the form of one run of text. The markup is the evidence that a recognizer of section [4.2](#42-how-a-form-is-told-apart-from-another) asks for.
A say-as that cannot be read gives the plain reading and one log warning.

<a id="design-17-4"></a>

## 17.4 How a say-as reads

The recognizers of the named form claim first, then the markup serves as evidence for the candidates that the evidence rule refuses. Every recognizer of `params.forms` then reads the characters that no say-as span claimed.
A say-as span that cuts a span of the plain analysis is no candidate.

<a id="design-17-5"></a>

## 17.5 The map of each value

Each `interpret-as` value maps to one form, with its `format` and `detail`. A value whose form the language does not read is unsupported in that language.
A language with no file reads a `date` through the CLDR `long` date pattern of its locale.

---
[← Development](development.md) · [Home](index.md)
