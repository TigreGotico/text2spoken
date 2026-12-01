"""Japanese: ja-JP.

The file reads what the core reads for a language with no file (design section 6.1), and it reads the decimal mark
as 点.

The number words come from the CLDR RBNF rule set `spellout-cardinal` of `ja` (unicode-rbnf 2.5.0, `ja.xml`): "0:
〇;", "1: 一;", "100: 百[→→];", "1000: 千[→→];", "10000: ←←万[→→];", and the minus rule "-x: マイナス→→;". The decimal
and group marks are the full stop and the comma, the CLDR number symbols of `ja`.

The decimal mark reads 点. The English Wiktionary, "小数点", Japanese, Usage notes: "A decimal point itself is
pronounced as てん (ten, literally “dot”). For example, 9.58 is pronounced as きゅうてんごーはち (kyū ten gō hachi,
literally “nine point five eight”) and 19.19 is pronounced as じゅうきゅうてんいちきゅう (jū-kyū ten ichi kyū,
literally “ten-nine point one nine”)." Its Etymology: "From 小数(しょうすう) (shōsū, “decimal”) + 点(てん) (ten, “point,
dot”)." The CLDR rule set `spellout-cardinal-financial` of `ja` writes the same word, "x.x: ←←点→→→;". The rule set
`spellout-cardinal` writes the mark as ・ ("x.x: ←←・→→→;"), a sign with no reading, so the speller writes 点 in its
place. The digits after the mark read one by one, as the rule `→→→` writes them: 3.14 reads 三点一四.

Japanese writes a number next to the word after it, with no space, as in 3個, 2024年 and 3.5キロ. Each recognizer of
this file reads the text with every kanji and kana as a space (`ja_view`), so such a number reads in kanji numerals
and the word after it stays as written. The English Wikipedia, "Japanese numerals" (revision 1380227850): "the
Chinese numerals are more common in vertical writing", and of a number before a counter: "Counters and ordinal
numbers are typically written in Arabic numbers, such as [...] 3人 [...], 7月 [...], 20歳 [...] etc., although 三人,
七月 and 二十歳 are also acceptable to write (albeit less common)."

The file writes no kana. The Japanese phonemizer of the speech stack, pyopenjtalk-plus (0.4.1.post10), reads a kanji
numeral with the sound of the word after it: 三本 サンボン, 三月一日 サンガツツイタチ, 三月二十日 サンガツハツカ, 二十歳
ハタチ. It reads some numbers as other words: 八百 as ヤオ, 九十九 as ツクモ and 千歳 as チトセ.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace

from text2spoken.core.language import LanguageSpec, Request, Variety
from text2spoken.core.recognizers import (LEXICON, RBNF_CARDINAL, RBNF_DECIMAL, SHARED, DateNumeric, OrdinalStop,
                                          Written, speak_cldr_date, speak_lexicon, speak_rbnf_cardinal,
                                          speak_rbnf_decimal, written_shapes)
from text2spoken.core.spans import FIELDS, Features, Recognizer, Span
from text2spoken.core.spellers import RbnfSpeller
from text2spoken.core.tokens import Token, is_digit
from text2spoken.params import OPTIONS, Form, freeze

DATA = freeze({
    **written_shapes(),
    "number_marks": {"Latn": [{"decimal": ".", "group": ","}]},
    "sign_words": {"-": "マイナス"},
    "leads": {},
})


class JaSpeller(RbnfSpeller):
    """`spellout-cardinal` of `ja`, with 点 for the mark ・ of its `x.x` rule."""

    def _decimal(self, integer: str, fraction: str, request: Request, sign: int) -> str:
        return super()._decimal(integer, fraction, request, sign).replace("・", "点")


SPELLER = JaSpeller(cardinal={Features(): "spellout-cardinal"}, ordinal={Features(): "spellout-ordinal"},
                    decimal="spellout-cardinal")

KEPT_FIELDS = freeze(dict.fromkeys(FIELDS[Form.CARDINAL], ""))


KANA_KANJI = ("CJK UNIFIED IDEOGRAPH", "CJK COMPATIBILITY IDEOGRAPH", "IDEOGRAPHIC ITERATION MARK", "HIRAGANA",
              "KATAKANA", "HALFWIDTH KATAKANA")
"""The starts of the Unicode names of a kanji or a kana, with 々 and ー (KATAKANA-HIRAGANA PROLONGED SOUND MARK)."""


def ja_view(text: str, memo: dict) -> str:
    """The text with each kanji and kana as a space. The length and every offset stay the same. `memo`, the memo of
    the request, keeps the view for the rest of the call."""
    key = ("ja view", text)
    if key not in memo:
        memo[key] = "".join(" " if unicodedata.name(char, "").startswith(KANA_KANJI) or char == "ー" else char
                            for char in text)
    return memo[key]


@dataclass(frozen=True)
class JaView:
    """A recognizer that reads `ja_view` of the text. A span of a number that a single kanji or kana joins to another
    number, as 年 in 2025年3月, holds that character, so that the core does not hold the two numbers as one run."""
    shape: Recognizer

    @property
    def name(self) -> str:
        return self.shape.name

    @property
    def form(self) -> Form:
        return self.shape.form

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        view = ja_view(text, request.memo)
        for span in self.shape.find(view, tokens, request):
            end = span.end
            if not span.keep and view[end:end + 1] == " " != text[end] and is_digit(text[end + 1:end + 2]):
                suffix = span.fields["suffix"] + text[end]
                span = replace(span, end=end + 1, fields=freeze({**span.fields, "suffix": suffix}))
            yield span


class Kept(Written):
    """`Written` with cardinal spans: the language file contract (design section 5.2) asks that each span has the
    form of its recognizer."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in self.shape.find(text, tokens, request):
            yield replace(span, form=Form.CARDINAL, fields=KEPT_FIELDS, recognizer=self.name, keep=True)


