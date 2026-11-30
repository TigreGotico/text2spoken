# Japanese

<!-- agent-hint
covers: what the Japanese file reads, its varieties, options, sources and limits.
source: text2spoken/lang/ja.py, tests/data/ja.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/ja.md`
see: ko.md, ../how-it-reads.md
-->

The file `text2spoken/lang/ja.py` reads Japanese. It needs no extra, because its number words come from the CLDR spell-out rules.

## What it reads

The file reads cardinals, decimals, a minus before them, numeric dates in the order 年, 月, 日 and lexicon entries. The number words are kanji numerals. The decimal mark reads 点. Each digit after the mark reads alone.

Japanese writes a number next to the word after it, with no space. The file reads such a number in kanji numerals, and the counter or word after it stays as written. The file writes no kana: the Japanese phonemizer pyopenjtalk-plus reads each kanji numeral with the sound of the word after it.

| Written | Tag | Spoken |
| --- | --- | --- |
| `9.58` | `ja-JP` | 九点五八 |
| `19.19` | `ja-JP` | 十九点一九 |
| `円周率は「3.14」です。` | `ja-JP` | 円周率は「三点一四」です。 |
| `気温は（-3.5）度。` | `ja-JP` | 気温は（マイナス三点五）度。 |
| `23` | `ja-JP` | 二十三 |
| `-5` | `ja-JP` | マイナス五 |
| `私は23個のリンゴを持っています。` | `ja-JP` | 私は二十三個のリンゴを持っています。 |
| `3.5キロ` | `ja-JP` | 三点五キロ |
| `3人` | `ja-JP` | 三人 |
| `第3章` | `ja-JP` | 第三章 |
| `2025/3/4` | `ja-JP` | 二千二十五年三月四日 |
| `2025年3月4日` | `ja-JP` | 二千二十五年三月四日 |

## Varieties

| Tag | Decimal mark | Group mark |
| --- | --- | --- |
| `ja-JP` (the default variety) | Full stop | Comma |

The marks come from CLDR. `ja` serves every Japanese tag.

## Options

| Option | Values | Default (`ja-JP`) |
| --- | --- | --- |
| `date_order` | changes nothing | - |
| `clock` | changes nothing | - |
| `minute_style` | changes nothing | - |
| `decimal_mark` | changes nothing | - |
| `scale` | changes nothing | - |
| `default_gender` | changes nothing | - |
| `phone_regions` | changes nothing | - |
| `register` | changes nothing | - |

## Sources

The number words come from the CLDR RBNF rule set `spellout-cardinal` of `ja`. A numeric date in the order 年, 月, 日 reads in the CLDR long date pattern of `ja`, with each field in kanji numerals. A numeric date in another order stays as written. The English Wikipedia article "Japanese numerals" says that a number before a counter is also written in kanji numerals: "三人, 七月 and 二十歳 are also acceptable to write (albeit less common)." The English Wiktionary entry "小数点" gives the reading of the decimal mark: "A decimal point itself is pronounced as てん (ten, literally “dot”)." The docstring of [`ja.py`](../../text2spoken/lang/ja.py) quotes each source.

Each row in `tests/data/ja.tsv` cites a source. No native speaker has checked the rows.

## Limits

In kanji numerals, pyopenjtalk-plus reads some numbers as other words, as 八百 as ヤオ.

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `3.0` | `ja-JP` | stays as written | A decimal whose digits after the mark are all zero stays as written. |
| `残高: -50 €` | `ja-JP` | stays as written | Money stays as written, as in a language with no file. |

---
[← Italian](it.md) · [Home](../index.md) · [Kabyle →](kab.md)
