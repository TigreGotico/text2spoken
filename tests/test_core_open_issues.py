"""Core: one case for each open issue of the library call that states a single expected text. The expected texts are
the Expected sections of the issues. A strict xfail names its issue; a second pass must give the first pass."""
import pytest

from text2spoken import Features, GrammaticalGender, SayAs, analyze, normalize, render


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Es kostet 1 000,5 Euro.', 'de-DE', {}, 'Es kostet eintausend Komma fünf Euro.', id='148-de-grouped-decimal',
                 marks=known('148', 'a number with a space between its digit groups reads one group alone')),
    pytest.param('1 000 грн', 'uk-UA', {}, 'одна тисяча гривень', id='148-uk-space',
                 marks=known('148', 'a number with a space between its digit groups reads one group alone')),
    pytest.param('1\u2009000 грн', 'uk-UA', {}, 'одна тисяча гривень', id='148-uk-thin-space',
                 marks=known('148', 'a number with a thin space between its digit groups reads one group alone')),
    pytest.param('1\u2007000 грн', 'uk-UA', {}, 'одна тисяча гривень', id='148-uk-figure-space',
                 marks=known('148', 'a number with a figure space between its digit groups reads one group alone')),
    pytest.param('1/.5', 'en-US', {}, 'one/zero point five', id='150-en-slash-decimal',
                 marks=known('150', 'a decimal mark right after a joiner reads the digits as an integer')),
    pytest.param('1/,5', 'de-DE', {}, 'eins/null Komma fünf', id='150-de-slash-decimal',
                 marks=known('150', 'a decimal mark right after a joiner reads the digits as an integer')),
    pytest.param('mama 7 ana 42 sule 1234', 'azj-Latn', {}, 'mama yeddi ana qırx iki sule bir min iki yüz otuz dörd', id='171-azj-latn',
                 marks=known('171', 'no number reads for azj, which has a reading under a related tag')),
    pytest.param('it-temp 7 illum 42 sabiħ 1234', 'mt', {}, 'it-temp sebgħa illum tnejn u erbgħin sabiħ elf u mitejn u erbgħa u tletin', id='172-mt',
                 marks=known('172', 'a cardinal reads in a wrong form')),
    pytest.param('it-temp -5 illum', 'mt', {}, 'it-temp minus ħamsa illum', id='172-mt-minus',
                 marks=known('172', 'a cardinal reads in a wrong form')),
    pytest.param('die 20% weer', 'af', {}, 'die twintig persent weer', id='167-af',
                 marks=known('167', 'a percent stays as written in a language with no language file')),
    pytest.param('времето 20% днес', 'bg', {}, 'времето двайсет процента днес', id='167-bg',
                 marks=known('167', 'a percent stays as written in a language with no language file')),
    pytest.param('dnes 20% je', 'cs', {}, 'dnes dvacet procent je', id='167-cs',
                 marks=known('167', 'a percent stays as written in a language with no language file')),
    pytest.param('$5 1/2 5+3 ዛሬ', 'am', {}, '$5 ግማሽ 5+3 ዛሬ', id='168-am',
                 marks=known('168', 'a common fraction stays as written in a language with no language file')),
    pytest.param('$5 1/2 5+3 сёння', 'be', {}, '$5 палова 5+3 сёння', id='168-be',
                 marks=known('168', 'a common fraction stays as written in a language with no language file')),
    pytest.param('$5 1/2 5+3 la', 'eo', {}, '$5 duono 5+3 la', id='168-eo',
                 marks=known('168', 'a common fraction stays as written in a language with no language file')),
    pytest.param('o 12/03/2024 tiempo', 'an', {}, 'o 12 de marzo de 2024 tiempo', id='170-an',
                 marks=known('170', 'a numeric date stays as written in a language with no language file')),
    pytest.param('времето 12/03/2024 днес', 'bg', {}, 'времето 12 март 2024 г. днес', id='170-bg',
                 marks=known('170', 'a numeric date stays as written in a language with no language file')),
    pytest.param('dnes 12/03/2024 je', 'cs', {}, 'dnes 12. března 2024 je', id='170-cs',
                 marks=known('170', 'a numeric date stays as written in a language with no language file')),
    pytest.param('11/12', 'en-US', {"say_as": SayAs(interpret_as='date', format='md')}, 'November twelfth', id='177-date-md',
                 marks=known('177', 'a say-as date reads no two-field format')),
    pytest.param('02/31/2024', 'en-US', {"say_as": SayAs(interpret_as='date')}, 'February thirty-first twenty twenty-four', id='178-date-feb-31',
                 marks=known('178', 'a say-as date refuses a date that the calendar does not hold')),
    pytest.param('115', 'en-US', {"say_as": SayAs(interpret_as='time', format='hms24')}, 'one fifteen', id='179-time-no-separator',
                 marks=known('179', 'a say-as time reads no time without a separator')),
    pytest.param('3/2', 'en-US', {"say_as": SayAs(interpret_as='fraction')}, 'three halves', id='180-fraction-improper',
                 marks=known('180', 'a say-as fraction reads no improper fraction')),
    pytest.param('1meter', 'en-US', {"say_as": SayAs(interpret_as='unit')}, 'one meter', id='181-unit-glued',
                 marks=known('181', 'a say-as unit reads no unit joined to its number')),
    pytest.param('1/2inch', 'en-US', {"say_as": SayAs(interpret_as='unit')}, 'one-half inch', id='181-unit-glued-fraction',
                 marks=known('181', 'a say-as unit reads no unit joined to its number')),
    pytest.param('10 in', 'en-US', {"say_as": SayAs(interpret_as='unit')}, 'ten inches', id='181-unit-symbol',
                 marks=known('181', 'a say-as unit reads no symbol outside unit_symbols')),
    pytest.param('1000', 'sr', {"say_as": SayAs(interpret_as='ordinal')}, 'хиљадити', id='278-sr-ordinal-1000',
                 marks=known('278', 'the say-as ordinal of 1000 in sr gives the plain reading')),
    pytest.param('2024', 'sr', {"say_as": SayAs(interpret_as='ordinal')}, 'две хиљаде двадесет четврти', id='278-sr-ordinal-2024',
                 marks=known('278', 'the say-as ordinal of 2024 in sr gives the plain reading')),
    pytest.param('It costs 3.50 CHF.', 'en-GB', {}, 'It costs three Swiss francs and fifty centimes.', id='396-chf-subunit',
                 marks=known('396', 'an amount with the code CHF reads its decimals digit by digit (frame joined to the stated reading)')),
    pytest.param('On 15 Mar 2026 I arrive.', 'en-GB', {}, 'On the fifteenth of March twenty twenty-six I arrive.', id='400-month-abbreviation',
                 marks=known('400', 'an abbreviated month name in a day, month, year date stays as written (frame joined to the stated reading)')),
    pytest.param('a las 16:00 horas', 'es-ES', {}, 'a las dieciséis horas', id='410-es-hours',
                 marks=known('410', 'a clock time before its hour noun reads the noun twice')),
    pytest.param('à 16:00 heures', 'fr-FR', {}, 'à seize heures', id='410-fr-hours',
                 marks=known('410', 'a clock time before its hour noun reads the noun twice')),
    pytest.param('às 16:00\xa0horas', 'pt-PT', {}, 'às dezasseis horas', id='410-pt-no-break-space',
                 marks=known('410', 'a no-break space before horas reads the noun twice')),
    pytest.param('§§3', 'ca-ES', {}, 'paràgrafs tres', id='422-ca-glued',
                 marks=known('422', '§§ against a number reads two singular words')),
    pytest.param('§§ 3-5', 'en-GB', {}, 'sections three to five', id='422-en-range',
                 marks=known('422', '§§ reads as two section signs')),
    pytest.param('sei‥.eu acho', 'pt-PT', {}, 'sei‥.eu acho', id='431-mark-1',
                 marks=known('431', 'a mark before .eu makes it a domain name')),
    pytest.param('sei⋯.eu acho', 'pt-PT', {}, 'sei⋯.eu acho', id='431-mark-2',
                 marks=known('431', 'a mark before .eu makes it a domain name')),
    pytest.param('sei︙.eu acho', 'pt-PT', {}, 'sei︙.eu acho', id='431-mark-3',
                 marks=known('431', 'a mark before .eu makes it a domain name')),
    pytest.param('sei。.eu acho', 'pt-PT', {}, 'sei。.eu acho', id='431-mark-4',
                 marks=known('431', 'a mark before .eu makes it a domain name')),
    pytest.param('1967-03-07', 'uk-UA',
                 {"say_as": SayAs(interpret_as='date')},
                 "сьоме березня тисяча дев'ятсот шістдесят сьомого року", id='1111-1',
                 marks=known('1111', 'a say-as date reads no ordinal day')),
    pytest.param('У него нет 50 книг.', 'ru-RU', {}, 'У него нет пятидесяти книг.', id='1036-1',
                 marks=known('1036', 'a number after нет reads in the nominative')),
    pytest.param('В комнате нет 4 стульев.', 'ru-RU', {}, 'В комнате нет четырёх стульев.', id='1036-2',
                 marks=known('1036', 'a number after нет reads in the nominative')),
    pytest.param('Он вернулся в 1914 —1918 годах.', 'ru-RU',
                 {}, 'Он вернулся в тысяча девятьсот четырнадцатом —тысяча девятьсот восемнадцатом годах.', id='1036-3',
                 marks=known('1036', 'a year range before годах reads cardinals in the wrong case')),
    pytest.param('В XIX веке жили иначе.', 'ru-RU', {}, 'В девятнадцатом веке жили иначе.', id='1035-1',
                 marks=known('1035', 'a Roman numeral ordinal stays as written')),
    pytest.param('Глава IV.', 'ru-RU', {}, 'Глава четвёртая.', id='1035-2',
                 marks=known('1035', 'a Roman numeral after a noun stays as written')),
    pytest.param('Около 3 тыс. человек.', 'ru-RU', {}, 'Около трёх тысяч человек.', id='1035-3',
                 marks=known('1035', 'an abbreviated scale word with a full stop stays unread')),
    pytest.param('Площадь 2,5 га.', 'ru-RU', {}, 'Площадь две целых пять десятых гектара.', id='1035-4',
                 marks=known('1035', 'a unit that the table does not hold stays unread')),
    pytest.param('об 1 этаже', 'ru-RU', {}, 'об одном этаже', id='1030-1',
                 marks=known('1030', '1 after об reads as an ordinal')),
    pytest.param('1,5-литровый', 'ru-RU', {}, 'полуторалитровый', id='373-1',
                 marks=known('373', 'a decimal joined to an adjective reads as a number with the hyphen kept')),
    pytest.param('Стоил 1000 рублей', 'ru-RU', {}, 'Стоил тысячу рублей', id='144-1',
                 marks=known('144', '1000 after a transitive verb reads in the nominative')),
    pytest.param('2 ch. des Écoles', 'fr-FR',
                 {"say_as": SayAs(interpret_as='address')}, 'deux chemin des Écoles', id='768-4',
                 marks=known('768', 'a say-as address leaves ch. as written')),
    pytest.param('$ 1 Milhaun', 'tdt', {}, 'um milhão de dólares', id='493-1',
                 marks=known('493', 'a capitalised scale word leaves the amount unread')),
    pytest.param('$ 1 MILHOENS', 'tdt', {}, 'um milhão de dólares', id='493-2',
                 marks=known('493', 'a capitalised scale word leaves the amount unread')),
    pytest.param('4 mėnesių', 'lt-LT', {}, 'keturių mėnesių', id='439-1',
                 marks=known('439', 'a number before a genitive noun reads in the nominative')),
    pytest.param('1 tipo', 'lt-LT', {}, 'pirmojo tipo', id='439-2',
                 marks=known('439', '1 before tipo reads vienas')),
    pytest.param('2026-11-09', 'hu-HU', {}, 'kétezer-huszonhat november kilencedike', id='398-1',
                 marks=known('398', 'a numeric date stays as written')),
    pytest.param('2026.11.09.', 'hu-HU', {}, 'kétezer-huszonhat november kilencedike', id='398-2',
                 marks=known('398', 'a numeric date stays as written')),
    pytest.param('2026. november 9.', 'hu-HU', {}, 'kétezer-huszonhat november kilencedike', id='398-3',
                 marks=known('398', 'a written date keeps its year and reads a cardinal day')),
    pytest.param('1,5', 'lo', {}, 'ໜຶ່ງ\u200bຈຸດ\u200bຫ້າ', id='222-1',
                 marks=known('222', 'a decimal reads the Thai word จุด for the mark')),
    pytest.param('COVID-19です', 'ja-JP', {}, 'COVID-19です', id='829-1',
                 marks=known('829', 'a number in a Latin name reads as a kanji numeral')),
    pytest.param('1.aです', 'ja-JP', {}, '1.aです', id='829-2',
                 marks=known('829', 'a number before a full stop and a letter reads as a kanji numeral')),
    pytest.param('項目1.aを見る。', 'ja-JP', {}, '項目1.aを見る。', id='829-3',
                 marks=known('829', 'a section label reads as a kanji numeral')),
]

