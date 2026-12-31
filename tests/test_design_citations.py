"""Each design citation of the code, the rows and the docs resolves to an anchor of docs/design.md, and each anchor
has a citation."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "docs" / "design.md"
NUMBER = r"[0-9]+(?:-[0-9]+)?"
CITATION = re.compile(rf"design\.md#design-({NUMBER})((?:(?:,| and) #design-{NUMBER})*)")
ANCHOR = re.compile(rf'<a id="design-({NUMBER})"></a>')


def sources() -> list[Path]:
    paths = [*(ROOT / "text2spoken").rglob("*.py"), *(ROOT / "tests" / "data").rglob("*.tsv"),
             *(ROOT / "docs").glob("*.md")]
    return [path for path in paths if path != DESIGN]


def cited() -> set[str]:
    found = set()
    for path in sources():
        for first, more in CITATION.findall(path.read_text(encoding="utf-8")):
            found.add(first)
            found.update(re.findall(rf"#design-({NUMBER})", more))
    return found


def anchors() -> set[str]:
    return set(ANCHOR.findall(DESIGN.read_text(encoding="utf-8")))


def test_old_citation_form_is_gone():
    old = [str(path) for path in sources()
           if re.search(r"design,? sections? \d", path.read_text(encoding="utf-8"), re.I)]
    assert old == []


def test_each_citation_has_an_anchor():
    assert cited() - anchors() == set()


def test_each_anchor_is_cited():
    assert anchors() - cited() == set()
