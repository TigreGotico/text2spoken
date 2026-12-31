# The second pass

<!-- agent-hint
covers: the guarantee that a second normalize call on the output of a first call changes nothing, and the known limits where it does not.
source: tests/test_rows.py:test_row_is_idempotent, tests/known_limits.py:known_limit, tests/test_review_rules.py, tests/test_letters.py, tests/test_emoji.py, tests/test_core_open_issues.py
generated: no
verify: `python scripts/check_doc_page.py docs/second-pass.md`
see: how-it-works.md, how-it-reads.md, development.md
-->

The output of a `normalize` call is stable. A second call on the output returns it unchanged:

```python
>>> from text2spoken import normalize
>>> once = normalize("Meet at 14:30 for 2 hours.", "en-GB")
>>> once
'Meet at two thirty PM for two hours.'
>>> normalize(once, "en-GB") == once
True
```

## The guarantee

For the same tag and params, `normalize(normalize(text, tag, params), tag, params)` equals `normalize(text, tag, params)`. The row test `tests/test_rows.py::test_row_is_idempotent` checks this for each row of `tests/data`, in each language file, with the params of the row. Random-text tests check it for English, Portuguese and French with the default params, for English and Portuguese with the `LETTERS` form on, and for the languages of `tests/test_emoji.py` with the `EMOJI` form on. The only exceptions are the texts in a known limit below.

A known limit has one cause. A word of a reading becomes the key or the context of another form on the second pass. An address keeps some written forms inside its reading, and the second pass reads them. The `LETTERS` form can spell a run, and the second pass then reads a neighbour of the run that waited on a joined character.

`tests/known_limits.py` names each limit as a function of the text, and the tests exclude exactly these texts. A row whose source column names this page must be one of them.

## Known limits

Each row gives a text, its reading on the first pass, and its reading on the second pass.

| Limit | Written | Tag | Spoken | Second pass | Pinned by |
| --- | --- | --- | --- | --- | --- |
| The last label of an address and the full stop after it form an abbreviation key | `See a@b.etc.` | `en-GB` | See a at bee dot etc. | See a at bee dot et cetera. | row `en-358` |
| A final `@` reads "at", and the second pass takes it as the time word of the time after it | `Write x.com@ 9:30` | `en-GB` | Write ex dot com at 9:30 | Write ex dot com at nine thirty | row `en-359` |
| A month name at the edge of an address forms a date with the digits next to it | `See example.com/May 05 for details.` | `en-GB` | See example dot com slash May 05 for details. | See example dot com slash May fifth for details. | rows `en-364`, `en-365` |
| An address keeps a Roman numeral as written, and the second pass reads it | `Chapter XIV٢http://x` | `en-GB` | Chapter XIV two aitch tee tee pee colon slash slash ex | Chapter Fourteen two aitch tee tee pee colon slash slash ex | `known_limit` and the random-text tests |
| A currency sign that starts an address stays as written in its reading, and the second pass reads it with the number before the address as money | `Pay 2,51 €m.www.x.in` | `en-GB` | Pay 2,51 € em dot double-u double-u double-u dot ex dot i en | Pay two euros and fifty-one cents em dot double-u double-u double-u dot ex dot i en | rows `en-595`, `en-596` |
| A currency sign between a range and another sign keeps the range as written, and the second pass reads it | `0–2$€0` | `en-GB` | 0–2$zero euros | zero to two$zero euros | [Money, units and symbols](money-units-and-symbols.md) |
| A currency sign at the end of an address stays as written in the address, and the second pass reads it with the number next to it | `x@€ 08` | `en-GB` | ex at € 08 | ex at eight euros | [English](languages/en.md#currency-signs-next-to-other-text) |
| A title gives the evidence for a Roman numeral, and a mark joins the numeral to a number, so both stay as written. The reading of the title is no evidence, and the second pass reads the number | `D. IV-3` | `pt-PT` | Dom IV-3 | Dom IV três | `test_a_numeral_that_a_mark_joins_to_a_number_is_a_known_limit` |

With the `LETTERS` form on, two more limits hold. A Dutch call with no params has the form on. In the first, a number that a joining character ties to other text stays as written on the first pass. The first pass spells the run next to it, and the second pass reads the number. A Roman numeral that a mark joins to a number waits in the same way, and the second pass spells it. In the second, a [shouted](languages/nl.md) Dutch sentence holds a number. The words of its reading and the other lowercase words are as many as the words in capitals that stay words, or more. The sentence is then not shouted on the second pass, and a name in it reads letter by letter:

| Written | Tag | Spoken (`LETTERS` on) | Second pass (`LETTERS` on) | Pinned by |
| --- | --- | --- | --- | --- |
| `Sala 9#D. RTP.` | `pt-PT` | Sala 9#D. érre tê pê. | Sala nove#D. érre tê pê. | row `pt-188` |
| `A LC IV/2010` | `pt-BR` | A éle cê IV/2010 | A éle cê i vê/dois mil e dez | `test_a_numeral_that_a_mark_joins_to_a_number_is_a_known_limit` |
| `JOHN PAKT DE 21%` | `nl-NL` | JOHN PAKT DE eenentwintig procent | jee oo haa enn PAKT DE eenentwintig procent | `test_a_number_with_many_words_ends_a_shouted_sentence` |

With the form off, a second pass changes nothing for these texts.

A caller lexicon is a further limit. A lexicon key matches the text as written, and an address keeps an emoji sequence whole, so the key does not match in the address. The reading of the address puts a space before the sequence, and the second pass then reads the key. `tests/test_emoji.py::test_normalize_with_the_form_on_is_idempotent_on_random_text` excuses this break. [Addresses, letters and emoji](addresses-letters-and-emoji.md#limits-of-the-emoji-form) shows the case with the form on:

```python
>>> from text2spoken import FrozenMap, NormalizationParams
>>> grin = NormalizationParams(lexicon=FrozenMap({"en": FrozenMap({"😀": "grin"})}))
>>> once = normalize("x.org😀", "en-GB", grin)
>>> once
'ex dot org 😀'
>>> normalize(once, "en-GB", grin)
'ex dot org grin'
```

The pages of English and Portuguese list these cases with the reason for each, and more cases of their languages: [English](languages/en.md#addresses-on-a-second-pass) and [Portuguese](languages/pt.md#edge-cases).

## Open defects

Some texts change on a second pass because of a defect, not a limit. A strict `xfail` test names each one with its issue in `tests/test_core_open_issues.py` and `tests/test_lang_ar_open_issues.py`. A defect leaves this page when its issue closes.

---
[← How it works](how-it-works.md) · [Home](index.md) · [Performance →](performance.md)
