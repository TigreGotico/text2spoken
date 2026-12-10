"""The leader languages, which come first on docs/coverage.md, in their fixed order."""
LEADER_TAGS = ("pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr")
LEADER_FILES = ("pt", "es", "fr", "it", "de", "nl", "da", "kab", "hi", "bn")
NO_FILE_TAGS = ("mwr",)
LANGUAGE_NAMES = {
    "ar": "Arabic", "bn": "Bengali", "ca": "Catalan", "da": "Danish", "de": "German", "el": "Greek", "en": "English",
    "es": "Spanish", "eu": "Basque", "fr": "French", "gl": "Galician", "hi": "Hindi", "it": "Italian", "ja": "Japanese",
    "kab": "Kabyle", "ko": "Korean", "mwl": "Mirandese", "mwr": "Marwari", "nl": "Dutch", "pt": "Portuguese", "ru": "Russian",
    "tdt": "Tetun Dili", "zh": "Chinese",
}


def leaders_in_order(codes):
    """The codes that a leader tag names, in leader order, then the other codes in code order."""
    led = [tag.split("-")[0] for tag in LEADER_TAGS]
    return list(dict.fromkeys(code for code in led if code in codes)) + sorted(set(codes) - set(led))


def leaders_first(codes, key):
    """Sort codes by key, then move the leader files to the end, so that a bottom-up plot shows them on top."""
    rest = sorted((code for code in codes if code not in LEADER_FILES), key=key)
    return rest + [code for code in reversed(LEADER_FILES) if code in codes]
