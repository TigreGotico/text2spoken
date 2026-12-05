"""Arabic: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue."""
import pytest

from text2spoken import NormalizationParams, normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('25/7/1930', 'afb-IQ', {}, 'الخامس والعشرين من تموز ألف وتسعمية وثلاثين', id='196-afb-iq',
                 marks=known('196', 'a lect tag reads the month names of the LECT_REGIONS region')),
    pytest.param('عندي 12 سيارة', 'arz-EG', {"params": NormalizationParams(register="colloquial")}, 'عندي اتناشر سيارة', id='327-arz-eg-12',
                 marks=known('327', 'a colloquial lect reads the Standard Arabic teen before a feminine noun')),
    pytest.param('عندك 12 رسالة', 'ars-SA', {"params": NormalizationParams(register="colloquial")}, 'عندك ثنعش رسالة', id='327-ars-sa-12',
                 marks=known('327', 'a colloquial lect reads the Standard Arabic teen before a feminine noun')),
    pytest.param('عندك 15 رسالة', 'acw-SA', {"params": NormalizationParams(register="colloquial")}, 'عندك خمسطعش رسالة', id='327-acw-sa-15',
                 marks=known('327', 'a colloquial lect reads the Standard Arabic teen before a feminine noun')),
    pytest.param('عندك 15 رسالة', 'afb-AE', {"params": NormalizationParams(register="colloquial")}, 'عندك خمسطعش رسالة', id='327-afb-ae-15',
                 marks=known('327', 'a colloquial lect reads the Standard Arabic teen before a feminine noun')),
    pytest.param('المسافة 5 KM', 'ar', {}, 'المسافة خمسة كيلومترات', id='336-km-capital',
                 marks=known('336', 'the unit symbol KM stays as written')),
    pytest.param('خصم 15% و%20 على القطع', 'ar', {}, 'خصم خمسة عشر في المئة وعشرين في المئة على القطع', id='364-and-percent',
                 marks=known('364', 'a percent sign after a joined و stays as written')),
    pytest.param('مازدا CX-5 متوفرة', 'ar', {}, 'مازدا CX-5 متوفرة', id='365-latin-code-1',
                 marks=known('365', 'a Latin code joined to digits by a hyphen reads in part')),
    pytest.param('رقم الحجز AB-12345', 'ar', {}, 'رقم الحجز AB-12345', id='365-latin-code-2',
                 marks=known('365', 'a Latin code joined to digits by a hyphen reads in part')),
    pytest.param('القطعة A-123-456', 'ar', {}, 'القطعة A-123-456', id='365-latin-code-3',
                 marks=known('365', 'a Latin code joined to digits by a hyphen reads in part')),
    pytest.param('اتصل على 06 50 12 34 56 اليوم', 'ar', {}, 'اتصل على 06 50 12 34 56 اليوم', id='366-zero-group-1',
                 marks=known('366', 'a run of digit groups with a leading zero reads in part')),
    pytest.param('رقمي 77 83 10 01', 'ar', {}, 'رقمي 77 83 10 01', id='366-zero-group-2',
                 marks=known('366', 'a run of digit groups with a leading zero reads in part')),
    pytest.param('بتاريخ 05 06 2024', 'ar', {}, 'بتاريخ 05 06 2024', id='366-zero-group-3',
                 marks=known('366', 'a run of digit groups with a leading zero reads in part')),
    pytest.param('الضمان 5سنوات', 'ar', {}, 'الضمان خمس سنوات', id='367-glued-noun-1',
                 marks=known('367', 'a number written against its noun stays as written')),
    pytest.param('كمية 100كمية', 'ar', {}, 'كمية مئة كمية', id='367-glued-noun-2',
                 marks=known('367', 'a number written against its noun stays as written')),
    pytest.param('عندي 3سيارات', 'ar', {}, 'عندي ثلاث سيارات', id='367-glued-noun-3',
                 marks=known('367', 'a number written against its noun stays as written')),
    pytest.param('نستقبلك بالساعة 9:15', 'ar', {}, 'نستقبلك بالساعة التاسعة والربع', id='368-time-word-1',
                 marks=known('368', 'a clock time after a prefixed or ه-ending time word stays as written')),
    pytest.param('والساعة 9:15', 'ar', {}, 'والساعة التاسعة والربع', id='368-time-word-2',
                 marks=known('368', 'a clock time after a prefixed or ه-ending time word stays as written')),
    pytest.param('الموعد الساعه 8:15', 'ar', {}, 'الموعد الساعه الثامنة والربع', id='368-time-word-3',
                 marks=known('368', 'a clock time after a prefixed or ه-ending time word stays as written')),
    pytest.param('الموعد الساعه 4:20', 'ar', {}, 'الموعد الساعه الرابعة والثلث', id='368-time-word-4',
                 marks=known('368', 'a clock time after a prefixed or ه-ending time word stays as written')),
    pytest.param('12,5', 'ar', {}, 'اثنا عشر فاصلة خمسة', id='370-comma-decimal-1',
                 marks=known('370', 'a decimal with a comma stays as written in ar-001')),
    pytest.param('0,75', 'ar', {}, 'صفر فاصلة خمسة وسبعون', id='370-comma-decimal-2',
                 marks=known('370', 'a decimal with a comma stays as written in ar-001')),
    pytest.param('3,14', 'ar', {}, 'ثلاثة فاصلة أربعة عشر', id='370-comma-decimal-3',
                 marks=known('370', 'a decimal with a comma stays as written in ar-001')),
    pytest.param('12,50', 'ar', {}, 'اثنا عشر فاصلة خمسون', id='370-comma-decimal-4',
                 marks=known('370', 'a decimal with a comma stays as written in ar-001')),
    pytest.param('الوزن 2,5', 'ar', {}, 'الوزن اثنان فاصلة خمسة', id='370-comma-decimal-5',
                 marks=known('370', 'a decimal with a comma stays as written in ar-001')),
    pytest.param('2 1/2', 'ar', {}, 'اثنان ونصف', id='372-mixed',
                 marks=known('372', 'a mixed number stays as written')),
    pytest.param('النتيجة 2 1/2', 'ar', {}, 'النتيجة اثنان ونصف', id='372-mixed-frame',
                 marks=known('372', 'a mixed number stays as written')),
    pytest.param('الساعة 21-Jan-21 09:08:20', 'ar', {}, 'الساعة 21-Jan-21 09:08:20', id='460-latin-date',
                 marks=known('460', 'the numbers of a Latin-letter date read as hours')),
    pytest.param('الساعة 20 مساء', 'ar', {}, 'الساعة الثامنة مساء', id='461-period-twice',
                 marks=known('461', 'the day period reads twice')),
    pytest.param('الساعة 7 في المساء', 'ar', {}, 'الساعة السابعة في المساء', id='463-comma-hour-1',
                 marks=known('463', 'an hour before في المساء reads the cardinal')),
    pytest.param('في الساعة 11، حيث', 'ar', {}, 'في الساعة الحادية عشرة، حيث', id='463-comma-hour-2',
                 marks=known('463', 'an hour before a comma reads the cardinal')),
    pytest.param('وثق المركز 10 مجازر', 'ar', {}, 'وثق المركز عشرة مجازر', id='464-rank-counted-1',
                 marks=known('464', 'a rank noun makes the number an ordinal before a counted noun')),
    pytest.param('لهذا الدور 3 مرات', 'ar', {}, 'لهذا الدور ثلاث مرات', id='464-rank-counted-2',
                 marks=known('464', 'a rank noun makes the number an ordinal before a counted noun')),
    pytest.param('بموجب الفصل 42', 'ar', {}, 'بموجب الفصل الثاني والأربعين', id='465-ordinal-case',
                 marks=known('465', 'an ordinal after an iḍāfa head reads in the nominative')),
    pytest.param('الوزن 5 كغ', 'ar', {}, 'الوزن خمسة كيلوغرامات', id='466-kgh',
                 marks=known('466', 'the unit symbol كغ stays as written')),
    pytest.param('الغرفة 205 مشغولة', 'ar', {}, 'الغرفة مئتان وخمسة مشغولة', id='535-room',
                 marks=known('535', 'a number that names a thing takes the gender of the next word (frame joined to the stated reading)')),
    pytest.param('الحلقة 7 كاملة', 'ar', {}, 'الحلقة سبعة كاملة', id='535-episode',
                 marks=known('535', 'a number that names a thing takes the gender of the next word (frame joined to the stated reading)')),
    pytest.param('القانون رقم 10 لسنة 2020', 'ar', {}, 'القانون رقم عشرة لسنة ألفين وعشرين', id='547-law-year',
                 marks=known('547', 'a year after لسنة reads in the nominative (frame joined to the stated reading)')),
    pytest.param('لعام 2000 من', 'ar', {}, 'لعام ألفين من', id='547-year-noun-1',
                 marks=known('547', 'a year after a year noun reads in the nominative')),
    pytest.param('في العام 2000 وقع الحدث', 'ar', {}, 'في العام ألفين وقع الحدث', id='547-year-noun-2',
                 marks=known('547', 'a year after a year noun reads in the nominative')),
    pytest.param('لعام 2000 م.', 'ar', {}, 'لعام ألفين م.', id='547-year-noun-3',
                 marks=known('547', 'a year after a year noun reads in the nominative')),
    pytest.param('خلال العام 2000 ق.م', 'ar', {}, 'خلال العام ألفين ق.م', id='547-year-noun-4',
                 marks=known('547', 'a year after a year noun reads in the nominative')),
    pytest.param('حكم 3 قضاة', 'ar', {}, 'حكم ثلاثة قضاة', id='548-judges',
                 marks=known('548', "a masculine noun with a taa' marbuuTa plural takes the feminine number")),
    pytest.param('اتصل على الرقم 5 مرات', 'ar', {}, 'اتصل على الرقم خمس مرات', id='550-rate-noun-1',
                 marks=known('550', 'a number after الرقم ignores the counted noun after it (frame joined to the earlier reading)')),
    pytest.param('تعرف على الرقم - 21 نصيحة', 'ar', {}, 'تعرف على الرقم - واحدة وعشرون نصيحة', id='550-rate-noun-2',
                 marks=known('550', 'a number after الرقم ignores the counted noun after it (frame joined to the earlier reading)')),
    pytest.param('هل المسافة 50 كم؟', 'ar', {}, 'هل المسافة خمسون كيلومترا؟', id='551-km-question',
                 marks=known('551', 'كم before a question mark loses the kilometre reading')),
    pytest.param('سيتوفر موديل 49 بوصة في مايو', 'ar', {}, 'سيتوفر موديل تسع وأربعون بوصة في مايو', id='562-model-inch-1',
                 marks=known('562', 'after موديل a number before a unit noun reads the citation form (frame joined to the stated reading)')),
    pytest.param('موديل 15 بوصة', 'ar', {}, 'موديل خمس عشرة بوصة', id='562-model-inch-2',
                 marks=known('562', 'after موديل a number before a unit noun reads the citation form')),
    pytest.param('Ferries 7 مرة في الأسبوع', 'ar', {}, 'Ferries سبع مرة في الأسبوع', id='564-latin-count-1',
                 marks=known('564', "a count noun in taa' marbuuTa after a Latin word loses its count (frame joined to the earlier reading)")),
    pytest.param('Medela 3 قطعة قاعدة', 'ar', {}, 'Medela ثلاث قطعة قاعدة', id='564-latin-count-2',
                 marks=known('564', "a count noun in taa' marbuuTa after a Latin word loses its count (frame joined to the earlier reading)")),
    pytest.param('iPhone 103 قطعة', 'ar', {}, 'iPhone مئة وثلاث قطعة', id='564-latin-count-3',
                 marks=known('564', "a count noun in taa' marbuuTa after a Latin word loses its count (frame joined to the earlier reading)")),
    pytest.param('حصة ر.ع 51%', 'ar', {}, 'حصة ر.ع واحد وخمسون في المئة', id='576-percent-money',
                 marks=known('576', 'a percent sign after an amount that a currency symbol starts is left behind (frame joined to the stated reading)')),
    pytest.param('مرحبا5', 'ar', {}, 'مرحبا خمسة', id='637-glued-digit',
                 marks=known('637', 'a digit glued to an Arabic word stays unread')),
]

IDEMPOTENT = [
    pytest.param('مؤرشف من الأصل في 04 مارس 201628 مارس 2015.', 'ar', id='553-glued-dates',
                 marks=known('553', 'two glued dates change on a second pass')),
]

@pytest.mark.parametrize("text, tag, kw, expected", CASES)
def test_open_issue(text, tag, kw, expected):
    assert normalize(text, tag, **kw) == expected


@pytest.mark.parametrize("text, tag", IDEMPOTENT)
def test_second_pass_changes_nothing(text, tag):
    first = normalize(text, tag)
    assert normalize(first, tag) == first
