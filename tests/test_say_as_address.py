"""Say-as `address`: the abbreviations of a street address in English and French.

The expected values of the first table are the readings that the issue asks for. The other values apply the
published tables: USPS Publication 28 (July 2006), Appendix B, C1 and C2, for English, and the DGFiP description of
the FANTOIR file, section 2.5, with Fiche 24 of formalitesvalides.fr (AFNOR Z 10-011), for French. The rest of a
text reads as the plain call reads it, so a number reads by the cardinal of its language."""
import logging
import warnings
from dataclasses import replace

import pytest

from text2spoken import NormalizationParams, ParameterNotHonouredWarning, SayAs, UnsupportedParameterError, normalize
from text2spoken.core import language as loader
from text2spoken.lang.en import LANGUAGE as EN
from text2spoken.lang.fr import LANGUAGE as FR
from text2spoken.params import FrozenMap

ADDRESS = SayAs(interpret_as="address")

ISSUE_ROWS = [
    ("221 Baker St.", "en-US", "two hundred twenty-one Baker Street"),
    ("St. James St.", "en-US", "Saint James Street"),
    ("12 St. Paul Ave.", "en-US", "twelve Saint Paul Avenue"),
    ("4 Elm Rd., Apt. 3", "en-US", "four Elm Road, Apartment three"),
    ("123 N. Main St", "en-US", "one hundred twenty-three North Main Street"),
    ("12 av. Foch", "fr-FR", "douze avenue Foch"),
    pytest.param("2 ch. des Écoles", "fr-FR", "deux chemin des Écoles", marks=pytest.mark.xfail(
        strict=True, reason="issue #1054: neither FANTOIR section 2.5 nor Fiche 24 lists `ch.`, so no source reads it as chemin")),
    ("8 pl. de la Mairie", "fr-FR", "huit place de la Mairie"),
]


@pytest.mark.parametrize("text,tag,expected", ISSUE_ROWS)
def test_the_rows_of_the_issue(text, tag, expected):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert normalize(text, tag, say_as=ADDRESS) == expected


