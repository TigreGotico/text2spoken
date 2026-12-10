# Mirandese

<!-- agent-hint
covers: what the Mirandese file reads, its variety, options, sources and limits.
source: text2spoken/lang/mwl.py, tests/data/mwl.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/mwl.md`
see: gl.md, ../how-it-reads.md
-->

The file `text2spoken/lang/mwl.py` reads Mirandese. It reads as a language with no file ([How it reads text](../how-it-reads.md#a-language-with-no-file)), with the number words of numtag, and adds the gender of a number before a noun. The base install holds numtag.

## What it reads

The file reads cardinals and lexicon entries. Only 1, 2 and the hundreds from 200 to 900 change with the gender of the noun that follows. All other number words have one form.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Ten 1 hora.` | `mwl-PT` | Ten ũa hora. |
| `Son 2 horas.` | `mwl-PT` | Son dues horas. |
| `Fui 2 beçs a l praça.` | `mwl-PT` | Fui dues beçs a l praça. |
| `Passórun 2 delores.` | `mwl-PT` | Passórun dous delores. |
| `Ten 1 die.` | `mwl-PT` | Ten un die. |
| `Ten 21 horas.` | `mwl-PT` | Ten bint'i ũa horas. |
| `Passórun 22 dies.` | `mwl-PT` | Passórun bint'i dous dies. |
| `Ten 2 dies.` | `mwl-PT` | Ten dous dies. |
| `Ten 5 horas.` | `mwl-PT` | Ten cinco horas. |
| `Ten -2 horas.` | `mwl-PT` | Ten menos dues horas. |

The feminine hundreds wait for numtag#765: numtag writes them in two words, and Vasconcellos (1900), vol. 1, p.348 writes one word, «duzientas» and «trezientas». The file does not change the forms of numtag.

## Gender

The file knows the gender of four nouns and of their plurals. `hora` and `beç` are feminine. `delor` and `die` are masculine. A number before one of these nouns agrees with it. A number before any other noun reads in the masculine, because no source gives a rule for the gender of a Mirandese noun or a list of nouns. This default has no source.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Ten 1 casa.` | `mwl-PT` | Ten un casa. |
| `Ten 2 casas.` | `mwl-PT` | Ten dous casas. |

## Varieties

| Tag | Notes |
| --- | --- |
| `mwl-PT` (the default variety) | Mirandese, in the spelling of the Convenção Ortográfica of 1999. |

## Options

| Option | Values | Default (`mwl-PT`) |
| --- | --- | --- |
| `date_order` | changes nothing | - |
| `clock` | changes nothing | - |
| `minute_style` | changes nothing | - |
| `decimal_mark` | changes nothing | - |
| `scale` | changes nothing | - |
| `default_gender` | `feminine`, `masculine` | `masculine` |
| `phone_regions` | changes nothing | - |
| `register` | changes nothing | - |

`default_gender` sets the gender of a number before a noun that the file does not list.

## Sources

| Source | What it gives |
| --- | --- |
| Convenção Ortográfica da Língua Mirandesa (1999), "Numerais", PDF p.55 | «1 - Un, Ũa», «2 - Dous, Dues», «21 - Bint'i un, Bint'i ũa» |
| Vasconcellos (1900), *Estudos de philologia mirandesa*, vol. 1, §189, p.348 and p.350 Obs. 2.ª | "só são declinaveis os dois primeiros cardinaes, e os comprehendidos entre ciê e mil": the hundreds decline |
| numtag | The words of each cardinal, in the masculine and in the feminine |

The gender of `hora`, `beç`, `delor` and `die` was agreed with the Mirandese owner session on issue 1156. Each row in `tests/data/mwl.tsv` cites a source. No native speaker has checked the rows.

## Limits

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Ten 1,5 horas.` | `mwl-PT` | stays as written | A decimal stays as written. |
| `Ten 5 € oije.` | `mwl-PT` | stays as written | An amount stays as written, as in a language with no file. |
| `Ten 20% de ganho.` | `mwl-PT` | stays as written | A percentage stays as written. |
| `Pesa 5 kg.` | `mwl-PT` | stays as written | A measure stays as written. |
| `Ten 1 bela hora.` | `mwl-PT` | Ten un bela hora. | The gender comes from the word right after the number only, so a noun after an adjective reads in the masculine. |

---
[← Korean](ko.md) · [Home](../index.md) · [Russian →](ru.md)
