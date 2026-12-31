"""Danish readings that the rows of tests/data/da.tsv cannot hold."""
from text2spoken import normalize


def test_one_before_a_common_gender_noun_reads_en():
    """sproget.dk, Den 101. dalmatiner: mængdetal "én/ét"; a common-gender noun takes én."""
    assert normalize("Han har 1 bil.", "da-DK") == "Han har en bil."


def test_a_plus_sign_with_no_word_stays_as_written():
    """The Danish table has no word for "+", so the signed decimal is left unread."""
    assert normalize("Det er +3,5.", "da-DK") == "Det er +3,5."
