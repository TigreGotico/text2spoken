"""The errors and warnings of text2spoken."""
from __future__ import annotations


class Text2SpokenError(ValueError):
    """The base of every text2spoken error."""


class ArgumentTypeError(Text2SpokenError, TypeError):
    """An argument, a param field or a hint of the wrong type."""


class InvalidParameterError(Text2SpokenError):
    """A param value that no language takes, such as `date_order="mdy"`, or a tag that is not BCP 47."""


class TokenizerError(Text2SpokenError):
    """A tokenizer returns no sequence of tokens, or a token does not match the text, is out of order, or overlaps
    another."""


class UnsupportedParameterError(Text2SpokenError):
    """A refusal: an option value, a hint, a gender or a form that the language cannot produce or read.

    `unread` holds the forms that stay as written, and is empty for any other refusal.
    """

    def __init__(self, message: str, unread: tuple[str, ...] = ()):
        self.unread = unread
        super().__init__(message)


class InvalidLexiconError(Text2SpokenError):
    """A lexicon value in which a recognizer claims a span."""


class DeclinedReading(Text2SpokenError):
    """A speller cannot read this number, so the span stays as written (design.md#design-10)."""


def unread_form(unread: tuple[str, ...], reason: str = "") -> UnsupportedParameterError:
    return UnsupportedParameterError(f"unread: {list(unread)}" + (f" ({reason})" if reason else ""), unread)


def require_type(value, name: str, kind: type) -> None:
    if not isinstance(value, kind):
        raise ArgumentTypeError(f"{name} must be {kind.__name__}, not {type(value).__name__}")


class Text2SpokenWarning(UserWarning):
    """The base of every text2spoken warning."""


class ParameterNotHonouredWarning(Text2SpokenWarning):
    """An option value that the language cannot produce; the language default applies."""


class HintWarning(Text2SpokenWarning):
    """A hint key with no span that starts at that offset."""
