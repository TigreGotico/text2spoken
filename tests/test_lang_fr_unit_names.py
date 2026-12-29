"""The option `unit_names` of French: the everyday name of a unit, the default, or its name in full."""
import pytest

from text2spoken import NormalizationParams, effective_params, normalize, supports

FULL = NormalizationParams(unit_names="full")

CASES = [
    # (written, everyday, full). Everyday names: Wiktionnaire, "kilo"; Grevisse, Le Français correct, § 1107, "à l'heure"
    # for "un usage courant" and "par heure" for "un usage technique"; Wiktionnaire, "à l'ombre", "trente-cinq degrés";
    # OQLF, "Élision avec un", "un mètre soixante-dix". Full names: CLDR 49 fr.
    ("70 kg", "soixante-dix kilos", "soixante-dix kilogrammes"),
    ("80 km/h", "quatre-vingts kilomètres à l'heure", "quatre-vingts kilomètres par heure"),
    ("-5 °C", "moins cinq degrés", "moins cinq degrés Celsius"),
    ("15-25 °C", "quinze à vingt-cinq degrés", "quinze à vingt-cinq degrés Celsius"),
    ("72 °F", "soixante-douze degrés Fahrenheit", "soixante-douze degrés Fahrenheit"),
    ("1,80 m", "un mètre quatre-vingts", "un virgule quatre-vingts mètre"),
    ("1m80", "un mètre quatre-vingts", "un mètre quatre-vingts"),
    ("3 €/kg", "trois euros par kilo", "trois euros par kilogramme"),
    ("1/2 kg", "un demi kilo", "un demi kilogramme"),
]


@pytest.mark.parametrize("tag", ["fr-FR", "fr-CA"])
@pytest.mark.parametrize("written,everyday,full", CASES)
def test_unit_names(tag, written, everyday, full):
    assert normalize(written, tag) == everyday
    assert normalize(written, tag, NormalizationParams(unit_names="everyday")) == everyday
    assert normalize(written, tag, FULL) == full


def test_the_option_belongs_to_french():
    assert supports("fr-FR").options["unit_names"] == frozenset({"everyday", "full"})
    assert effective_params("fr-FR").unit_names == "everyday"
    assert "unit_names" in supports("en-US").not_applicable
    assert "unit_names" in supports("it-IT").not_applicable
    with pytest.raises(ValueError):
        NormalizationParams(unit_names="short")
