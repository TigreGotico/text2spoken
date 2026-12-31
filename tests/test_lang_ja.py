"""Japanese readings that the rows of tests/data cannot hold."""
import pytest

from text2spoken import normalize


@pytest.mark.parametrize("text", ["example.com/2025/3/4", "x/2025/3/4", "v2025/3/4", "2025/3/4/a", "2025.3.4.b",
                                  "ver.2025.3.4"])
def test_version_or_path_stays_as_written(text):
    """A year-first digit group inside a URL path or a version string is no date (issue #841)."""
    assert normalize(text, "ja") == text


@pytest.mark.parametrize("text, spoken", [("2025/3/4", "二千二十五年三月四日"),
                                          ("会議は2025/3/4です。", "会議は二千二十五年三月四日です。"),
                                          ("2025.3.4。", "二千二十五年三月四日。")])
def test_date_still_reads(text, spoken):
    """CLDR `ja` long date pattern y年M月d日; RBNF `ja` 2025 = 二千二十五."""
    assert normalize(text, "ja") == spoken
