"""`punctuation="spoken"`: a mark that no other reading claims reads as the words that a speaker dictates for it.

The table is the `punctuation_names` data of the language, with the `punctuation_names` param of the call over it.
`render` reads a mark only in the text between spans, so a number, a date, an abbreviation or an address keeps the
reading that its recognizer gives."""
from bisect import bisect_left

from text2spoken.core.language import Request, lexicon_entries
from text2spoken.core.units import units_at
from text2spoken.params import FrozenMap

SPACES = " \t\r"
VOWELS = "aeiouàáâäèéêëìíîïòóôöùúûü"
DASHES = "-–—"
OPENING = "([{\"'«“"
CLOSING = ".,;:!?)]}\"'»”"
Region = tuple[int, int, str]


def _addresses(text: str) -> list[tuple[int, int]]:
    """The runs of an e-mail address or a web address: no mark inside reads, only the marks after the run."""
    runs = []
    for needle in ("@", "://", "www."):
        at = text.find(needle)
        while at != -1:
            start, end = at, at + len(needle)
            while start and not text[start - 1].isspace():
                start -= 1
            while end < len(text) and not text[end].isspace():
                end += 1
            while start < at and text[start] in OPENING:
                start += 1
            while end > at + len(needle) and text[end - 1] in CLOSING:
                end -= 1
            runs.append((start, end))
            at = text.find(needle, end)
    return runs


def _per_unit(text: str, slash: int, request: Request) -> bool:
    """Whether the slash joins two units, as in `km/h`."""
    start = slash
    while start and text[start - 1].isalpha():
        start -= 1
    return any("/" in unit and start + len(unit) > slash for unit in units_at(text, start, request))


def _abbreviation_stop(text: str, start: int, end: int) -> bool:
    """Whether the full stop ends an abbreviation that no table holds: an initial that no line break follows, or
    2 to 4 letters with no vowel, as `cfr.` and `dx.`."""
    first = start
    while first and text[first - 1].isalpha():
        first -= 1
    word = text[first:start]
    if len(word) == 1 and (first == 0 or text[first - 1] in " .("):
        return not text[end:].lstrip(SPACES).startswith("\n")
    return 2 <= len(word) <= 4 and not any(letter in VOWELS for letter in word.lower())


def _is_punctuation(text: str, start: int, end: int, request: Request, after_span: bool) -> bool:
    """Whether the mark at text[start:end] is punctuation here, and no part of a number, a name or a unit."""
    mark = text[start:end]
    before, after = text[start - 1:start], text[end:end + 1]
    if mark == ".":
        return after_span or not (before.isalnum() and after.isalnum() or _abbreviation_stop(text, start, end))
    if mark in ",:":
        return not (before.isdecimal() and after.isdecimal())
    if mark == "/":
        before, after = (text[start - 2:start - 1] if before == " " else before,
                         text[end + 1:end + 2] if after == " " else after)
        return before.isalpha() and after.isalpha() and not _per_unit(text, start, request)
    if mark in DASHES:
        return before == " " and after == " "
    return True


def punctuation_regions(text: str, spans, blocks, request: Request) -> list[Region]:
    """The parts of the text that read as words, each as (start, end, words), in order, with none inside a span or a
    block. A part holds the marks that touch each other and the spaces around them. It is empty with
    `punctuation="written"`."""
    if request.params.punctuation != "spoken" or "punctuation_names" not in request.data:
        return []
    names = {**request.data["punctuation_names"], **lexicon_entries(request.tag, request.params.punctuation_names)}
    keys = sorted(names, key=len, reverse=True)
    firsts = {key[0] for key in keys}
    covered = bytearray(len(text))
    for start, end in (*((span.start, span.end) for span in spans), *blocks, *_addresses(text)):
        covered[start:end] = b"\1" * (end - start)
    first, last = len(text) - len(text.lstrip(SPACES)), len(text.rstrip(SPACES))
    regions: list[list] = []
    break_end = -1
    position = 0
    while position < len(text):
        key = next((k for k in keys if text.startswith(k, position)), None) if text[position] in firsts else None
        end = position + len(key) if key else position + 1
        after_span = any(covered[position - 1:position])
        if key is None or any(covered[position:end]) or not _is_punctuation(text, position, end, request, after_span):
            position = end
            continue
        low, high = position, end
        while low > first and text[low - 1] in SPACES and not covered[low - 1]:
            low -= 1
        while high < last and text[high] in SPACES and not covered[high]:
            high += 1
        if key == "\n" and break_end != -1 and not text[break_end:position].strip(SPACES):
            regions[-1][1] = high
        elif regions and low <= regions[-1][1]:
            regions[-1][1] = high
            regions[-1][2].append(names[key])
        else:
            regions.append([low, high, [names[key]]])
        break_end = end if key == "\n" else -1
        position = end
    return [(low, high, ("" if low <= first else " ") + " ".join(words) + ("" if high >= last else " "))
            for low, high, words in regions]


def spoken_gap(text: str, start: int, end: int, regions: list[Region]) -> str:
    """The text[start:end] of a gap between spans, with the words of the regions in it."""
    if not regions:
        return text[start:end]
    out = []
    cursor = start
    for low, high, spoken in regions[bisect_left(regions, (start,)):]:
        if low >= end:
            break
        out.append(text[cursor:low])
        out.append(spoken)
        cursor = high
    out.append(text[cursor:end])
    return "".join(out)


def sentence_trail(text: str, span, request: Request) -> str:
    """The trail of a span. A trail that ends with a full stop, as `ecc.` gives, reads the stop as a word when a
    sentence ends after the span: at the end of the text, before a line break or before a capital letter."""
    if request.params.punctuation != "spoken" or not span.trail.endswith("."):
        return span.trail
    names = {**request.data["punctuation_names"], **lexicon_entries(request.tag, request.params.punctuation_names)}
    after = text[span.end:]
    rest = after.lstrip(SPACES)
    ends = not rest or rest[0] == "\n" or (len(rest) < len(after) and rest[0].isupper())
    return f"{span.trail[:-1]} {names['.']}" if ends else span.trail
