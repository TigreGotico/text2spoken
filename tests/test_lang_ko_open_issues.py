"""Korean: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('2 시간마다', 'ko-KR', {}, '두 시간마다', id='380-native-counter-1',
                 marks=known('380', 'a number reads Sino-Korean before a native counter after two spaces or before 마다 and 짜리')),
    pytest.param('2 시간짜리', 'ko-KR', {}, '두 시간짜리', id='380-native-counter-2',
                 marks=known('380', 'a number reads Sino-Korean before a native counter after two spaces or before 마다 and 짜리')),
    pytest.param('2시간마다', 'ko-KR', {}, '두 시간마다', id='380-native-counter-3',
                 marks=known('380', 'a number reads Sino-Korean before a native counter after two spaces or before 마다 and 짜리')),
    pytest.param('사과 3  개', 'ko-KR', {}, '사과 세 개', id='380-native-counter-4',
                 marks=known('380', 'a number reads Sino-Korean before a native counter after two spaces or before 마다 and 짜리')),
    pytest.param('0.25', 'ko-KR', {}, '영점이오', id='441-zero-decimal',
                 marks=known('441', 'a decimal below 1 reads its zero as 공')),
    pytest.param('2024년12월25일', 'ko-KR', {}, '이천이십사 년 십이월 이십오 일', id='446-joined-counter-1',
                 marks=known('446', 'a number joined to an earlier counted number stays as written')),
    pytest.param('9월25일', 'ko-KR', {}, '구월 이십오 일', id='446-joined-counter-2',
                 marks=known('446', 'a number joined to an earlier counted number stays as written')),
    pytest.param('9시30분', 'ko-KR', {}, '아홉 시 삼십 분', id='446-joined-counter-3',
                 marks=known('446', 'a number joined to an earlier counted number stays as written')),
    pytest.param('오전 9시52분', 'ko-KR', {}, '오전 아홉 시 오십이 분', id='446-joined-counter-4',
                 marks=known('446', 'a number joined to an earlier counted number stays as written')),
    pytest.param('3시간 20분', 'ko-KR', {}, '세 시간 이십 분', id='447-minutes-after-hours',
                 marks=known('447', '분 after 시간 stays as written')),
    pytest.param('1.5배', 'ko-KR', {}, '일점오 배', id='448-decimal-counter-1',
                 marks=known('448', 'a decimal joined to a counter stays as written')),
    pytest.param('2.5일', 'ko-KR', {}, '이점오 일', id='448-decimal-counter-2',
                 marks=known('448', 'a decimal joined to a counter stays as written')),
    pytest.param('0.5시간', 'ko-KR', {}, '영점오 시간', id='448-decimal-counter-3',
                 marks=known('448', 'a decimal joined to a counter stays as written')),
    pytest.param('기온은 0~-3.5', 'ko-KR', {}, '기온은 공~마이너스 삼점오', id='449-range-decimal',
                 marks=known('449', 'a number next to a decimal stays as written')),
    pytest.param('3~-3.5', 'ko-KR', {}, '삼~마이너스 삼점오', id='449-range-decimal-2',
                 marks=known('449', 'a number next to a decimal stays as written')),
    pytest.param('1990년대', 'ko-KR', {}, '천구백구십 년대', id='450-suffix-1',
                 marks=known('450', 'a number joined to a suffix or counter, or after 제, stays as written')),
    pytest.param('제3', 'ko-KR', {}, '제삼', id='450-suffix-2',
                 marks=known('450', 'a number joined to a suffix or counter, or after 제, stays as written')),
    pytest.param('3번째', 'ko-KR', {}, '세 번째', id='450-suffix-3',
                 marks=known('450', 'a number joined to a suffix or counter, or after 제, stays as written')),
    pytest.param('1초에', 'ko-KR', {}, '일 초에', id='450-suffix-4',
                 marks=known('450', 'a number joined to a suffix or counter, or after 제, stays as written')),
    pytest.param('3만', 'ko-KR', {}, '삼만', id='450-suffix-5',
                 marks=known('450', 'a number joined to a suffix or counter, or after 제, stays as written')),
    pytest.param('3만 원', 'ko-KR', {}, '삼만 원', id='450-suffix-6',
                 marks=known('450', 'a number joined to a suffix or counter, or after 제, stays as written')),
    pytest.param('3억', 'ko-KR', {}, '삼억', id='450-suffix-7',
                 marks=known('450', 'a number joined to a suffix or counter, or after 제, stays as written')),
    pytest.param('5℃', 'ko-KR', {}, '오 도', id='451-celsius-1',
                 marks=known('451', 'the sign ℃ or °C stays as written after a number')),
    pytest.param('-5℃', 'ko-KR', {}, '마이너스 오 도', id='451-celsius-2',
                 marks=known('451', 'the sign ℃ or °C stays as written after a number')),
    pytest.param('-5℃와 -10℃', 'ko-KR', {}, '마이너스 오 도와 마이너스 십 도', id='451-celsius-3',
                 marks=known('451', 'the sign ℃ or °C stays as written after a number')),
    pytest.param('-5°C', 'ko-KR', {}, '마이너스 오 도', id='451-celsius-4',
                 marks=known('451', 'the sign ℃ or °C stays as written after a number')),
    pytest.param('5 °C', 'ko-KR', {}, '오 도', id='451-celsius-5',
                 marks=known('451', 'the sign ℃ or °C stays as written after a number')),
]

@pytest.mark.parametrize("text, tag, kw, expected", CASES)
def test_open_issue(text, tag, kw, expected):
    assert normalize(text, tag, **kw) == expected
