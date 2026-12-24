"""Sell one ticket twice (the bug), fix it, then measure an index."""

import sqlite3
import time

db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("CREATE TABLE tickets (id INTEGER PRIMARY KEY, stock INTEGER NOT NULL)")
db.execute("INSERT INTO tickets VALUES (1, 1)")


def read_stock() -> int:
    return db.execute("SELECT stock FROM tickets WHERE id = 1").fetchone()[0]


# ---------- the bug: read, decide, write as separate steps ----------
seen_by_a = read_stock()
seen_by_b = read_stock()  # B reads before A has written
sold = 0
for seen in (seen_by_a, seen_by_b):
    if seen > 0:
        db.execute("UPDATE tickets SET stock = ? WHERE id = 1", (seen - 1,))
        sold += 1
print(f"BUG: there was 1 ticket and we sold {sold}")
assert sold == 2

# ---------- the fix: check and change in ONE statement ----------
db.execute("UPDATE tickets SET stock = 1 WHERE id = 1")
sold = 0
for _buyer in ("A", "B"):
    result = db.execute("UPDATE tickets SET stock = stock - 1 WHERE id = 1 AND stock > 0")
    sold += result.rowcount  # 1 = success, 0 = sold out
print(f"FIXED: there was 1 ticket and we sold {sold}")
assert sold == 1

# ---------- a transaction: all or nothing ----------
db.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
db.execute("INSERT INTO accounts VALUES (1, 300), (2, 0)")
try:
    db.execute("BEGIN")
    db.execute("UPDATE accounts SET balance = balance + 500 WHERE id = 2")  # works
    db.execute("UPDATE accounts SET balance = balance - 500 WHERE id = 1")  # breaks the CHECK
    db.execute("COMMIT")
except sqlite3.IntegrityError as error:
    db.execute("ROLLBACK")
    print("transfer cancelled:", error)
balances = db.execute("SELECT balance FROM accounts ORDER BY id").fetchall()
assert balances == [(300,), (0,)]  # the first update was undone too

# ---------- an index ----------
db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, amount INTEGER)")
db.execute("BEGIN")
db.executemany(
    "INSERT INTO orders (user_id, amount) VALUES (?, ?)",
    ((number % 5000, number) for number in range(200_000)),
)
db.execute("COMMIT")
QUERY = "SELECT count(*), sum(amount) FROM orders WHERE user_id = 77"


def measure(label: str) -> float:
    plan = db.execute("EXPLAIN QUERY PLAN " + QUERY).fetchone()[3]
    start = time.perf_counter()
    for _ in range(20):
        db.execute(QUERY).fetchone()
    milliseconds = (time.perf_counter() - start) * 1000 / 20
    print(f"{label}: {milliseconds:.3f} ms   plan: {plan}")
    return milliseconds


before = measure("without index")
db.execute("CREATE INDEX orders_user_id ON orders (user_id)")
after = measure("with index   ")
assert after < before
