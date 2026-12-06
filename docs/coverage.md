# Languages at a glance

<!-- agent-hint
covers: which forms each language file reads, how many test rows each file holds, how many cite a source and how many a person checked.
source: text2spoken/lang/, text2spoken/core/language.py:supports, tests/data/*.tsv, scripts/docs_figures.py
generated: the support table and the no-file table, by scripts/docs_figures.py, and docs/img/forms-per-language.svg and docs/img/rows-per-language.svg, which docs/img/plot_forms_per_language.py and docs/img/plot_rows_per_language.py write
verify: `python scripts/check_doc_page.py docs/coverage.md`
see: how-it-reads.md, development.md, languages/en.md
-->

This page shows which forms each language file reads, and how well the test rows of each file are sourced. Use it to see where a language stops, before you read its page.

The leader languages come first in each table and figure, in this order: `pt-PT`, `pt-BR`, `es-CO`, `fr-FR`, `it-IT`, `de-DE`, `nl-NL`, `da-DK`, `kab`, `hi-IN`, `bn-IN` and `mwr`. The other languages follow.

## Forms that each language reads

Each language file reads the forms that its recognizers and verbalizers offer. `supports(lang).forms` lists them. A form that a file does not offer stays as written:

```python
>>> from text2spoken import normalize, supports
>>> len(supports("en-GB").forms), len(supports("ja").forms)
(22, 4)
>>> sorted(form.value for form in supports("ja").forms)
['cardinal', 'date', 'decimal', 'lexicon']
>>> normalize("5 kg and 3.5", "ja")
'5 kg and 三点五'
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/forms-per-language-dark.svg">
  <img alt="Matrix of 21 language files by 22 forms. Portuguese reads 20, Spanish 15, French 18, Italian 16, German 17, Dutch 15, Danish 6, Kabyle 2, Hindi 3, Bengali 3, Arabic 10, Catalan 12, Greek 5, English 22, Basque 14, Galician 11, Japanese 4, Korean 3, Russian 12, Tetun Dili 7, Chinese 11." src="img/forms-per-language.svg">
</picture>

`img/plot_forms_per_language.py` makes this figure from `supports(code).forms`.

*Figure: the forms that each language file reads. A large dot means the file reads the form. English reads the most forms, Danish reads six, Japanese reads four, Bengali, Hindi and Korean read three, and Kabyle reads two. The form `IDENTIFIER` has a column in no file, because no language file reads it, so the figure leaves it out.*

English reads all 22 forms that any file reads. Danish reads cardinals, decimals, ordinals, clock times, years and the lexicon. Japanese reads cardinals, dates, decimals and the lexicon. Hindi and Korean read cardinals, decimals and the lexicon. Bengali reads cardinals, years and the lexicon. Kabyle reads cardinals and the lexicon. A language page names the forms of its file in the sentence "The file reads ...". [How it reads text](how-it-reads.md#the-forms) lists every form and its default.

A tag with no language file reads only the forms that its number words give. When `numtag` has a writer for the language, `ovos-number-parser` has a module for it, or CLDR has spell-out rules for it, the tag reads cardinal numbers, and decimals when that owner reads them. A language with none of them reads only the lexicon. [How it reads text](how-it-reads.md#a-language-with-no-file) gives the rules.

The form `lexicon` reads an entry of the `lexicon` param, so a tag reads its lexicon even with no number words. `scripts/docs_figures.py` writes the sentence and the table below from `supports(tag).forms`:

<!-- no-file-table -->
One leader language has no language file. `mwr` reads `cardinal`, `decimal`, `lexicon`.

| Tag | Forms |
| --- | --- |
| `mwr` | `cardinal`, `decimal`, `lexicon` |
<!-- /no-file-table -->

## Support table

One row for each leader tag, then one row for each other language file. The Forms column lists the forms that `supports(tag).forms` gives, with their number. The row columns come from `tests/data/<code>.tsv` and count the whole file of the tag: a row is a policy row when its `source` column is `policy` or starts with `policy:`, a row is silver when its `source` column holds the word `silver`, a row is checked when its `checked_by` column says anything but `unchecked`, and every other row is cited. A policy row pins a decision of the library, not a fact of the language. The column "Rows of the tag" counts the rows that carry the regional tag. Tags with no region, such as `kab`, have no count of their own. A regional tag reads with the data of the file in the File column, so `pt-PT` and `pt-BR` share one file.

<!-- support-table -->
The 21 files hold 5,363 test rows. 143 rows are policy rows. 113 rows are silver, in 13 files: `bn`, `da`, `de`, `es`, `eu`, `fr`, `hi`, `it`, `kab`, `nl`, `pt`, `ru`, `tdt`. The other 8 files hold only cited rows: `ar`, `ca`, `el`, `en`, `gl`, `ja`, `ko`, `zh`. 22 of 5,363 rows (0.4 %) have a `checked_by` value other than `unchecked`; every other row says `unchecked`.

| Language | Tag | File | Forms | Rows | Rows of the tag | Cited | Policy | Silver | Checked |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Portuguese](languages/pt.md) | `pt-PT` | `pt.tsv` | 20: `abbreviation`, `cardinal`, `color`, `date`, `decimal`, `electronic`, `emoji`, `expression`, `fraction`, `letters`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `range`, `roman`, `symbol`, `telephone`, `time` | 1141 | 869 | 1104 | 10 | 27 | 14 (1.2 %) |
| [Portuguese](languages/pt.md) | `pt-BR` | `pt.tsv` | 20: `abbreviation`, `cardinal`, `color`, `date`, `decimal`, `electronic`, `emoji`, `expression`, `fraction`, `letters`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `range`, `roman`, `symbol`, `telephone`, `time` | 1141 | 272 | 1104 | 10 | 27 | 14 (1.2 %) |
| [Spanish](languages/es.md) | `es-CO` | `es.tsv` | 15: `abbreviation`, `cardinal`, `date`, `decimal`, `expression`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `range`, `roman`, `telephone`, `time` | 237 | 17 | 225 | 10 | 2 | 0 (0.0 %) |
| [French](languages/fr.md) | `fr-FR` | `fr.tsv` | 18: `abbreviation`, `cardinal`, `color`, `date`, `decimal`, `expression`, `fraction`, `idiom`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `range`, `roman`, `telephone`, `time`, `year` | 787 | 713 | 776 | 6 | 5 | 0 (0.0 %) |
| [Italian](languages/it.md) | `it-IT` | `it.tsv` | 16: `abbreviation`, `cardinal`, `date`, `decimal`, `emoji`, `expression`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `roman`, `symbol`, `telephone`, `time` | 512 | 493 | 420 | 91 | 1 | 0 (0.0 %) |
| [German](languages/de.md) | `de-DE` | `de.tsv` | 17: `abbreviation`, `cardinal`, `color`, `date`, `decimal`, `expression`, `fraction`, `idiom`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `range`, `telephone`, `time`, `year` | 197 | 170 | 159 | 2 | 36 | 0 (0.0 %) |
| [Dutch](languages/nl.md) | `nl-NL` | `nl.tsv` | 15: `abbreviation`, `cardinal`, `decimal`, `emoji`, `expression`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `symbol`, `telephone`, `time`, `year` | 231 | 207 | 206 | 0 | 25 | 0 (0.0 %) |
| [Danish](languages/da.md) | `da-DK` | `da.tsv` | 6: `cardinal`, `decimal`, `lexicon`, `ordinal`, `time`, `year` | 60 | 60 | 58 | 0 | 2 | 8 (13.3 %) |
| [Kabyle](languages/kab.md) | `kab` | `kab.tsv` | 2: `cardinal`, `lexicon` | 28 | - | 26 | 0 | 2 | 0 (0.0 %) |
| [Hindi](languages/hi.md) | `hi-IN` | `hi.tsv` | 3: `cardinal`, `decimal`, `lexicon` | 21 | 21 | 19 | 0 | 2 | 0 (0.0 %) |
| [Bengali](languages/bn.md) | `bn-IN` | `bn.tsv` | 3: `cardinal`, `lexicon`, `year` | 37 | 2 | 36 | 0 | 1 | 0 (0.0 %) |
| Marwari | `mwr` | none | 3: `cardinal`, `decimal`, `lexicon` | 0 | - | 0 | 0 | 0 | 0 |
| [Arabic](languages/ar.md) | `ar` | `ar.tsv` | 10: `cardinal`, `date`, `decimal`, `fraction`, `lexicon`, `measure`, `money`, `percent`, `range`, `time` | 329 | - | 329 | 0 | 0 | 0 (0.0 %) |
| [Catalan](languages/ca.md) | `ca` | `ca.tsv` | 12: `abbreviation`, `cardinal`, `decimal`, `emoji`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `symbol`, `time` | 142 | - | 142 | 0 | 0 | 0 (0.0 %) |
| [Greek](languages/el.md) | `el` | `el.tsv` | 5: `cardinal`, `date`, `fraction`, `lexicon`, `percent` | 157 | - | 157 | 0 | 0 | 0 (0.0 %) |
| [English](languages/en.md) | `en` | `en.tsv` | 22: `abbreviation`, `cardinal`, `color`, `date`, `decimal`, `electronic`, `emoji`, `expression`, `fraction`, `idiom`, `letters`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `range`, `roman`, `symbol`, `telephone`, `time`, `year` | 706 | - | 706 | 0 | 0 | 0 (0.0 %) |
| [Basque](languages/eu.md) | `eu` | `eu.tsv` | 14: `abbreviation`, `cardinal`, `date`, `decimal`, `expression`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `range`, `roman`, `time` | 171 | - | 170 | 0 | 1 | 0 (0.0 %) |
| [Galician](languages/gl.md) | `gl` | `gl.tsv` | 11: `abbreviation`, `cardinal`, `decimal`, `emoji`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `symbol` | 117 | - | 117 | 0 | 0 | 0 (0.0 %) |
| [Japanese](languages/ja.md) | `ja` | `ja.tsv` | 4: `cardinal`, `date`, `decimal`, `lexicon` | 39 | - | 39 | 0 | 0 | 0 (0.0 %) |
| [Korean](languages/ko.md) | `ko` | `ko.tsv` | 3: `cardinal`, `decimal`, `lexicon` | 60 | - | 60 | 0 | 0 | 0 (0.0 %) |
| [Russian](languages/ru.md) | `ru` | `ru.tsv` | 12: `abbreviation`, `cardinal`, `date`, `decimal`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `time`, `year` | 247 | - | 220 | 24 | 3 | 0 (0.0 %) |
| [Tetun Dili](languages/tdt.md) | `tdt` | `tdt.tsv` | 7: `date`, `lexicon`, `measure`, `money`, `percent`, `telephone`, `time` | 68 | - | 62 | 0 | 6 | 0 (0.0 %) |
| [Chinese](languages/zh.md) | `zh` | `zh.tsv` | 11: `cardinal`, `date`, `decimal`, `emoji`, `fraction`, `lexicon`, `measure`, `money`, `ordinal`, `percent`, `year` | 76 | - | 76 | 0 | 0 | 0 (0.0 %) |
<!-- /support-table -->

The Checked column gives the rows that a person checked. A reading that nobody checked is a cited claim, not a reviewed one.

## Forms that differ by region

The leader regions read most forms in the same way as the other regions of their language. These forms differ:

- `pt-PT` and `pt-BR`: `pt-BR` uses the short scale, so the word for `10^9` is *bilhão* ([pt.md](languages/pt.md#varieties)). The group mark is the space in `pt-PT` and the full stop in `pt-BR` ([pt.md](languages/pt.md#what-it-reads)). In `pt-PT` a unit after any decimal takes the plural, and in `pt-BR` a decimal below 2 takes the singular ([pt.md](languages/pt.md#limits)). After `artigo`, `pt-BR` reads a Roman numeral as an ordinal only up to nine ([pt.md](languages/pt.md#roman-numerals)).
- `es-CO`: the decimal mark is the comma ([es.md](languages/es.md#varieties)). `Cuesta $5.` stays as written, because `$` can be a peso or a dollar there ([es.md](languages/es.md#limits)).
- `fr-FR`: `fr-FR` is the default variety. It says *soixante-dix*, *quatre-vingts* and *quatre-vingt-dix*, where `fr-BE` and `fr-CH` say *septante* and *nonante* ([fr.md](languages/fr.md#varieties)).

## How well the rows are sourced

Each language file has a file of test rows in `tests/data`. Each row holds a written text and the spoken text that a cited rule or a calculation by hand gives, never a run of the code. A row whose reading no source holds is marked `silver` in its `source` column. The `checked_by` column of a row names the person who checked it, and says `unchecked` for nearly every row, as the support table shows. [Development](development.md#the-row-files) describes the columns.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rows-per-language-dark.svg">
  <img alt="Horizontal bars of the test rows of each language file, split into rows with a cited source and rows marked silver. Portuguese, French and English hold the most rows." src="img/rows-per-language.svg">
</picture>

`img/plot_rows_per_language.py` makes this figure from `tests/data`.

*Figure: the test rows of each language file, in blue where the row cites a source and in orange where it is marked silver. Portuguese, French and English hold the most rows. A file with no orange bar holds only cited rows.*

A silver row is a reading that no source states. The support table above counts the silver rows of each file.

The figures come from the files that the page names. `python scripts/docs_figures.py` writes them again, and `python scripts/docs_figures.py --check` exits 1 when a committed figure is out of date. The check leaves out the figure of rows, because each added test row changes it, and it leaves out the row columns of the support table for the same reason: add `--rows` to check both too. After each push to `dev`, the workflow `docs-figures.yml` writes the figures again and opens a pull request from the branch `chore/docs-figures` when a figure changed.

---
[← Addresses, letters and emoji](addresses-letters-and-emoji.md) · [Home](index.md) · [How it works →](how-it-works.md)
