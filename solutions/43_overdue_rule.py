"""Lesson 43: the rule belongs in the aggregate, because it must hold everywhere."""

from dataclasses import dataclass, field
from datetime import date


class RuleBroken(Exception):
    pass


@dataclass(frozen=True)
class Loan:
    isbn: str
    due: date

    def is_overdue(self, today: date) -> bool:
        return today > self.due  # on the due date itself it isn't late yet


@dataclass
class Member:
    loans: list[Loan] = field(default_factory=list)

    def borrow(self, loan: Loan, today: date) -> None:
        if any(old.is_overdue(today) for old in self.loans):
            raise RuleBroken("return the late book first")
        self.loans.append(loan)


# The test needs no database, no web server and no waiting: `today` is a parameter.
def test_overdue(today: date) -> bool:
    member = Member([Loan("A", due=date(2026, 1, 24))])
    try:
        member.borrow(Loan("B", due=date(2026, 2, 7)), today)
    except RuleBroken:
        return False
    return True


assert test_overdue(date(2026, 1, 24)) is True  # last allowed day
assert test_overdue(date(2026, 1, 25)) is False  # one day late
print("the rule works, also exactly on the border")
