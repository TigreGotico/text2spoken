"""`analyze` and `normalize`: the pipeline from text to the spans of a call and to the spoken text."""
from __future__ import annotations

import unicodedata
from dataclasses import replace

from text2spoken.core.emoji import emoji_view
from text2spoken.core.language import default_params, resolve
from text2spoken.core.numbers import declared_marks
from text2spoken.core.say_as import SayAs
from text2spoken.core.spans import LOG, Analysis, UnreadRun, classify, find_unread, render
from text2spoken.core.tokens import (Tokenizer, check_tokens, cut_tokens, default_tokenizer, join_split_words,
                                     protect_blocks)
from text2spoken.errors import ArgumentTypeError, require_type, unread_form
from text2spoken.params import SCRIPT_NAMES, FrozenMap, NormalizationParams


def analyze(text: str, lang: str, params: NormalizationParams | None = None,
            tokenizer: Tokenizer | None = None, *, say_as: SayAs | None = None) -> Analysis:
    """The spans of the text. With `say_as`, the form that it names reads first (design.md#design-17). When no span of
    that form reads, the call gives the analysis with no say-as, and logs a warning, or raises `UnsupportedParameterError`
    in strict mode."""
    require_type(text, "text", str)
    require_type(lang, "lang", str)
    params = default_params(lang) if params is None else params
    require_type(params, "params", NormalizationParams)
    if tokenizer is not None and not callable(tokenizer):
        raise ArgumentTypeError(f"tokenizer must be callable, not {type(tokenizer).__name__}")
    if say_as is not None:
        require_type(say_as, "say_as", SayAs)
    request = resolve(lang, params, say_as)
    raw = (tokenizer or default_tokenizer)(text, request.tag)
    joined = join_split_words(check_tokens(raw, text), text, declared_marks(request.data))
    tokens = cut_tokens(joined, emoji_view(text, request.memo))
    blocks = protect_blocks(text)
    spans = classify(text, tokens, blocks, request)
    if request.say_as is not None and not request.say_as.read_in(spans, request):
        reason = f"the say-as {request.say_as.value!r} finds no reading in {text!r} for {request.tag}"
        if request.params.strict:
            raise unread_form((text,), reason)
        LOG.warning("%s; the text reads as if no say-as were given", reason)
        return analyze(text, lang, params, tokenizer)
    return Analysis(text=text, blocks=blocks, tokens=tokens, spans=spans, request=request)


def normalize(text: str, lang: str, params: NormalizationParams | None = None,
              tokenizer: Tokenizer | None = None, *, say_as: SayAs | None = None) -> str:
    """The spoken text. With `params.script_languages`, each run of a mapped script reads in its language, and the
    rest reads in `lang`."""
    if not isinstance(params, NormalizationParams) or not params.script_languages:
        return render(analyze(text, lang, params, tokenizer, say_as=say_as))
    plain = replace(params, script_languages=FrozenMap())
    return "".join(render(analyze(run, params.script_languages.get(script, lang), plain, tokenizer, say_as=say_as))
                   for script, run in script_runs(text))


def unread(text: str, lang: str, params: NormalizationParams | None = None) -> tuple[UnreadRun, ...]:
    """The runs of the text that `normalize` leaves as written, with their offsets in `text`, in text order: a
    form that no verbalizer reads, and a digit or a form symbol that no form claims. Strict mode raises no error
    and the log gets no warning."""
    if not isinstance(params, NormalizationParams) or not params.script_languages:
        return _unread_in(text, lang, params, 0)
    plain = replace(params, script_languages=FrozenMap())
    runs: list[UnreadRun] = []
    offset = 0
    for script, run in script_runs(text):
        runs += _unread_in(run, params.script_languages.get(script, lang), plain, offset)
        offset += len(run)
    return tuple(runs)


def _unread_in(text: str, lang: str, params: NormalizationParams | None, offset: int) -> tuple[UnreadRun, ...]:
    """The unread runs of one call, moved by `offset`."""
    quiet = replace(params, strict=False) if isinstance(params, NormalizationParams) else params
    return tuple(UnreadRun(run.start + offset, run.end + offset, run.text)
                 for run in find_unread(analyze(text, lang, quiet)))


def _script(char: str) -> str | None:
    """The script of a letter in the table, else None: an ordinal indicator, a micro sign or a length mark joins the
    runs around it as a digit does."""
    return SCRIPT_NAMES.get(unicodedata.name(char, "").split(" ", 1)[0]) if char.isalpha() else None


def script_runs(text: str) -> list[tuple[str | None, str]]:
    """The text cut where the script of its letters changes. A combining mark stays with the letter before it. A
    stretch with no letter of the table, such as a number and its spaces, joins the run of the next letter, as a
    number comes before the noun that it counts ("25 كتاب", "1999 people"). At the end of the text it joins the run
    before it."""
    runs: list[list] = []
    pending = ""
    for char in text:
        script = _script(char)
        if script is None and not pending and runs and unicodedata.category(char).startswith("M"):
            runs[-1][1] += char
        elif script is None:
            pending += char
        elif runs and runs[-1][0] == script:
            runs[-1][1] += pending + char
            pending = ""
        else:
            runs.append([script, pending + char])
            pending = ""
    if pending:
        if runs:
            runs[-1][1] += pending
        else:
            runs.append([None, pending])
    return [(script, run) for script, run in runs]
