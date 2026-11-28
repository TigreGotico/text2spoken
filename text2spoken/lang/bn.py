"""Bengali: bn-BD, the default variety, and bn-IN.

Cardinals come from numtag. Its words agree with the English Wiktionary, "Appendix:Bengali numerals" (oldid
95460450): "২১ একুশ", "৩৪ চৌত্রিশ", "৬৭ সাতষট্টি", "১,০০০ হাজার", "১,০০,০০০ লাখ", "১,০০,০০,০০০ কোটি".
Hanne-Ruth Thompson, *Bengali* (2012), Appendices, p. 373 to 374, gives the same numbers in Roman letters, with the
hundred and the thousand after a number word: "100 zk so" [OCR; read ek so], "200 du $6" [OCR; read du so], "1000
eek hajar" [OCR; read ek hajar], "100.000 zek lakh" [OCR; read ek lakh]. numtag
writes the hundred as one word, after CLDR `common/rbnf/bn.xml`, "100: <<শো[ >>];": 100 reads "একশো". Wiktionary
writes "একশ".

`digit_words` holds the Wiktionary words of 0 to 9, "শূন্য" to "নয়".

A number reads in Latin digits and in Bengali digits (U+09E6 to U+09EF): the tokens read a digit by its Unicode
value. The group mark is the comma, in the Indian grouping of Wiktionary, "১,০০,০০০".

A numeral classifier joins the number, with no space, as in `3টি`: Thompson 2012, section 5.2.4, p. 53: "Classifiers
are attachments. They never occur alone", "singular: ta, ti, knana, khani" [OCR; read khana], and the animate classifier jon. Section
5.2.5, pp. 54 to 56, joins each to numbers: "carta Sari four sarees, hajarta prosn6é a thousand questions, pécista
narikel gach twenty-five coconut trees" (ta), "tinti boi three books, pacti caméc five spoons" (ti), "tinjon nay6k three
actors, dosjan chatr6 ten students", "duijan montri two ministers" (jon), "tar duikhani hat both her hands", "khata
carkhana the four notebooks" (khana, khani). The Bangla Academy, *Adhunik Bangla Abhidhan* (2016), gives the Bengali
script: টি "সংব্যানির্দেশক বাংলা প্রত্যয় (দুটি" [OCR; read সংখ্যানির্দেশক], with "পাখি)" on the next line, and জন
"সংখ্যা নির্দেশ করে এমন (পার্চজন)।" [OCR; read পাঁচজন]. A number with a
word of `classifiers` after it reads the cardinal and the classifier as one word: `3টি` reads তিনটি.

Two joins with দুই are one word of their own, and the table of each classifier gives it. The Bangla Academy headwords
দুটা "১ দুই সংখ্যক।" and দুটি "দুটা"র আদরার্থক রুপ" [OCR; read দুটা'র ... রূপ]; Thompson writes "duti" and "duto". `harmony_classifiers` holds the
two allomorphs of ta, which Thompson, section 5.2.5.1, p. 54, gives only with some numbers: "ta has two allomorphs to
and te which are used, mainly in West Bengal, for vowel harmony. duto two, tinte three, carte four". The Bangla
Academy headwords দুটো "“দুটা'-র কথ্য রুপ।" and চারটে "“চারটা'-র কথ্য রুপ।" [OCR; read রূপ], and its table of clock
times, "/তিন্টা, তিনটে", give their script. 0 with a classifier stays as written, because no source gives the form.
টো and টে after another number stay as written. গুলো and গুলি stay as written after a number: Thompson, section
5.2.5.5, p. 57, adds them "to nouns, possessive and deictic pronouns, quantifiers and other adjectives, but never to
numbers". A cardinal of two or more words, as এক হাজার এক, and a classifier with a case ending after it, as `3টিতে`, stay
as written, because no source gives the joined form.

A year from 1101 to 1999 before সাল or সালে reads in hundreds: the first two digits joined to শো, and the last two
digits, as in `১৮৮০ সালে`, আঠারোশো আশি সালে. Thompson 2012, section 8.2.1, ex. (93), p. 273, gives "atharo-s6 asi sale" [OCR;
read atharo-so asi sale] for "1880 year.Loc", in Roman letters only; the script follows numtag and CLDR. A year that ends in 00 and a year from 2000 read as a cardinal, because
no source gives their form.

numtag reads no Bengali decimal and no minus sign, and the file adds no word that no source gives, so `3.5` and `-5`
stay as written. Money, percentages, measures, numeric dates, fractions and ordinals stay as written, as for a
language with no file (design section 6.1).
"""
from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace

from text2spoken.core.language import LanguageSpec, Request, Variety, drop_affixes
from text2spoken.core.recognizers import (LEXICON, SHARED, Cardinal, OrdinalStop, Written, numbers_in,
                                          speak_cardinal, speak_lexicon, written_shapes)
from text2spoken.core.spans import FIELDS, Features, Span, SpanContext
from text2spoken.core.spellers import NumtagSpeller
from text2spoken.core.tokens import Token, is_bounded
from text2spoken.params import OPTIONS, Form, FrozenMap, freeze

