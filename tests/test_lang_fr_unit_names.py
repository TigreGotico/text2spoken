"""The option `unit_names` of French: the name of a unit in full, the default, or its name in everyday speech."""
import pytest

from text2spoken import NormalizationParams, effective_params, normalize, supports

FULL = NormalizationParams(unit_names="full")

CASES = [
    # (written, everyday, full). Everyday names: Wiktionnaire, "kilo"; Wikipédia, "Kilomètre par heure", "à
    # l'heure" for "un usage courant" and "par heure" for "un usage technique"; Wiktionnaire, "à l'ombre", "trente-cinq degrés";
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
    # OQLF, "Écriture des heures": "8 heures 20" and "1 heure 40", with no "minutes" after an hour.
    ("Il est 9 h 20 min.", "Il est neuf heures vingt.", "Il est neuf heures vingt minutes."),
    ("Il dure 1h30min.", "Il dure une heure trente.", "Il dure une heure trente minutes."),
    ("Il dort 24 h 30 min.", "Il dort vingt-quatre heures trente minutes.", "Il dort vingt-quatre heures trente minutes."),
    ("4 h 2 min 16 s", "quatre heures deux minutes seize secondes", "quatre heures deux minutes seize secondes"),
    ("9 min 20 s", "neuf minutes vingt secondes", "neuf minutes vingt secondes"),
    ("Un mur de 2,05 m.", "Un mur de deux mètres cinq.", "Un mur de deux virgule zéro cinq mètres."),
    ("Une corde de 0,50 m.", "Une corde de cinquante centimètres.", "Une corde de zéro virgule cinquante mètre."),
]


@pytest.mark.parametrize("tag", ["fr-FR", "fr-CA"])
@pytest.mark.parametrize("written,everyday,full", CASES)
def test_unit_names(tag, written, everyday, full):
    assert normalize(written, tag) == full
    assert normalize(written, tag, NormalizationParams(unit_names="everyday")) == everyday
    assert normalize(written, tag, FULL) == full


def test_the_option_is_off_by_default():
    assert supports("fr-FR").options["unit_names"] == frozenset({"everyday", "full"})
    assert effective_params("fr-FR").unit_names == "full"
    assert "unit_names" in supports("it-IT").not_applicable
    with pytest.raises(ValueError):
        NormalizationParams(unit_names="short")
