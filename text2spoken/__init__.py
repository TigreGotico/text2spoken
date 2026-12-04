"""text2spoken rewrites written forms into the words a speaker says.

`normalize(text, lang, params)` is the one API for a caller, and `unread` lists the runs that it leaves as written. `analyze` and `render` serve a frontend with
tokenizer context, `supports` tells what a language reads, `effective_params` gives the params that apply, and
`distributions` and `revision` name the installed distributions that write the output of a language.
`SayAs` names the form of one run of text, as the SSML `say-as` element does.
"""
from text2spoken.core.language import Support, effective_params, supports
from text2spoken.core.pipeline import analyze, normalize, unread
from text2spoken.core.revision import distributions, revision
from text2spoken.core.punctuation import punct2words, words2punct
from text2spoken.core.say_as import SayAs
from text2spoken.core.spans import Analysis, Features, Span, UnreadRun, render
from text2spoken.core.tokens import Token, Tokenizer, default_tokenizer
from text2spoken.errors import (ArgumentTypeError, DeclinedReading, HintWarning, InvalidHintError,
                                InvalidLanguageTagError, InvalidLexiconError, InvalidParameterError,
                                ParameterNotHonouredWarning, Text2SpokenError, Text2SpokenWarning, TokenizerError,
                                UndefinedGrammaticalGender, UnreadFormError, UnsupportedParameterError)
from text2spoken.params import Animacy, Form, FrozenMap, GrammaticalGender, NormalizationParams

__all__ = [
    "normalize", "analyze", "render", "unread", "supports", "effective_params", "punct2words", "words2punct", "revision",
    "distributions",
    "Form", "GrammaticalGender", "Animacy", "NormalizationParams", "FrozenMap", "Features", "Span", "UnreadRun", "Analysis",
    "SayAs", "Support", "Token", "Tokenizer", "default_tokenizer",
    "Text2SpokenError", "ArgumentTypeError", "InvalidParameterError", "InvalidLanguageTagError", "TokenizerError",
    "InvalidHintError", "UnsupportedParameterError",
    "InvalidLexiconError", "UndefinedGrammaticalGender", "UnreadFormError", "DeclinedReading", "Text2SpokenWarning",
    "ParameterNotHonouredWarning", "HintWarning",
]

