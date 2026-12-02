# Performance

<!-- agent-hint
covers: what a normalize call costs in process time: the import, the first call, a later call, and a longer text.
source: scripts/bench_performance.py, benchmarks/results/performance.json, text2spoken/core/language.py:_registry
generated: the tables and docs/img/performance.svg, from benchmarks/results/performance.json, by scripts/docs_figures.py
verify: `python scripts/check_doc_page.py docs/performance.md`
see: threads-and-servers.md, how-it-works.md
-->

This page gives the cost of a `normalize` call: the import, the first call, a later call, and a longer text. Use it to decide where to warm up and how much text to give to one call.

## Example

The benchmark reads one sentence for each of five tags. The sentence holds an abbreviation, a sum of money, a number, a date and a time:

```python
>>> from text2spoken import normalize
>>> normalize("Dr Smith paid £3.50 for 2 tickets on 14 March 2024 at 7:30 pm.", "en-GB")
'Doctor Smith paid three pounds and fifty pence for two tickets on the fourteenth of March twenty twenty-four at seven thirty PM.'
>>> normalize("O Dr. Silva pagou 3,50 € por 2 bilhetes a 14 de março de 2024 às 19:30.", "pt-PT")
'O Doutor Silva pagou três euros e cinquenta cêntimos por dois bilhetes a catorze de março de dois mil e vinte e quatro às dezanove e trinta.'
```

## What the numbers say

All numbers are process time: the CPU time of the Python process. Each first-call number is the median of 3 fresh processes. A busy machine moves process time less than wall time. The numbers come from one machine, and the file `benchmarks/results/performance.json` holds them. `python scripts/bench_performance.py` measures again on your machine and writes that file. The tables below come from it.

<!-- performance-table -->
`import text2spoken` takes 123 ms of process time.

| Tag | Sentence | First call, in a fresh process (ms) | First call after another tag (ms) | Later call (ms) |
| --- | --- | ---: | ---: | ---: |
| `pt-PT` | O Dr. Silva pagou 3,50 € por 2 bilhetes a 14 de março de 2024 às 19:30. | 452 | 108 | 8.9 |
| `en-GB` | Dr Smith paid £3.50 for 2 tickets on 14 March 2024 at 7:30 pm. | 399 | 68 | 6.3 |
| `fr-FR` | Le Dr Martin a payé 3,50 € pour 2 billets le 14 mars 2024 à 19 h 30. | 434 | 79 | 8.1 |
| `de-DE` | Dr. Schmidt zahlte 3,50 € für 2 Karten am 14. März 2024 um 19:30 Uhr. | 360 | 41 | 5.0 |
| `es-ES` | El Dr. García pagó 3,50 € por 2 entradas el 14 de marzo de 2024 a las 19:30. | 329 | 42 | 5.2 |

| Characters | Time of one call (ms) | Microseconds for each character |
| ---: | ---: | ---: |
| 945 | 64.8 | 69 |
| 3,969 | 254.2 | 64 |
| 15,939 | 1,191.2 | 75 |

The numbers come from 11th Gen Intel(R) Core(TM) i9-11900H @ 2.50GHz, Python 3.14.6. A later call is the mean of 200 calls. A text of `en-GB` takes the mean of 5 calls.
<!-- /performance-table -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/performance-dark.svg">
  <img alt="Process time of one normalize call for en-GB text: 945 characters take 64.8 ms, 3,969 characters take 254.2 ms, 15,939 characters take 1,191.2 ms, on an Intel Core i9-11900H." src="img/performance.svg">
</picture>

`img/plot_performance.py` makes this figure from `benchmarks/results/performance.json`.

*Figure: the process time of one `normalize` call against the length of the text, `en-GB`. The time grows in proportion to the length.*

Three costs follow from the tables:

1. The import is cheap. `import text2spoken` loads no language file and no number library.
2. The first call is the dearest. It imports every language file in `text2spoken.lang` once, whatever its tag, and the number and date libraries that its language uses.
3. The first call of another tag costs a fraction of the first call of the process. A later call of a short text costs a few milliseconds.

## Steps

1. Call `normalize` once for each tag that you use, when your program starts. The first user text then meets a warm library. [Threads and servers](threads-and-servers.md#warm-up) shows the call.
2. Give `normalize` a paragraph or a sentence at a time. The cost grows in proportion to the length, so one long text costs the same as its sentences, and short texts keep the latency of one call low.
3. To measure your own texts, count `time.process_time()` around a loop of calls after the first call:

   ```python
   import time
   from text2spoken import normalize

   normalize(text, tag)
   start = time.process_time()
   for _ in range(200):
       normalize(text, tag)
   print((time.process_time() - start) / 200 * 1000, "ms per call")
   ```

The cost per character depends on the forms that a text holds. [How it works](how-it-works.md#cost) shows the straight line of wall time for one text, and how the figure comes from `docs/img/timing.json`.

---
[← How it works](how-it-works.md) · [Home](index.md) · [Threads and servers →](threads-and-servers.md)
