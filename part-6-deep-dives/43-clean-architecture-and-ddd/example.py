"""A core without frameworks: domain, port, use case, adapter, unit of work."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Protocol, Self


# ==================== DOMAIN: only rules ====================
class RuleBroken(Exception):
    pass


@dataclass(frozen=True)  # a value object: never changes, equal when the values are equal
class Isbn:
    value: str

    def __post_init__(self) -> None:
        if len(self.value) != 13 or not self.value.isdigit():
            raise RuleBroken("an ISBN has 13 digits")


@dataclass(frozen=True)
class Loan:
    isbn: Isbn
    due: date


@dataclass(frozen=True)  # a domain event: something that HAS happened
class BookBorrowed:
    member_id: int
    isbn: Isbn


@dataclass
class Member:  # the aggregate root: loans change only through its methods
    id: int
    loans: list[Loan] = field(default_factory=list)
    events: list[BookBorrowed] = field(default_factory=list)

    MAX_LOANS = 2

    def borrow(self, isbn: Isbn, today: date) -> None:
        if len(self.loans) >= self.MAX_LOANS:
            raise RuleBroken(f"at most {self.MAX_LOANS} books")
        if any(loan.isbn == isbn for loan in self.loans):
            raise RuleBroken("already borrowed")
        self.loans.append(Loan(isbn, today + timedelta(days=14)))
        self.events.append(BookBorrowed(self.id, isbn))


# ==================== APPLICATION: use cases and ports ====================
class UnitOfWork(Protocol):  # a port: what we need, not how it is done
    def __enter__(self) -> Self: ...
    def __exit__(self, *_: object) -> None: ...
    def get_member(self, member_id: int) -> Member: ...
    def commit(self) -> None: ...


def borrow_book(uow: UnitOfWork, member_id: int, isbn: str, today: date) -> None:
    with uow:  # leaving without commit() cancels everything
        member = uow.get_member(member_id)
        member.borrow(Isbn(isbn), today)
        uow.commit()


# ==================== ADAPTER: technical details, outside ====================
class MemoryUnitOfWork:
    """Another adapter would use SQLAlchemy. The core wouldn't notice."""

    def __init__(self, members: dict[int, Member]) -> None:
        self.saved = members

    def __enter__(self) -> Self:
        self.working = copy.deepcopy(self.saved)
        return self

    def __exit__(self, *_: object) -> None:
        self.working = {}

    def get_member(self, member_id: int) -> Member:
        return self.working[member_id]

    def commit(self) -> None:
        self.saved = self.working


uow = MemoryUnitOfWork({1: Member(id=1)})
today = date(2026, 1, 10)
borrow_book(uow, 1, "9781449373320", today)
borrow_book(uow, 1, "9780135957059", today)
print("due:", uow.saved[1].loans[0].due, "| events:", len(uow.saved[1].events))
assert uow.saved[1].loans[0].due == date(2026, 1, 24)

for isbn in ("9780132350884", "123"):
    try:
        borrow_book(uow, 1, isbn, today)
        raise AssertionError("should be refused")
    except RuleBroken as error:
        print("refused:", error)
assert len(uow.saved[1].loans) == 2