POSITIONS = [
    # "St" closes a street name: Street
    ("221 Baker St., London", "en-US", "two hundred twenty-one Baker Street, London"),
    ("12 Elm St Apt 3", "en-US", "twelve Elm Street Apartment three"),
    ("12 Elm St. #4", "en-US", "twelve Elm Street number four"),
    # "St" opens a name: Saint
    ("Port St. Lucie", "en-US", "Port Saint Lucie"),
    ("Springfield, St. Louis", "en-US", "Springfield, Saint Louis"),
    # no name before or after: stays
    ("12 St Apt 3", "en-US", "twelve St Apartment three"),
    ("St. james", "en-US", "St. james"),
    # "Dr" is a drive at the end of a street name and the plain Doctor elsewhere
    ("12 Elm Dr.", "en-US", "twelve Elm Drive"),
    ("Dr. Smith, 12 Elm Dr.", "en-US", "Doctor Smith, twelve Elm Drive"),
    # a suffix that does not close the street part reads as the plain call reads it
    ("Elm Rd. and Oak Ave.", "en-US", "Elm Road and Oak Avenue"),
    ("Meet at 5 Elm Dr. tomorrow", "en-GB", "Meet at five Elm Drive tomorrow"),
    # state codes in capitals
    ("12 Main CT 62704", "en-US", "twelve Main CT sixty-two thousand seven hundred four"),
    ("12 Main CT, Springfield", "en-US", "twelve Main Court, Springfield"),
    ("5 Main CT", "en-US", "five Main Court"),
    ("5 Main Ct.", "en-US", "five Main Court"),
    ("Hartford, CT", "en-US", "Hartford, CT"),
    ("Gainesville, FL 32601", "en-US", "Gainesville, FL thirty-two thousand six hundred one"),
    ("4 Elm Rd., Fl 3", "en-US", "four Elm Road, Floor three"),
    # a single letter
    ("123 N. Main St", "en-GB", "one hundred and twenty-three North Main Street"),
    ("12 E St", "en-US", "twelve E Street"),
    ("12 E Main St", "en-US", "twelve East Main Street"),
    ("E. Main St", "en-US", "East Main Street"),
    ("123 NE Main St", "en-US", "one hundred twenty-three Northeast Main Street"),
    ("12 N Main", "en-US", "twelve N Main"),
    # case and full stop
    ("221 baker st", "en-US", "two hundred twenty-one baker Street"),
    ("221 BAKER ST.", "en-US", "two hundred twenty-one BAKER Street"),
    ("12 Main Blvd.", "en-US", "twelve Main Boulevard"),
    ("12 Main BLVD", "en-US", "twelve Main Boulevard"),
    # a form that two primary names share, a whole word and a plural stay
    ("9 Pony Express", "en-US", "nine Pony Express"),
    ("9 Pony Tracks", "en-US", "nine Pony Tracks"),
    ("9 Oak Mdw", "en-US", "nine Oak Mdw"),
    ("9 Oak Pkwy", "en-US", "nine Oak Parkway"),
    # several lines
    ("221 Baker St.\n12 Elm Ave.", "en-US", "two hundred twenty-one Baker Street\ntwelve Elm Avenue"),
    # city, state and ZIP code read as the plain call reads them
    ("221 Baker St., Springfield, IL 62704", "en-US",
     "two hundred twenty-one Baker Street, Springfield, IL sixty-two thousand seven hundred four"),
    # French: the type of street comes before the name
    ("12 AV. FOCH", "fr-FR", "douze avenue FOCH"),
    ("Av. Foch", "fr-FR", "Avenue Foch"),
    ("12 av. Foch", "fr-CA", "douze avenue Foch"),
    ("12 av. Foch", "fr-CH", "douze avenue Foch"),
    ("voir av. Foch", "fr-FR", "voir av. Foch"),
    ("12 avenue Foch", "fr-FR", "douze avenue Foch"),
    ("12 bd Voltaire", "fr-FR", "douze boulevard Voltaire"),
    ("12 St-Paul", "fr-FR", "douze Saint-Paul"),
    ("3 prom. des Anglais", "fr-FR", "trois promenade des Anglais"),
    ("3 PRO des Anglais", "fr-FR", "trois promenade des Anglais"),
    ("5 imp. des Lilas", "fr-FR", "cinq impasse des Lilas"),
    ("12 r. Foch", "fr-FR", "douze r. Foch"),
    ("12 ter av. Foch", "fr-FR", "douze ter av. Foch"),
    ("av.", "fr-FR", "av."),
    ("12 av. Foch, 75008 Paris", "fr-FR", "douze avenue Foch, soixante-quinze mille huit Paris"),
]


@pytest.mark.parametrize("text,tag,expected", POSITIONS, ids=[f"{tag}-{text!r}" for text, tag, _ in POSITIONS])
def test_each_position_rule(text, tag, expected):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert normalize(text, tag, say_as=ADDRESS) == expected


def test_an_address_with_no_abbreviation_reads_as_the_plain_call_reads_it(caplog):
    with caplog.at_level(logging.WARNING, logger="text2spoken"):
        assert normalize("12 Main Street", "en-US", NormalizationParams(strict=True), say_as=ADDRESS) \
            == "twelve Main Street"
    assert caplog.records == []


@pytest.mark.parametrize("tag,text", [("de-DE", "12 Main St."), ("es-ES", "12 av. Foch"), ("it-IT", "12 v. Roma")])
def test_a_language_with_no_table_reads_as_no_say_as_and_warns(tag, text):
    with pytest.warns(ParameterNotHonouredWarning, match="address"):
        assert normalize(text, tag, say_as=ADDRESS) == normalize(text, tag)
    with pytest.raises(UnsupportedParameterError, match="address"):
        normalize(text, tag, NormalizationParams(strict=True), say_as=ADDRESS)


