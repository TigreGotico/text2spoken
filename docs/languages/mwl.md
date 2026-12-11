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

The file reads cardinals, clock times and lexicon entries. Only 1, 2 and the hundreds from 200 to 900 change with the gender of the noun that follows. All other number words have one form.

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

## Clock times

A time `H:MM` reads as the hour, `i` and the minutes. The hour is feminine: `ũa`, `dues`. The minutes are masculine. `H:00` reads as the hour alone, and `H:30` reads `i meia`. The hour 12 reads `meidie`. The file adds no article and no verb: the words around the time stay as written.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Cumeço a las 6:30 oije.` | `mwl-PT` | Cumeço a las seis i meia oije. |
| `Cumeço a las 1:30 oije.` | `mwl-PT` | Cumeço a las ũa i meia oije. |
| `Cumeço a las 2:00 oije.` | `mwl-PT` | Cumeço a las dues oije. |
| `Stou ende a las 12:20 oije.` | `mwl-PT` | Stou ende a las meidie i binte oije. |

A time reads only with a time word: `las`, `dende`, `até`, `antes de` or `apuis de` before it, `a` before the hour 12, or `horas` or `h` after it. A time with no time word, as `6:30` in `Ye 6:30 oije.`, stays as written. The hours 13 to 23 read as 24-hour numbers. The quarters (`:15`, `:45`) and the hours 0 and 24 stay as written, because no source reads them. The sources are the Froles Mirandesas blog: «a las seis i meia de la tarde», «a las nuobe i meia de la nuite» and «a meidie i binte». The minutes above 20 follow the pattern of «meidie i binte». The standard form of the hour 9 is `nuobe`, the form of the Adenda and of current native text (Ferreira 2003, p.341: the Adenda drops iê and uô). `nuôbe` is the variant of the Convenção 1999, and numtag writes it (numtag#766).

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
| Froles Mirandesas (2014/09, 2015/07, 2019/06) | The clock times `seis i meia`, `nuobe i meia` and `meidie i binte` |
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
