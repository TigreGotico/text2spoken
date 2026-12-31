# Troubleshooting

<!-- agent-hint
covers: why a text stays as written, what an unknown tag does, and what a missing library looks like.
source: text2spoken/core/language.py:supports, text2spoken/core/language.py:check_tag, text2spoken/core/parsers.py, text2spoken/core/pipeline.py:analyze
generated: no
verify: `python scripts/check_doc_page.py docs/troubleshooting.md`
see: errors.md, how-it-reads.md
-->

This page helps you when a call gives a result that you did not expect. It covers the number that stays as written, a tag that the library does not know, and a library that is missing. [Errors and warnings](errors.md) lists each error class and warning, so this page does not repeat it.

## The number stays as written

A form that the library does not read stays as written, and no error follows in the default mode. Japanese reads cardinals, but it has no unit form, so the number before `kg` stays:

```python
>>> import logging, sys
>>> logging.getLogger("text2spoken").addHandler(logging.StreamHandler(sys.stdout))
>>> from text2spoken import Form, NormalizationParams, analyze, normalize, supports
>>> normalize("5 kg and 3.5", "ja")
unread written form '5' for ja-JP
'5 kg and 三点五'
>>> Form.MEASURE in supports("ja").forms
False
```

Find the cause in this order. Each step names a public call.

### Step 1: read the log

The logger `text2spoken` writes one warning for each digit run that stays as written. The warning names the run and the tag, as above. A reason follows when a reader declined the run. [Errors and warnings](errors.md#when-a-reading-stays-as-written) shows such a warning.

### Step 2: see which spans the library found

`analyze` returns the spans that claimed text. A run with no span was claimed by no form:

```python
>>> analysis = analyze("5 kg and 3.5", "en-GB")
>>> [(analysis.text[span.start:span.end], span.form.value) for span in analysis.spans]
[('5 kg', 'measure'), ('3.5', 'decimal')]
>>> analysis = analyze("5 kg and 3.5", "ja")
>>> [(analysis.text[span.start:span.end], span.form.value) for span in analysis.spans]
[('3.5', 'decimal')]
```

### Step 3: ask whether the language reads the form

`supports(tag).forms` lists the forms of the tag. A form that is not in it never reads, whatever the params say. [Languages at a glance](coverage.md#support-table) lists the forms of each language.

### Step 4: ask whether the call turned the form off

The params of the call hold the forms that are on. `LETTERS` and `EMOJI` are off by default (a Dutch call with no params has `LETTERS` on), and a call that uses `without` or `only` turns more off:

```python
>>> params = NormalizationParams().without(Form.CARDINAL)
>>> normalize("Buy 5 apples.", "en-GB", params)
'Buy 5 apples.'
>>> Form.CARDINAL in params.forms
False
>>> normalize("Buy 5 apples.", "en-GB", params.plus(Form.CARDINAL))
'Buy five apples.'
```

When all four steps give no cause, the text has a shape that no recognizer of the form claims. [How it reads text](how-it-reads.md) says what each form claims, and the page of the language lists its limits.

## The tag is unknown

A tag that does not parse as a BCP 47 tag raises `InvalidParameterError`, in both modes:

```python
>>> from text2spoken import InvalidParameterError
>>> try:
...     normalize("12", "en-GB!")
... except InvalidParameterError as error:
...     print(error)
not a BCP 47 language tag: 'en-GB!'
```

In the default mode, a tag that parses, but names a language with no number words, raises nothing. It reads only the lexicon, so every number stays as written and the log shows the warning of the section above:

```python
>>> supports("tlh").forms
frozenset({<Form.LEXICON: 'lexicon'>})
>>> normalize("Tenho 5 anos.", "tlh")
unread written form '5' for tlh
'Tenho 5 anos.'
```

`unread` lists the runs that stay as written, with their offsets, in either mode. In strict mode the same call raises `UnsupportedParameterError`, because the number stays as written:

```python
>>> from text2spoken import NormalizationParams, UnsupportedParameterError
>>> try:
...     normalize("Tenho 5 anos.", "tlh", NormalizationParams(strict=True))
... except UnsupportedParameterError as error:
...     print(error.unread)
('5',)
```

`supports(tag)` shows the same result without a text. The library standardizes the tag first, so the case and the underscore of a tag do not matter:

```python
>>> supports("PT_pt").tag
'pt-PT'
```

## A library is missing

text2spoken needs seven packages, and a normal install brings all of them. Its extras `ar`, `ca`, `es`, `eu`, `fr`, `gl`, `it`, `nl` and `ru` add nothing. The extra `pt` adds one package, tugalex, and Portuguese reads without it. The library imports its number and date libraries on first use, so a missing library shows as `ModuleNotFoundError` at the first number or date of a language, not at `import text2spoken`. One case gives no error: in a run of letters and digits that the library spells, a number library that is not installed makes it read the digits one by one. A pip install that is not given `--prerelease=allow` fails earlier, because the packages pin alpha releases; [Quickstart](quickstart.md#step-1-install-the-library) gives the install command.

This example blocks the import of the date library of `pt-PT`, to show what a call does when that library is missing:

```python
>>> from unittest import mock
>>> with mock.patch.dict(sys.modules, {"chronologia.spoken": None}):
...     try:
...         normalize("Dia 14/03/2024.", "pt-PT")
...     except ModuleNotFoundError as error:
...         print(error)
import of chronologia.spoken halted; None in sys.modules
```

With the package truly missing, the message reads `No module named 'chronologia'`. Install the package that the message names, then run the call again. `distributions` names the installed packages that write a language. A package that is missing is not in the tuple:

```python
>>> from text2spoken import distributions
>>> distributions("pt-PT")
('text2spoken', 'linguatag', 'quebra-frases', 'unicode-rbnf', 'numtag', 'chronologia')
```

---
[← Errors and warnings](errors.md) · [Home](index.md) · [Portuguese →](languages/pt.md)
