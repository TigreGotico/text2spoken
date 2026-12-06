"""Each design citation of the code resolves to an anchor of docs/design.md, and each anchor has a citation."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CITATION = re.compile(r"design\.md#design-([0-9]+(?:-[0-9]+)?)((?:, #design-[0-9]+(?:-[0-9]+)?)*)")
ANCHOR = re.compile(r'<a id="design-([0-9]+(?:-[0-9]+)?)"></a>')


def cited() -> set[str]:
    found = set()
    for path in (ROOT / "text2spoken").rglob("*.py"):
        for first, more in CITATION.findall(path.read_text(encoding="utf-8")):
            found.add(first)
            found.update(re.findall(r"#design-([0-9]+(?:-[0-9]+)?)", more))
    return found


def test_old_citation_form_is_gone():
    old = [str(p) for p in (ROOT / "text2spoken").rglob("*.py")
           if re.search(r"design sections? \d", p.read_text(encoding="utf-8"), re.I)]
    assert old == []


def test_each_citation_has_an_anchor():
    anchors = set(ANCHOR.findall((ROOT / "docs" / "design.md").read_text(encoding="utf-8")))
    assert cited() - anchors == set()


def test_each_anchor_is_cited():
    anchors = set(ANCHOR.findall((ROOT / "docs" / "design.md").read_text(encoding="utf-8")))
    assert anchors - cited() == set()