HINTS = [
    pytest.param('в 1 квартире', 'ru-RU', 2, 'в одной квартире', id='151-ru-feminine-locative',
                 marks=known('151', 'a gender hint drops the case that a preposition sets')),
    pytest.param('mit 1 Freundin', 'de-DE', 4, 'mit einer Freundin', id='151-de-feminine-dative',
                 marks=known('151', 'a gender hint drops the case that a preposition sets')),
]

IDEMPOTENT = [
    pytest.param('See color.com. #fff', 'en-US', id='149-color-com',
                 marks=known('149', 'a second pass changes the output')),
    pytest.param('#0–.5m', 'en-US', id='149-dash-decimal',
                 marks=known('149', 'a second pass changes the output')),
    pytest.param('CHF2× 3+4', 'en-US', id='149-chf-times',
                 marks=known('149', 'a second pass changes the output')),
    pytest.param('7.8%,1 000 000/2', 'en-US', id='149-percent-halves',
                 marks=known('149', 'a second pass changes the output')),
    pytest.param('2,50 €-https://x.pt/a1/b22/1000000 ³4-', 'en-IE', id='205-en-ie-url',
                 marks=known('205', 'a second pass changes the output')),
    pytest.param('13/13/2024. १२३ 12h, 9.15', 'it-IT', id='205-it-date',
                 marks=known('205', 'a second pass changes the output')),
    pytest.param('x@(205 530 332 €', 'pt-PT', id='470-pt-bracket',
                 marks=known('470', 'a second pass changes the output')),
]

@pytest.mark.parametrize("text, tag, kw, expected", CASES)
def test_open_issue(text, tag, kw, expected):
    assert normalize(text, tag, **kw) == expected


@pytest.mark.parametrize("text, tag, offset, expected", HINTS)
def test_gender_hint_keeps_the_case(text, tag, offset, expected):
    hint = {offset: Features(gender=GrammaticalGender.FEMININE)}
    assert render(analyze(text, tag), hint) == expected


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="issue #565: text outside a say-as reads differently from the plain reading")
def test_text_outside_a_say_as_reads_as_plain():
    read = normalize("page 80 le 12/03/2024", "fr-FR", say_as=SayAs(interpret_as="date"))
    assert read.startswith("page quatre-vingt le ")


@pytest.mark.parametrize("text, tag", IDEMPOTENT)
def test_second_pass_changes_nothing(text, tag):
    first = normalize(text, tag)
    assert normalize(first, tag) == first