MARKS = [{"decimal": ".", "group": ",", "secondary_grouping": 2}]

DATA = freeze({
    **written_shapes(),
    "number_marks": {"Latn": MARKS, "Beng": MARKS},
    "sign_words": {},
    "digit_words": ["শূন্য", "এক", "দুই", "তিন", "চার", "পাঁচ", "ছয়", "সাত", "আট", "নয়"],
    "leads": {},
    "classifiers": {"টি": {"2": "দুটি"}, "টা": {"2": "দুটা"}, "জন": {}, "খানা": {}, "খানি": {}},
    "harmony_classifiers": {"টো": {"2": "দুটো"}, "টে": {"3": "তিনটে", "4": "চারটে"}},
    "year_words": ["সাল", "সালে"],
    "case_suffixes": ["টি", "টা", "জন", "খানা", "খানি", "টো", "টে"],
})

KEPT_FIELDS = freeze(dict.fromkeys(FIELDS[Form.CARDINAL], ""))


class Kept(Written):
    """`Written` with cardinal spans: the language file contract (design section 5.2) asks that each span has the
    form of its recognizer."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in self.shape.find(text, tokens, request):
            yield replace(span, form=Form.CARDINAL, fields=KEPT_FIELDS, recognizer=self.name, keep=True)


@dataclass(frozen=True)
class Year:
    """A year from 1101 to 1999 before a word of `year_words`, with no last two digits 00."""
    name: str = "year"
    form: Form = Form.YEAR

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        year_words = request.data["year_words"]
        for number in numbers_in(text, request):
            digits = number.integer
            if (number.sign or number.fraction is not None or len(digits) != 4 or number.end - number.start != 4
                    or not "1101" <= digits <= "1999" or digits.endswith("00")
                    or not is_bounded(text, number.start, number.end)):
                continue
            following = text[number.end:].lstrip(" ").split(" ", 1)[0].rstrip("।,.")
            if text[number.end:number.end + 1] == " " and following in year_words:
                yield Span(number.start, number.end, Form.YEAR, FrozenMap({"digits": digits, "suffix": ""}),
                           recognizer=self.name)


class BnSpeller(NumtagSpeller):
    def year(self, digits: str, features: Features, request: Request) -> str:
        """The year in hundreds, as আঠারোশো আশি; a year that `Year` does not find reads as a cardinal."""
        if not "1101" <= digits <= "1999" or digits.endswith("00"):
            return self.cardinal(digits, features, request)
        hundreds = self.cardinal(digits[:2], features, request) + "শো"
        tail = digits[2:].lstrip("0")
        return f"{hundreds} {self.cardinal(tail, features, request)}" if tail else hundreds


SPELLER = BnSpeller({})


def speak_year(span: Span, context: SpanContext) -> str:
    return SPELLER.year(span.fields["digits"], Features(), context.request)


class BnCardinal(Cardinal):
    """The core cardinal, with a numeral classifier joined after it. A classifier with no form for the number
    keeps the number as written."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for span in super().find(text, tokens, request):
            suffix = span.fields["suffix"]
            if suffix and classified(span.fields["digits"], suffix, request) is None:
                yield replace(span, keep=True)
            else:
                yield span


def classified(digits: str, classifier: str, request: Request) -> str | None:
    """The number and the classifier as one word, or None when no source gives the form."""
    data = request.data
    if digits == "0":
        return None
    if classifier in data["harmony_classifiers"]:
        return data["harmony_classifiers"][classifier].get(digits)
    if classifier not in data["classifiers"]:
        return None
    joined = data["classifiers"][classifier].get(digits)
    if joined:
        return joined
    words = request.language.spellers[Form.CARDINAL].cardinal(digits, Features(), request)
    return None if " " in words else words + classifier


def speak_classified(span: Span, context: SpanContext) -> str:
    suffix = span.fields["suffix"]
    return classified(span.fields["digits"], suffix, context.request) if suffix else speak_cardinal(span, context)


LANGUAGE = LanguageSpec(
    code="bn",
    serves=(),
    cldr_aliases=(),
    varieties=(Variety("bn-BD"), Variety("bn-IN")),
    data=DATA,
    recognizers=(LEXICON, *map(Kept, (SHARED["money"], SHARED["percent"], SHARED["measure"], SHARED["date_numeric"],
                                       SHARED["fraction"], OrdinalStop(bare_stop=True))),
                 Year(), BnCardinal()),
    verbalizers={Form.LEXICON: speak_lexicon, Form.CARDINAL: speak_classified, Form.YEAR: speak_year},
    spellers={Form.CARDINAL: SPELLER, Form.YEAR: SPELLER},
    writers=("numtag",),
    attach=drop_affixes,
    genders=frozenset(),
    default_gender=None,
    animacies=frozenset(),
    noun_classes=frozenset(),
    numeral_systems=frozenset(),
    context_words=False,
    options={},
    not_applicable=frozenset(OPTIONS),
)
