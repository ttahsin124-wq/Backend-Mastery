"""Lesson 12: one mixed function, split into three layers."""

import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

db = sqlite3.connect(":memory:", check_same_thread=False)
db.executescript("""
CREATE TABLE loans (member_id INTEGER, book_id INTEGER);
INSERT INTO loans VALUES (1, 10), (1, 11), (1, 12);
""")

# BEFORE: SQL, a rule and HTTP in one place.
#
# @app.post("/loans")
# def borrow(member_id: int, book_id: int):
#     count = db.execute("SELECT count(*) FROM loans WHERE member_id = ?", ...)
#     if count >= 3:
#         raise HTTPException(409, "...")
#     db.execute("INSERT INTO loans ...")


class LoanRepository:  # knows SQL, knows no rules
    def count(self, member_id: int) -> int:
        query = "SELECT count(*) FROM loans WHERE member_id = ?"
        return db.execute(query, (member_id,)).fetchone()[0]

    def add(self, member_id: int, book_id: int) -> None:
        with db:
            db.execute("INSERT INTO loans VALUES (?, ?)", (member_id, book_id))


class TooManyLoans(Exception):
    pass


class LoanService:  # knows the rule, knows no SQL and no HTTP
    MAX_LOANS = 3

    def __init__(self, repository: LoanRepository) -> None:
        self.repository = repository

    def borrow(self, member_id: int, book_id: int) -> None:
        if self.repository.count(member_id) >= self.MAX_LOANS:
            raise TooManyLoans(f"at most {self.MAX_LOANS} books at a time")
        self.repository.add(member_id, book_id)


app = FastAPI()


@app.post("/loans", status_code=201)  # knows HTTP, and nothing else
def borrow(member_id: int, book_id: int):
    try:
        LoanService(LoanRepository()).borrow(member_id, book_id)
    except TooManyLoans as error:
        raise HTTPException(409, str(error)) from error


client = TestClient(app)
assert client.post("/loans?member_id=2&book_id=10").status_code == 201
assert client.post("/loans?member_id=1&book_id=13").status_code == 409


class FakeRepository(LoanRepository):  # the rule can be tested without a database
    def count(self, member_id: int) -> int:
        return 3


try:
    LoanService(FakeRepository()).borrow(1, 1)
    raise AssertionError("should be refused")
except TooManyLoans:
    print("three layers work")
db.close()
