"""Hypothesis finds a bug, fuzzes an API, and two threads fight for one ticket."""

import sqlite3
import tempfile
import threading

from fastapi import FastAPI
from fastapi.testclient import TestClient
from hypothesis import given, settings
from hypothesis import strategies as st
from pydantic import BaseModel, Field


# ---------- 1. code that looks right ----------
def split_wrong(amount: int, people: int) -> list[int]:
    return [round(amount / people)] * people


def split(amount: int, people: int) -> list[int]:
    each, rest = divmod(amount, people)
    return [each + 1] * rest + [each] * (people - rest)


assert sum(split_wrong(100, 4)) == 100  # a normal test: everything seems fine!

amounts = st.integers(min_value=0, max_value=10**15)
groups = st.integers(min_value=1, max_value=50)


@settings(database=None)
@given(amounts, groups)
def check_wrong(amount: int, people: int) -> None:
    assert sum(split_wrong(amount, people)) == amount


@settings(database=None)
@given(amounts, groups)
def check_right(amount: int, people: int) -> None:
    parts = split(amount, people)
    assert sum(parts) == amount
    assert max(parts) - min(parts) <= 1  # and it is fair


try:
    check_wrong()
    raise SystemExit("Hypothesis should have found the bug")
except AssertionError as error:
    print("found a bug:", " ".join(error.__notes__[0].split()))
check_right()
print("the integer version passed every try")

# ---------- 2. fuzzing: strange input must never cause a 500 ----------
app = FastAPI()


class Order(BaseModel):
    product: str = Field(max_length=50)
    quantity: int = Field(ge=1, le=100)


@app.post("/orders")
def create(order: Order) -> int:
    return 1000 // order.quantity


client = TestClient(app, raise_server_exceptions=False)
json_values = st.recursive(
    st.none()
    | st.booleans()
    | st.integers()
    | st.floats(allow_nan=False, allow_infinity=False)
    # JSON can't carry half of a character pair (a "surrogate")
    | st.text(st.characters(exclude_categories=["Cs"])),
    lambda inner: st.lists(inner, max_size=3) | st.dictionaries(st.text("abc"), inner, max_size=3),
    max_leaves=5,
)


@settings(max_examples=150, deadline=None, database=None)
@given(product=json_values, quantity=json_values)
def fuzz(product: object, quantity: object) -> None:
    response = client.post("/orders", json={"product": product, "quantity": quantity})
    assert response.status_code in (200, 422)


fuzz()
print("150 strange requests, no 500")

# ---------- 3. a race: both buyers start at exactly the same moment ----------
path = tempfile.mkdtemp() + "/tickets.db"
with sqlite3.connect(path) as setup:
    setup.execute("CREATE TABLE tickets (stock INTEGER)")
    setup.execute("INSERT INTO tickets VALUES (1)")
setup.close()

barrier = threading.Barrier(8)
winners: list[int] = []


def buy(buyer: int) -> None:
    connection = sqlite3.connect(path, timeout=10)
    barrier.wait()  # everyone waits here until all eight are ready
    with connection:
        result = connection.execute("UPDATE tickets SET stock = stock - 1 WHERE stock > 0")
        if result.rowcount == 1:
            winners.append(buyer)
    connection.close()


threads = [threading.Thread(target=buy, args=(number,)) for number in range(8)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("8 buyers, 1 ticket, winners:", len(winners))
assert len(winners) == 1
