"""The licence metadata of the built wheel lists every licence that a data folder in the wheel names.

The test builds the wheel from a copy of the source tree. Each LICENSE file under text2spoken/data/ names the licence
of its folder. The wheel must hold that file, License-Expression must list that licence, and License-File must list that
file.
A data folder that holds a file of more than 200 kB must have a LICENSE file.
"""
import re
import shutil
import subprocess
import sys
import zipfile
from email.parser import Parser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = "text2spoken/data/"
LARGE = 200_000
# The text by which a licence file names a licence, and the SPDX identifier of that licence. CC BY-SA must not
# also match CC BY, so the CC BY pattern refuses a following "-SA" or "-NC". A licence that no shipped data uses has a
# pattern too, because a file that names a known licence for one table can name another licence for the next table.
LICENCE_NAMES = {
    r"Apache License,? (Version )?2\.0|\bApache-2\.0\b": "Apache-2.0",
    r"\bMIT License\b": "MIT",
    r"UNICODE LICENSE V3|\bUnicode-3\.0\b": "Unicode-3.0",
    r"\bCC BY-SA 4\.0\b|\bCC-BY-SA-4\.0\b|Attribution-ShareAlike 4\.0": "CC-BY-SA-4.0",
    r"\bCC[ -]BY(?![ -](SA|NC|ND))[ -]4\.0\b|Attribution 4\.0 International": "CC-BY-4.0",
    r"\bCC[ -]BY-SA[ -][123]\.\d|Attribution-Share ?Alike [123]\.\d": "LicenseRef-CC-BY-SA-before-4.0",
    r"\bCC[ -]BY[ -][123]\.\d|\bAttribution [123]\.\d": "LicenseRef-CC-BY-before-4.0",
    r"\bCC[ -]BY-NC\b|NonCommercial": "LicenseRef-NonCommercial",
    r"\bCC[ -]BY-(NC-)?ND\b|NoDeriv": "LicenseRef-NoDerivatives",
    r"\bODbL\b|Open Database License": "ODbL-1.0",
    r"GNU (Lesser |Affero |Library )?General Public License|\b[AL]?GPL\b": "LicenseRef-GPL-family",
}


def licences_named(text):
    text = " ".join(text.split())
    return {spdx for pattern, spdx in LICENCE_NAMES.items() if re.search(pattern, text, re.IGNORECASE)}


def expression_ids(expression):
    return set(re.findall(r"[A-Za-z0-9.+-]+", expression)) - {"AND", "OR", "WITH"}


@pytest.fixture(scope="module")
def wheel(tmp_path_factory):
    source = tmp_path_factory.mktemp("source")
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy(ROOT / name, source / name)
    shutil.copytree(ROOT / "text2spoken", source / "text2spoken",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    out = tmp_path_factory.mktemp("wheel")
    build = subprocess.run(
        [sys.executable, "-c",
         "import sys; from setuptools import build_meta; print(build_meta.build_wheel(sys.argv[1]))", str(out)],
        cwd=source, capture_output=True, text=True)
    assert build.returncode == 0, build.stderr
    return zipfile.ZipFile(out / build.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def metadata(wheel):
    name = next(n for n in wheel.namelist() if n.endswith(".dist-info/METADATA"))
    return Parser().parsestr(wheel.read(name).decode())


def _data_licences(wheel):
    return [n for n in wheel.namelist() if n.startswith(DATA) and n.rsplit("/", 1)[-1].startswith("LICENSE")]


def test_the_patterns_tell_the_licences_apart():
    assert licences_named("Licence: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).") \
        == {"CC-BY-SA-4.0"}
    assert licences_named("under the CC BY 4.0 licence") == {"CC-BY-4.0"}
    assert licences_named("UNICODE LICENSE V3") == {"Unicode-3.0"}
    assert licences_named("under CC BY-NC-ND 4.0") == {"LicenseRef-NonCommercial", "LicenseRef-NoDerivatives"}
    assert expression_ids("Apache-2.0 AND CC-BY-SA-4.0 AND Unicode-3.0") \
        == {"Apache-2.0", "CC-BY-SA-4.0", "Unicode-3.0"}


@pytest.mark.parametrize("second, spdx", [
    ("CC BY-SA 3.0", "LicenseRef-CC-BY-SA-before-4.0"),
    ("CC-BY-SA-2.5", "LicenseRef-CC-BY-SA-before-4.0"),
    ("Creative Commons Attribution-ShareAlike 3.0 Unported", "LicenseRef-CC-BY-SA-before-4.0"),
    ("CC BY 3.0", "LicenseRef-CC-BY-before-4.0"),
    ("Creative Commons Attribution 2.0 Generic", "LicenseRef-CC-BY-before-4.0"),
    ("CC BY-ND 4.0", "LicenseRef-NoDerivatives"),
    ("Creative Commons Attribution-NoDerivatives 4.0 International", "LicenseRef-NoDerivatives"),
    ("ODbL 1.0", "ODbL-1.0"),
    ("Open Data Commons Open\nDatabase License", "ODbL-1.0"),
])
def test_a_second_licence_in_a_file_is_found_beside_the_first(second, spdx):
    text = f"one.json\n\nLicence: CC BY-SA 4.0.\n\ntwo.json\n\nLicence: {second}.\n"
    assert licences_named(text) == {"CC-BY-SA-4.0", spdx}


def test_the_wheel_has_each_data_licence_file_of_the_source(wheel):
    source = {p.relative_to(ROOT).as_posix() for p in (ROOT / DATA).rglob("LICENSE*")}
    assert {f"{DATA}wiktionary/LICENSE", f"{DATA}cldr/LICENSE"} <= source
    assert source - set(_data_licences(wheel)) == set()


def test_the_expression_lists_each_licence_that_a_data_folder_names(wheel, metadata):
    expression = metadata["License-Expression"]
    assert expression, "the wheel has no License-Expression"
    listed = expression_ids(expression)
    missing = {}
    for name in _data_licences(wheel):
        named = licences_named(wheel.read(name).decode("utf-8", "ignore"))
        assert named, f"{name} names no licence that the test knows"
        if named - listed:
            missing[name] = sorted(named - listed)
    assert missing == {}


def test_license_file_lists_each_data_licence_file(wheel, metadata):
    license_files = set(metadata.get_all("License-File") or [])
    assert {n for n in _data_licences(wheel)} <= license_files
    assert not [c for c in metadata.get_all("Classifier") or [] if c.startswith("License ::")]


def test_each_folder_with_a_large_data_file_has_a_licence_file(wheel):
    licensed = {n.rsplit("/", 1)[0] for n in _data_licences(wheel)}
    large = {i.filename.rsplit("/", 1)[0] for i in wheel.infolist()
             if i.filename.startswith(DATA) and i.file_size > LARGE}
    assert large
    assert large - licensed == set()
