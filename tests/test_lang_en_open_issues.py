"""English: one case for each open issue that states a single expected text. The expected texts are the Expected
sections of the issues. A strict xfail names its issue; a case with no mark guards a reading that an issue asked for."""
import pytest

from text2spoken import normalize


def known(issue: str, why: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue #{issue}: {why}")


CASES = [
    pytest.param('Meet me this 3rd of May.', 'en-US', 'Meet me this third of May.', id="130-this",
                 marks=known("130", "a date after this keeps its own the")),
    pytest.param('Every 3rd of May.', 'en-US', 'Every third of May.', id="130-every",
                 marks=known("130", "a date after every keeps its own the")),
    pytest.param('next 3rd of May', 'en-US', 'next third of May', id="130-next",
                 marks=known("130", "a date after next keeps its own the")),
    pytest.param('I have 5 -10 apples.', 'en-US', 'I have 5 -10 apples.', id="131-pair",
                 marks=known("131", "a dash before a digit reads as a minus in a pair of numbers")),
    pytest.param('Range 5--10.', 'en-US', 'Range 5--10.', id="131-double-dash",
                 marks=known("131", "a double dash between numbers reads as a minus")),
    pytest.param('The board is 12 ft long.', 'en-US', 'The board is twelve feet long.', id="424-ft-12",
                 marks=known("424", "the unit ft stays as written")),
    pytest.param('He is 6 ft tall.', 'en-US', 'He is six feet tall.', id="424-ft-6",
                 marks=known("424", "the unit ft stays as written")),
    pytest.param('Revenue was $3.2B.', 'en-US', 'Revenue was three point two billion dollars.', id="424-billion-letter",
                 marks=known("424", "a scale letter after a money amount is not read")),
    pytest.param('In the 1990s.', 'en-US', 'In the nineteen nineties.', id="424-decade"),
    pytest.param('He lived at 221B Baker Street.', 'en-US', 'He lived at two twenty-one B Baker Street.', id="424-house-number",
                 marks=known("424", "a house number with a letter stays as written")),
    pytest.param('Ring 0800 123 456 24 hours a day.', 'en-GB', 'Ring zero eight zero zero one two three four five six twenty-four hours a day.', id="591-count-tail",
                 marks=known("591", "a phone number with a count after it stays as written whole")),
    pytest.param('Call 020 7946 0018 24/7.', 'en-GB', 'Call zero two zero seven nine four six zero zero one eight 24/7.', id="591-24-7",
                 marks=known("591", "a phone number with 24/7 after it stays as written whole")),
]

IDEMPOTENT = [
    pytest.param('See a@b.etc.', 'en-GB', id="198-at-etc",
                 marks=known("198", "a second pass reads etc. in full")),
    pytest.param('Write x.com@ 9:30', 'en-GB', id="198-glued-time",
                 marks=known("198", "a second pass reads the time")),
    pytest.param('See example.com/May 05 for details.', 'en-GB', id="198-glued-date",
                 marks=known("198", "a second pass reads the date")),
    pytest.param('On 05 May@x.com we met.', 'en-GB', id="198-at-date",
                 marks=known("198", "a second pass reads the date")),
    pytest.param('Pay 2,51 €m.www.x.in', 'en-GB', id="198-glued-amount",
                 marks=known("198", "a second pass reads the amount")),
    pytest.param('No.00 €1,000.www.x.in', 'en-US', id="198-glued-no",
                 marks=known("198", "a second pass reads No.00 as an amount")),
]


@pytest.mark.parametrize("text, tag, expected", CASES)
def test_open_issue(text, tag, expected):
    assert normalize(text, tag) == expected


@pytest.mark.parametrize("text, tag", IDEMPOTENT)
def test_second_pass_is_unchanged(text, tag):
    first = normalize(text, tag)
    assert normalize(first, tag) == first
