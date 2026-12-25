"""`punctuation="spoken"`: a mark that no other reading claims reads as the words that a speaker dictates for it.

The table is the `punctuation_names` data of the language, with the `punctuation_names` param of the call over it.
`render` reads a mark only in the text between spans, so a number, a date, an abbreviation or an address keeps the
reading that its recognizer gives."""
from bisect import bisect_left

from text2spoken.core.language import Request, lexicon_entries, resolve
from text2spoken.core.pipeline import analyze
from text2spoken.core.units import units_at
from text2spoken.errors import UnsupportedParameterError, require_type
from text2spoken.params import FrozenMap, NormalizationParams, freeze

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


def _table(data, lang: str, names: dict) -> dict[str, str]:
    """The `punctuation_names` of the language, with the mark-to-words map `names` over it."""
    if "punctuation_names" not in data:
        raise UnsupportedParameterError(f"{lang!r} has no punctuation_names table")
    return {**data["punctuation_names"], **names}


def punct2words(text: str, lang: str, names: dict[str, str] | None = None) -> str:
    """The text with each mark that `punctuation="spoken"` reads as its words. Everything else stays as written.
    `names` maps a mark to its words and replaces the entries of the table of the language."""
    require_type(text, "text", str)
    require_type(lang, "lang", str)
    names = {} if names is None else names
    require_type(names, "names", dict)
    params = NormalizationParams(punctuation="spoken", punctuation_names=freeze({lang: names}))
    analysis = analyze(text, lang, params)
    _table(analysis.request.data, lang, names)
    marks = punctuation_regions(text, analysis.spans, analysis.blocks, analysis.request)
    out = []
    position = 0
    for span in analysis.spans:
        out.append(spoken_gap(text, position, span.start, marks))
        out.append(text[span.start:span.end])
        trail = sentence_trail(text, span, analysis.request)
        if trail != span.trail:
            out.append(trail[len(span.trail) - 1:])
        position = span.end
    out.append(spoken_gap(text, position, len(text), marks))
    return "".join(out)


def _kind(mark: str | None) -> str:
    if mark is None:
        return "text"
    if mark in ".,;:)?!…" or mark == "...":
        return "close"
    return {"(": "open", "\n": "break", "/": "slash"}.get(mark, "dash" if mark in DASHES else "text")


def _gap(before: str, after: str, written: str) -> str:
    """The text between two items of the kinds `before` and `after`, as written text spaces them."""
    if "break" in (before, after) or after == "close" or before == "open":
        return ""
    if "dash" in (before, after) or after == "open" or before == "close":
        return "".join(char for char in written if char in "\r\n") or " "
    return written


def _runs(text: str) -> list[tuple[int, int]]:
    """The (start, end) of each run of characters that holds no space."""
    runs = []
    start = None
    for at, char in enumerate(text):
        if char.isspace():
            if start is not None:
                runs.append((start, at))
                start = None
        elif start is None:
            start = at
    if start is not None:
        runs.append((start, len(text)))
    return runs


def words2punct(text: str, lang: str, names: dict[str, str] | None = None) -> str:
    """The text with each word of `punctuation_names` as its mark, spaced as written text is. A word is a run of
    characters between spaces, matched with no regard for case, and the longest name first. A `virgola` inside a
    number, as in `tre virgola cinque`, stays. `names` is as in `punct2words`."""
    require_type(text, "text", str)
    require_type(lang, "lang", str)
    names = {} if names is None else names
    require_type(names, "names", dict)
    import numtag

    table = _table(resolve(lang, NormalizationParams()).data, lang, names)
    marks: dict[tuple[str, ...], str] = {}
    for mark, words in table.items():
        marks.setdefault(tuple(words.casefold().split()), mark)
    longest = max(map(len, marks))
    runs = _runs(text)
    mentions = None
    items: list[tuple[int, int, str | None]] = []
    at = 0
    while at < len(runs):
        found = None
        for size in range(min(longest, len(runs) - at), 0, -1):
            group = runs[at:at + size]
            mark = marks.get(tuple(text[low:high].casefold() for low, high in group))
            if mark and not any("\n" in text[a[1]:b[0]] for a, b in zip(group, group[1:])):
                if mentions is None:
                    mentions = [mention.char_span for mention in numtag.tag_numbers(text, lang)]
                if not any(low <= group[0][0] and group[-1][1] <= high for low, high in mentions):
                    found = size, mark
                    break
        size, mark = found or (1, None)
        items.append((runs[at][0], runs[at + size - 1][1], mark))
        at += size
    kinds = [_kind(mark) for _, _, mark in items]
    out = [text[:items[0][0]]] if items else []
    for n, (start, end, mark) in enumerate(items):
        if n:
            joined = kinds[n] == "slash" and kinds[n - 1] == "text" and n + 1 < len(kinds) and kinds[n + 1] == "text"
            after_slash = kinds[n - 1] == "slash" and kinds[n] == "text" and n > 1 and kinds[n - 2] == "text"
            out.append("" if joined or after_slash else _gap(kinds[n - 1], kinds[n], text[items[n - 1][1]:start]))
        out.append(mark or text[start:end])
    return "".join(out) + (text[items[-1][1]:] if items else text)