KEPT = (SHARED["money"], SHARED["percent"], SHARED["measure"], SHARED["fraction"], OrdinalStop(bare_stop=False))


class JaDate(DateNumeric):
    """A numeric date with the year first, read in the CLDR long date pattern. A span after a letter, a slash or a
    full stop, or before a slash or a full stop and a letter or digit, is part of a version or a path, as in
    `v2025.3.4` and `example.com/2025/3/4`, and stays as written."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            before = text[span.start - 1:span.start]
            after = text[span.end:span.end + 2]
            if span.fields["written_order"] != "YMD" or before in ("/", ".") or before.isascii() and before.isalpha():
                continue
            if len(after) == 2 and after[0] in "/." and after[1].isascii() and after[1].isalnum():
                continue
            yield span


# `ja` has the RBNF rule set `digits-ordinal`, so a number with a full stop after it is no ordinal.
LANGUAGE = LanguageSpec(
    code="ja",
    serves=(),
    cldr_aliases=(),
    varieties=(Variety("ja-JP"),),
    data=DATA,
    recognizers=(LEXICON, *(JaView(Kept(shape)) for shape in KEPT), JaView(JaDate()), JaView(RBNF_CARDINAL),
                 JaView(RBNF_DECIMAL)),
    # chronologia.spoken takes over the ja-JP date when it writes ja (CHRONOLOGIA_TAGS in core/parsers.py).
    verbalizers={Form.LEXICON: speak_lexicon, Form.CARDINAL: speak_rbnf_cardinal, Form.DECIMAL: speak_rbnf_decimal,
                 Form.DATE: speak_cldr_date},
    writers=("unicode-rbnf",),
    spellers={Form.CARDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.ORDINAL: SPELLER},
    genders=frozenset(),
    default_gender=None,
    animacies=frozenset(),
    noun_classes=frozenset(),
    numeral_systems=frozenset(),
    context_words=False,
    options={},
    not_applicable=frozenset(OPTIONS),
)
