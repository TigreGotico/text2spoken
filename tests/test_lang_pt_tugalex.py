"""Portuguese noun gender with and without the `pt` extra. The extra installs tugalex, which lists the gender of
nouns that the tables of `text2spoken/lang/pt.py` do not hold. Each noun below has its gender in Priberam."""
import sys

import pytest

from text2spoken import normalize
from text2spoken.lang import pt

WITH_TUGALEX = [
    # Priberam: "foto", "nome feminino", short for "fotografia".
    ("Vi 2 fotos.", "Vi duas fotos."),
    # Priberam: "ecossistema", "hematoma" and "jesuíta", "nome masculino": the ending -a gives the feminine.
    ("Vi 2 ecossistemas e 2 hematomas.", "Vi dois ecossistemas e dois hematomas."),
    ("Vi 2 jesuítas.", "Vi dois jesuítas."),
    # Priberam: "banana" and "laranja", "nome feminino", the usual sense.
    ("Comprei 2 bananas e 2 laranjas.", "Comprei duas bananas e duas laranjas."),
    # Priberam: "artista", "nome de dois géneros": the lexicon gives no gender, so the ending decides.
    ("Vi 2 artistas.", "Vi duas artistas."),
    # The `noun_gender` table comes before the lexicon, which has "sansão" as a feminine noun.
    ("Vi 2 sansões.", "Vi dois sansões."),
    # The lexicon lists "são", the saint, but a word after `vezes 2` is no noun that the number counts.
    ("2 vezes 2 são 4.", "dois vezes dois são quatro."),
]

WITHOUT_TUGALEX = [
    ("Vi 2 fotos.", "Vi dois fotos."),
    ("Vi 2 ecossistemas e 2 hematomas.", "Vi duas ecossistemas e duas hematomas."),
    ("Vi 2 jesuítas.", "Vi duas jesuítas."),
    ("Comprei 2 bananas e 2 laranjas.", "Comprei duas bananas e duas laranjas."),
    ("Vi 2 artistas.", "Vi duas artistas."),
    ("Vi 2 sansões.", "Vi dois sansões."),
    ("2 vezes 2 são 4.", "dois vezes dois são quatro."),
]


def _forget_lexicon():
    pt._tugalex_noun_gender.cache_clear()
    pt._lexicon_gender.cache_clear()


@pytest.fixture
def installed():
    pytest.importorskip("tugalex")
    _forget_lexicon()
    yield
    _forget_lexicon()


@pytest.fixture
def absent(monkeypatch):
    """`import tugalex` raises ImportError, as in an install without the `pt` extra."""
    monkeypatch.setitem(sys.modules, "tugalex", None)
    _forget_lexicon()
    yield
    _forget_lexicon()


@pytest.mark.parametrize("tag", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("text, spoken", WITH_TUGALEX)
def test_with_tugalex(installed, tag, text, spoken):
    assert normalize(text, tag) == spoken


@pytest.mark.parametrize("tag", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("text, spoken", WITHOUT_TUGALEX)
def test_without_tugalex(absent, tag, text, spoken):
    assert normalize(text, tag) == spoken



@pytest.mark.parametrize("body, error", [("import tugalex_dependency_that_does_not_exist", ModuleNotFoundError),
                                         ("raise ImportError('broken install')", ImportError)])
def test_broken_install_raises(monkeypatch, tmp_path, body, error):
    """Only a missing `tugalex` means "not installed"; a failing import inside it must not hide."""
    (tmp_path / "tugalex").mkdir()
    (tmp_path / "tugalex" / "__init__.py").write_text(body)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "tugalex", raising=False)
    _forget_lexicon()
    with pytest.raises(error):
        pt._tugalex_noun_gender()
    _forget_lexicon()
