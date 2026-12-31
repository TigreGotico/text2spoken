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

The feminine hundreds are one word, «duzientas» and «trezientas», as in Vasconcellos (1900), vol. 1, p.348: `Ten 200 horas.` reads `Ten duzientas horas.`

## Clock times

A time `H:MM` reads as the hour, `i` and the minutes. The hour is feminine: `ũa`, `dues`. The minutes are masculine. `H:00` reads as the hour alone, and `H:30` reads `i meia`. The hour 12 reads `meidie`, and the time 0:00 reads `meia nuite`, when no article stands right before the time and no `horas` or `h` follows it. The file adds no article and no verb: the words around the time stay as written.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Cumeço a las 6:30 oije.` | `mwl-PT` | Cumeço a las seis i meia oije. |
| `Cumeço a las 1:30 oije.` | `mwl-PT` | Cumeço a las ũa i meia oije. |
| `Cumeço a las 2:00 oije.` | `mwl-PT` | Cumeço a las dues oije. |
| `Stou ende a las 12:20 oije.` | `mwl-PT` | Stou ende a las doze i binte oije. |
| `Stou ende a 12:20 oije.` | `mwl-PT` | Stou ende a meidie i binte oije. |
| `Stou ende a las 9:45 oije.` | `mwl-PT` | Stou ende a las dieç menos un quarto oije. |
| `Stou ende a las 9:15 oije.` | `mwl-PT` | Stou ende a las nuobe i quinze oije. |
| `Stou ende a las 1:45 oije.` | `mwl-PT` | Stou ende a las dues menos un quarto oije. |
| `Benió dende 0:00 oije.` | `mwl-PT` | Benió dende meia nuite oije. |
| `Benió dende 12:00 oije.` | `mwl-PT` | Benió dende meidie oije. |
| `Stou ende a las 12:00 oije.` | `mwl-PT` | stays as written |

A time reads only with a time word: `las`, `dende`, `até`, `antes de` or `apuis de` before it, `a` before the hours 12 and 0, or `horas` or `h` after it. A time with no time word, as `6:30` in `Ye 6:30 oije.`, stays as written. The hours 13 to 23 read as 24-hour numbers.

The quarter to the hour reads `H+1 menos un quarto` when `las` stands right before the time and H+1 is from 2 to 12. Only the hour 2 has a feminine form (`dues`); `trés` to `doze` have one form. So `las 1:45` reads `las dues menos un quarto` and `las 11:45` reads `las doze menos un quarto`. The times 12:45, 0:45 and 13:45 to 23:45 stay as written: H+1 would be `ũa` or a 24-hour number. The quarter past the hour (`:15`) reads as the hour, `i` and `quinze`, following the pattern of the other minutes. The hour 24 and every 0:MM with MM above 0 stay as written, because no source reads them.

The words `meidie` and `meia nuite` take no article. Ferreira (Gramática mirandesa, s.d., section on the article, https://sendim.net/gramatica): «Para andicar la hora usa-se siempre l artigo … Que horas son? Son las dues menos un quarto.» and «Eiceçones: nun s’usa l artigo culas spressones meidie i meia nuite». So 12:00 and 0:00 read as `meidie` and `meia nuite` only when no article (`l`, `la`, `ls`, `las`) stands right before the time and no `horas` or `h` follows it. Otherwise the time stays as written. In the same places the hour 12 of 12:MM reads as a number: `las 12:20` reads `las doze i binte`, and `a 12:20` reads `a meidie i binte`, as the blog writes it. The quarter to the hour with `horas` or `h` after it stays as written.

The sources of the other readings are the Froles Mirandesas blog: «a las seis i meia de la tarde», «a las nuobe i meia de la nuite» and «a meidie i binte». The minutes above 20 follow the pattern of «meidie i binte». The standard form of the hour 9 is `nuobe`, the form of the Adenda and of current native text (Ferreira 2003, p.341: the Adenda drops iê and uô). `nuôbe` is the variant of the Convenção 1999.

## Gender

The file knows the gender of 14 nouns and of their plurals. A number before one of these nouns agrees with it.

| Gender | Nouns | Source |
| --- | --- | --- |
| feminine | `hora`, `beç` | issue 1156 |
| feminine | `calor`, `fresca`, `risa`, `questume`, `pantasma` | Ferreira, "Sustantibo (2)": «son femeninos: la calor; la fresca; la risa; la questume; la pantasma» |
| masculine | `die` | issue 1156 |
| masculine | `delor`, `alcatre`, `febre`, `naciente`, `quemido`, `stante` | Ferreira, "Sustantibo (2)": «son masculinos: l alcatre; l delor; l febre; l naciente; l quemido; l stante» |

Ferreira lists the second and third rows as nouns whose gender is the opposite of Portuguese. The plurals follow Ferreira, "Sustantibo (1)": a vowel adds `-s`, and `-r` adds `-es` (`calor`, `calores`). `fin` and `sangre` take both genders («la fin / l fin; la sangre / l sangre»), so the file does not list them.

A number before any other noun reads in the masculine. Ferreira gives the gender of a noun by its ending only «an regra», with exceptions, so the file does not apply endings. This default has no source.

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
| Ferreira, *Gramática mirandesa* (s.d.), the article (sendim.net/gramatica) | «Son las dues menos un quarto»; «nun s’usa l artigo culas spressones meidie i meia nuite» |
| Ferreira, *Gramática mirandesa* (s.d.), "Sustantibo (1)" and "Sustantibo (2)" (sendim.net/gramatica/nomes) | The gender of `calor`, `fresca`, `risa`, `questume`, `pantasma`, `delor`, `alcatre`, `febre`, `naciente`, `quemido` and `stante`; the plural endings |
| Froles Mirandesas (2014/09, 2015/07, 2019/06) | The clock times `seis i meia`, `nuobe i meia` and `meidie i binte` |
| Ferreira, «Ls numarales» (sendim.net/gramatica/numarales) | The cardinal words `siete`, `nuobe` and `quinze` |
| numtag | The words of each cardinal, in the masculine and in the feminine |

The gender of `hora`, `beç` and `die` was agreed with the Mirandese owner session on issue 1156. Each row in `tests/data/mwl.tsv` cites a source. No native speaker has checked the rows.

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
