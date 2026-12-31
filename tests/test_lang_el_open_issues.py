"""Greek: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Ήταν 3 από τις 10 γυναίκες.', 'el-GR', {}, 'Ήταν τρεις από τις δέκα γυναίκες.', id='156-walk-2',
                 marks=known('156', 'the walk stops before the noun and the number reads the neuter')),
    pytest.param('Περιλαμβάνει 4 υπομονάδες ΜΕΘ.', 'el-GR', {}, 'Περιλαμβάνει τέσσερις υπομονάδες ΜΕΘ.', id='156-walk-7',
                 marks=known('156', 'the walk stops before the noun and the number reads the neuter')),
    pytest.param('Είδα 200 φοιτητές.', 'el-GR', {}, 'Είδα διακόσιους φοιτητές.', id='160-object-plural',
                 marks=known('160', 'a masculine plural object reads the number in the nominative')),
    pytest.param('1 ΓΥΝΑΙΚΑ', 'el-GR', {}, 'μία ΓΥΝΑΙΚΑ', id='377-accentless-1',
                 marks=known('377', 'a noun in capitals or with no accent gives its number the wrong gender')),
    pytest.param('ΗΡΘΑΝ 1 ΑΝΤΡΑΣ ΚΑΙ 1 ΓΥΝΑΙΚΑ', 'el-GR', {}, 'ΗΡΘΑΝ ένας ΑΝΤΡΑΣ ΚΑΙ μία ΓΥΝΑΙΚΑ', id='377-accentless-2',
                 marks=known('377', 'a noun in capitals or with no accent gives its number the wrong gender')),
    pytest.param('ΕΙΔΑ 1 ΓΥΝΑΙΚΑ', 'el-GR', {}, 'ΕΙΔΑ μία ΓΥΝΑΙΚΑ', id='377-accentless-3',
                 marks=known('377', 'a noun in capitals or with no accent gives its number the wrong gender')),
    pytest.param('Ηρθε 1 γυναικα', 'el-GR', {}, 'Ηρθε μία γυναικα', id='377-accentless-4',
                 marks=known('377', 'a noun in capitals or with no accent gives its number the wrong gender')),
    pytest.param('με 3 χρόνια εγγύηση', 'el-GR', {}, 'με τρία χρόνια εγγύηση', id='378-chronia',
                 marks=known('378', 'the number takes the gender of the next noun after an adjective-like noun form')),
    pytest.param('Πέρασαν 2½ ώρες.', 'el-GR', {}, 'Πέρασαν δυόμισι ώρες.', id='379-half-sign-1',
                 marks=known('379', 'the sign ½ after a number stays as written')),
    pytest.param('Πέρασαν 2 ½ ώρες.', 'el-GR', {}, 'Πέρασαν δυόμισι ώρες.', id='379-half-sign-2',
                 marks=known('379', 'the sign ½ after a number stays as written')),
    pytest.param('Πέρασαν 6½ ώρες.', 'el-GR', {}, 'Πέρασαν εξίμισι ώρες.', id='379-half-sign-3',
                 marks=known('379', 'the sign ½ after a number stays as written')),
    pytest.param('Πέρασαν 8½ ώρες.', 'el-GR', {}, 'Πέρασαν οκτώμισι ώρες.', id='379-half-sign-4',
                 marks=known('379', 'the sign ½ after a number stays as written')),
    pytest.param('Είναι 1 ½ ώρα.', 'el-GR', {}, 'Είναι μιάμιση ώρα.', id='379-half-sign-5',
                 marks=known('379', 'the sign ½ after a number stays as written')),
    pytest.param('Πέρασαν 1½ ώρα.', 'el-GR', {}, 'Πέρασαν μιάμιση ώρα.', id='379-half-sign-6',
                 marks=known('379', 'the sign ½ after a number stays as written')),
    pytest.param('Ο Νόμος 14/60 της Κυπριακής Δημοκρατίας ισχύει.', 'el-GR', {}, 'Ο Νόμος 14/60 της Κυπριακής Δημοκρατίας ισχύει.', id='381-law-number-1',
                 marks=known('381', 'a law or decision number before a genitive reads as a fraction')),
    pytest.param('Η απόφαση 1/60 του Δημοτικού Συμβουλίου.', 'el-GR', {}, 'Η απόφαση 1/60 του Δημοτικού Συμβουλίου.', id='381-law-number-2',
                 marks=known('381', 'a law or decision number before a genitive reads as a fraction')),
    pytest.param('το Π.Δ. 28/80 του Υπουργείου', 'el-GR', {}, 'το Π.Δ. 28/80 του Υπουργείου', id='381-law-number-3',
                 marks=known('381', 'a law or decision number before a genitive reads as a fraction')),
    pytest.param('Ο αριθμός πρωτοκόλλου 5/70 της Περιφέρειας', 'el-GR', {}, 'Ο αριθμός πρωτοκόλλου 5/70 της Περιφέρειας', id='381-law-number-4',
                 marks=known('381', 'a law or decision number before a genitive reads as a fraction')),
    pytest.param('Η απόφαση 3/8 της Επιτροπής εγκρίθηκε.', 'el-GR', {}, 'Η απόφαση 3/8 της Επιτροπής εγκρίθηκε.', id='381-law-number-5',
                 marks=known('381', 'a law or decision number before a genitive reads as a fraction')),
    pytest.param('το 28/80 Π.Δ.', 'el-GR', {}, 'το 28/80 Π.Δ.', id='381-law-number-6',
                 marks=known('381', 'a law or decision number before a genitive reads as a fraction')),
    pytest.param('3/4 κούπα γάλα', 'el-GR', {}, 'τρία τέταρτα κούπα γάλα', id='452-fraction-1',
                 marks=known('452', 'a fraction before a measure word, after κατά or in a share stays as written')),
    pytest.param('1/3 φλιτζάνι νερό', 'el-GR', {}, 'ένα τρίτο φλιτζάνι νερό', id='452-fraction-2',
                 marks=known('452', 'a fraction before a measure word, after κατά or in a share stays as written')),
    pytest.param('- 1/4 φλ. λευκό ξηρό κρασί', 'el-GR', {}, '- ένα τέταρτο φλ. λευκό ξηρό κρασί', id='452-fraction-3',
                 marks=known('452', 'a fraction before a measure word, after κατά or in a share stays as written')),
    pytest.param('μειώθηκε κατά 1/3', 'el-GR', {}, 'μειώθηκε κατά ένα τρίτο', id='452-fraction-4',
                 marks=known('452', 'a fraction before a measure word, after κατά or in a share stays as written')),
    pytest.param('2/3 από τους ερωτηθέντες', 'el-GR', {}, 'δύο τρίτα από τους ερωτηθέντες', id='452-fraction-5',
                 marks=known('452', 'a fraction before a measure word, after κατά or in a share stays as written')),
    pytest.param('σύνολο των μελών είναι 3/4 και 1/4 αντιστοίχως.', 'el-GR', {}, 'σύνολο των μελών είναι τρία τέταρτα και ένα τέταρτο αντιστοίχως.', id='452-fraction-6',
                 marks=known('452', 'a fraction before a measure word, after κατά or in a share stays as written')),
    pytest.param('Από 2,5 έως 3,5%.', 'el-GR', {}, 'Από δύο κόμμα πέντε έως τρία κόμμα πέντε τοις εκατό.', id='453-decimal-range',
                 marks=known('453', 'in a range of decimals with one percent sign the first decimal stays as written')),
    pytest.param('Το 1/30 του συνόλου.', 'el-GR', {}, 'Το ένα τριακοστό του συνόλου.', id='454-denominator-1',
                 marks=known('454', 'a fraction over 30, 40, 50, 90 or 1000 stays as written')),
    pytest.param('Το 1/40 του συνόλου.', 'el-GR', {}, 'Το ένα τεσσαρακοστό του συνόλου.', id='454-denominator-2',
                 marks=known('454', 'a fraction over 30, 40, 50, 90 or 1000 stays as written')),
    pytest.param('Το 1/50 του συνόλου.', 'el-GR', {}, 'Το ένα πεντηκοστό του συνόλου.', id='454-denominator-3',
                 marks=known('454', 'a fraction over 30, 40, 50, 90 or 1000 stays as written')),
    pytest.param('Το 1/90 του συνόλου.', 'el-GR', {}, 'Το ένα ενενηκοστό του συνόλου.', id='454-denominator-4',
                 marks=known('454', 'a fraction over 30, 40, 50, 90 or 1000 stays as written')),
    pytest.param('Το 1/1000 του συνόλου.', 'el-GR', {}, 'Το ένα χιλιοστό του συνόλου.', id='454-denominator-5',
                 marks=known('454', 'a fraction over 30, 40, 50, 90 or 1000 stays as written')),
]

@pytest.mark.parametrize("text, tag, kw, expected", CASES)
def test_open_issue(text, tag, kw, expected):
    assert normalize(text, tag, **kw) == expected
