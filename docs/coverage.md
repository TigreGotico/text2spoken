# Languages at a glance

<!-- agent-hint
covers: which forms each language file reads, and how many test rows each file holds and how many cite a source.
source: text2spoken/lang/, text2spoken/core/language.py:supports, tests/data/*.tsv
generated: no, except docs/img/forms-per-language.svg and docs/img/rows-per-language.svg, which docs/img/plot_forms_per_language.py and docs/img/plot_rows_per_language.py write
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
  <img alt="Matrix of 21 language files by 22 forms. Portuguese reads 20, Spanish 14, French 18, Italian 15, German 17, Dutch 15, Danish 6, Kabyle 2, Hindi 3, Bengali 3, English 22, Basque 14, Russian 12, Catalan 12, Chinese 11, Galician 11, Arabic 10, Tetun Dili 7, Greek 5, Japanese 4, Korean 3." src="img/forms-per-language.svg">
</picture>

`img/plot_forms_per_language.py` makes this figure from `supports(code).forms`.

*Figure: the forms that each language file reads. A large dot means the file reads the form. English reads the most forms, Danish reads six, Japanese reads four, Bengali, Hindi and Korean read three, and Kabyle reads two. The form `IDENTIFIER` has a column in no file, because no language file reads it, so the figure leaves it out.*

English reads all 22 forms that any file reads. Danish reads cardinals, decimals, ordinals, clock times, years and the lexicon. Japanese reads cardinals, dates, decimals and the lexicon. Hindi and Korean read cardinals, decimals and the lexicon. Bengali reads cardinals, years and the lexicon. Kabyle reads cardinals and the lexicon. A language page names the forms of its file in the sentence "The file reads ...". [How it reads text](how-it-reads.md#the-forms) lists every form and its default.

A tag with no language file reads only the forms that its number words give. When `ovos-number-parser` has a module for the language, or CLDR has spell-out rules for it, the tag reads cardinal numbers, and decimals when that owner reads them. A language with neither reads only the lexicon. [How it reads text](how-it-reads.md#a-language-with-no-file) gives the rules.

The form `lexicon` reads an entry of the `lexicon` param, so a tag reads its lexicon even with no number words. `scripts/docs_figures.py` writes the sentence and the table below from `supports(tag).forms`:

<!-- no-file-table -->
One leader language has no language file. `mwr` reads `lexicon`.

| Tag | Forms |
| --- | --- |
| `mwr` | `lexicon` |
<!-- /no-file-table -->

## Forms that differ by region

The leader regions read most forms in the same way as the other regions of their language. These forms differ:

- `pt-PT` and `pt-BR`: `pt-BR` uses the short scale, so the word for `10^9` is *bilhão* ([pt.md](languages/pt.md#varieties)). The group mark is the space in `pt-PT` and the full stop in `pt-BR` ([pt.md](languages/pt.md#what-it-reads)). In `pt-PT` a unit after any decimal takes the plural, and in `pt-BR` a decimal below 2 takes the singular ([pt.md](languages/pt.md#limits)). After `artigo`, `pt-BR` reads a Roman numeral as an ordinal only up to nine ([pt.md](languages/pt.md#roman-numerals)).
- `es-CO`: the decimal mark is the comma ([es.md](languages/es.md#varieties)). `Cuesta $5.` stays as written, because `$` can be a peso or a dollar there ([es.md](languages/es.md#limits)).
- `fr-FR`: `fr-FR` is the default variety. It says *soixante-dix*, *quatre-vingts* and *quatre-vingt-dix*, where `fr-BE` and `fr-CH` say *septante* and *nonante* ([fr.md](languages/fr.md#varieties)).

## How well the rows are sourced

Each language file has a file of test rows in `tests/data`. Each row holds a written text and the spoken text that a cited rule, a calculation by hand or a native speaker gives, never a run of the code. A row whose reading no source holds is marked `silver` in its `source` column. [Development](development.md#the-row-files) describes the columns.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rows-per-language-dark.svg">
  <img alt="Horizontal bars of the test rows of each language file, split into rows with a cited source and rows marked silver. Portuguese, French and English hold the most rows." src="img/rows-per-language.svg">
</picture>

`img/plot_rows_per_language.py` makes this figure from `tests/data`.

*Figure: the test rows of each language file, in blue where the row cites a source and in orange where it is marked silver. Portuguese, French and English hold the most rows, and ten files hold only cited rows.*

Eleven files hold silver rows: those of Bengali, Danish, Dutch, German, Hindi, Italian, Kabyle, Portuguese, Russian, Spanish and Tetun Dili. A silver row is a reading that no source states.

The figures come from the files that the page names. `python scripts/docs_figures.py` writes them again, and `python scripts/docs_figures.py --check` exits 1 when a committed figure is out of date. The check leaves out the figure of rows, because each new test row changes it: add `--rows` to check it too. After each push to `dev`, the workflow `docs-figures.yml` writes the figures again and opens a pull request from the branch `chore/docs-figures` when a figure changed.

---
[← Addresses, letters and emoji](addresses-letters-and-emoji.md) · [Home](index.md) · [How it works →](how-it-works.md)
