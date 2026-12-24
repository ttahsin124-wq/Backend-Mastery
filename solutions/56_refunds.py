"""Lesson 56: partial refunds, never too much, safe against a double click."""

import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE payments (
    id TEXT PRIMARY KEY, amount INTEGER NOT NULL,
    refunded INTEGER NOT NULL DEFAULT 0 CHECK (refunded BETWEEN 0 AND amount)
);
CREATE TABLE refunds (key TEXT PRIMARY KEY, payment_id TEXT, amount INTEGER CHECK (amount > 0));
CREATE TABLE entries (reference TEXT, account TEXT, amount INTEGER);
INSERT INTO payments (id, amount) VALUES ('p1', 1000);
""")


def refund(key: str, payment_id: str, amount: int) -> str:
    try:
        with db:  # all of it or nothing
            db.execute("INSERT INTO refunds VALUES (?, ?, ?)", (key, payment_id, amount))
            # One statement checks and changes, so two refunds can't both see "enough left".
            changed = db.execute(
                "UPDATE payments SET refunded = refunded + ? WHERE id = ? AND refunded + ? <= amount",
                (amount, payment_id, amount),
            ).rowcount
            if not changed:
                raise ValueError("more than what is left")
            rows = [(key, "customer", amount), (key, "provider", -amount)]
            db.executemany("INSERT INTO entries VALUES (?, ?, ?)", rows)
            return "refunded"
    except sqlite3.IntegrityError:
        old = db.execute("SELECT payment_id, amount FROM refunds WHERE key = ?", (key,)).fetchone()
        if old == (payment_id, amount):
            return "already done"
        raise
    # Afterwards a background job sends it to the provider, with the same key.


assert refund("r1", "p1", 300) == "refunded"
assert refund("r1", "p1", 300) == "already done"  # double click
assert refund("r2", "p1", 700) == "refunded"
try:
    refund("r3", "p1", 1)
    raise AssertionError("refunded more than was paid")
except ValueError as error:
    print("refused:", error)
assert db.execute("SELECT refunded FROM payments").fetchone() == (1000,)
assert db.execute("SELECT SUM(amount), COUNT(*) FROM entries").fetchone() == (0, 4)
assert db.execute("SELECT COUNT(*) FROM refunds").fetchone() == (2,)  # r3 was rolled back too
print("two refunds, exact books")
db.close()