PLAIN = [
    ("221 Baker St.", "en-US", "two hundred twenty-one Baker Street."),
    ("St. James St.", "en-US", "Saint James Street."),
    ("12 St. Paul Ave.", "en-US", "twelve Saint Paul Avenue."),
    ("4 Elm Rd., Apt. 3", "en-US", "four Elm Road, Apt. three"),
    ("123 N. Main St", "en-US", "one hundred twenty-three North Main Street"),
    ("12 av. Foch", "fr-FR", "douze av. Foch"),
    ("2 ch. des Écoles", "fr-FR", "deux ch. des Écoles"),
    ("8 pl. de la Mairie", "fr-FR", "huit pl. de la Mairie"),
    ("221 Baker St., Springfield, IL 62704", "en-US",
     "two hundred twenty-one Baker Street, Springfield, IL sixty-two thousand seven hundred four"),
    ("Port St. Lucie", "en-US", "Port Saint Lucie"),
    ("12 E St", "en-US", "twelve E Street"),
    ("Hartford CT 06103", "en-US", "Hartford CT 06103"),
    ("12 bd Voltaire, 75008 Paris", "fr-FR", "douze boulevard Voltaire, soixante-quinze mille huit Paris"),
    ("Dr. Smith, 12 Elm Dr.", "en-GB", "Doctor Smith, twelve Elm Drive."),
    ("Meet at 5 Elm Dr. tomorrow", "en-GB", "Meet at five Elm Drive tomorrow"),
    ("12 St-Paul", "fr-FR", "douze Saint-Paul"),
    ("Apt. 3 and Ste. 4", "en-US", "Apt. three and Ste. four"),
    ("12 AV. FOCH", "fr-FR", "douze AV. FOCH"),
    ("Rue de la Paix, 75002 Paris", "fr-FR", "Rue de la Paix, soixante-quinze mille deux Paris"),
    ("12 N Main", "en-US", "twelve N Main"),
]
"""Plain calls. In English the call with no say-as reads the types of street, the directions and the saints of
everyday text (`Street`); the units and the state codes, and all of French, read as written."""


@pytest.mark.parametrize("text,tag,expected", PLAIN, ids=[f"{tag}-{text!r}" for text, tag, _ in PLAIN])
def test_the_plain_call(text, tag, expected):
    assert normalize(text, tag) == expected


def _registered(monkeypatch, spec):
    monkeypatch.setattr(loader, "_registry", lambda: dict.fromkeys((spec.code, *spec.serves), spec))


def _without(spec, table: str, entry: str):
    value = spec.data[table]
    kept = FrozenMap({k: v for k, v in value.items() if k != entry}) if isinstance(value, FrozenMap) \
        else tuple(v for v in value if v != entry)
    return replace(spec, data=FrozenMap({**spec.data, table: kept}))


DROPS = [
    (EN, "address_suffixes", "trl", "12 Elm Trl.", "en-US", "twelve Elm Trl."),
    (EN, "address_directions", "n", "123 N. Main St", "en-US", "one hundred twenty-three N. Main Street"),
    (EN, "address_units", "apt", "4 Elm Rd., Apt. 3", "en-US", "four Elm Road, Apt. three"),
    (EN, "address_saints", "st", "Port St. Lucie", "en-US", "Port St. Lucie"),
    (EN, "address_states", "CT", "12 Main CT 62704", "en-US", "twelve Main Court sixty-two thousand seven hundred four"),
    (FR, "address_suffixes", "av", "12 av. Foch", "fr-FR", "douze av. Foch"),
]
"""Each table of an address: one entry of it dropped changes the reading."""


@pytest.mark.parametrize("spec,table,entry,text,tag,expected", DROPS, ids=[f"{d[0].code}-{d[1]}" for d in DROPS])
def test_dropping_an_entry_changes_the_reading(monkeypatch, spec, table, entry, text, tag, expected):
    _registered(monkeypatch, _without(spec, table, entry))
    assert normalize(text, tag, say_as=ADDRESS) == expected


@pytest.mark.parametrize("text, spoken", [
    ("2 Park Ave S", "two Park Avenue South"),
    ("1600 Pennsylvania Ave NW, Washington, DC 20500",
     "one thousand six hundred Pennsylvania Avenue Northwest, Washington, DC twenty thousand five hundred"),
    ("350 5th Ave", "three hundred fifty fifth Avenue"),
    ("10 N St NW", "ten N Street Northwest"),
    ("5 Main St N Apt 2", "five Main Street North Apartment two"),
    ("123 Avenue E", "one hundred twenty-three Avenue E"),
    ("12 St", "twelve St"),
])
def test_a_direction_after_the_suffix_and_a_numbered_street(text, spoken):
    assert normalize(text, "en-US", say_as=SayAs(interpret_as="address")) == spoken
