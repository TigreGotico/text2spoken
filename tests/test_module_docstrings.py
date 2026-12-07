"""A language module keeps its rules and sources on its page in docs/languages, not in its docstring."""
import ast
from pathlib import Path

MAX_LINES = 20
LANG_DIR = Path(__file__).resolve().parent.parent / "text2spoken" / "lang"

# Modules still over the limit. Each page move removes one entry.
OVER_LIMIT = {
    "_pt_electronic", "ar", "bn", "ca", "da", "de", "el", "en", "es", "eu", "fr", "gl", "it", "ja",
    "ko", "nl", "tdt", "zh",
}


def docstring_lines(path):
    doc = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8")), clean=False)
    return len(doc.splitlines()) if doc else 0


def test_module_docstrings_stay_short():
    long_ones = {p.stem for p in LANG_DIR.glob("*.py") if docstring_lines(p) > MAX_LINES}
    assert long_ones == OVER_LIMIT, (
        f"over the limit and not listed: {sorted(long_ones - OVER_LIMIT)}; "
        f"listed and now short: {sorted(OVER_LIMIT - long_ones)}"
    )
