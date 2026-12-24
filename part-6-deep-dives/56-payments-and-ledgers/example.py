"""A double-entry ledger, a safe webhook, exact splitting and reconciliation."""

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
CREATE TABLE payments (
    id TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK (amount > 0),
    currency TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending'
);
CREATE TABLE transactions (id INTEGER PRIMARY KEY, reference TEXT NOT NULL UNIQUE);
CREATE TABLE entries (
    transaction_id INTEGER NOT NULL REFERENCES transactions(id),
    account TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK (amount <> 0)     -- paisa; plus or minus
);
CREATE TRIGGER no_update BEFORE UPDATE ON entries
BEGIN SELECT RAISE(ABORT, 'entries never change'); END;
CREATE TRIGGER no_delete BEFORE DELETE ON entries
BEGIN SELECT RAISE(ABORT, 'entries never change'); END;
""")


def post(reference: str, entries: dict[str, int]) -> None:
    """Must be called inside a transaction. The reference is UNIQUE: it can't happen twice."""
    if sum(entries.values()) != 0:
        raise ValueError(f"{reference}: money appeared or disappeared: {sum(entries.values())}")
    tx = db.execute("INSERT INTO transactions (reference) VALUES (?)", (reference,)).lastrowid
    db.executemany("INSERT INTO entries VALUES (?, ?, ?)", [(tx, a, n) for a, n in entries.items()])


def balance(account: str) -> int:
    query = "SELECT COALESCE(SUM(amount), 0) FROM entries WHERE account = ?"
    return db.execute(query, (account,)).fetchone()[0]


def on_webhook(payment_id: str, amount: int, currency: str) -> str:
    """The signature was already checked (lesson 30)."""
    with db:
        row = db.execute(
            "SELECT amount, currency FROM payments WHERE id = ?", (payment_id,)
        ).fetchone()
        if row != (amount, currency):
            return "ALARM: amount or currency is different"
        changed = db.execute(
            "UPDATE payments SET status = 'succeeded' WHERE id = ? AND status = 'pending'",
            (payment_id,),
        ).rowcount
        if not changed:
            return "seen before"
        post(f"payment:{payment_id}", {"provider": amount, "customer:42": -amount})
        fee = amount * 185 // 10_000
        post(f"fee:{payment_id}", {"fees": fee, "provider": -fee})
        return "booked"


with db:
    db.execute("INSERT INTO payments (id, amount, currency) VALUES ('p1', 100000, 'BDT')")
print("cheater pays 1 taka:", on_webhook("p1", 100, "BDT"))
print("webhook:", on_webhook("p1", 100_000, "BDT"), "| again:", on_webhook("p1", 100_000, "BDT"))
print("provider owes us", balance("provider"), "| fees", balance("fees"))
assert balance("provider") == 98_150 and balance("fees") == 1_850
assert db.execute("SELECT SUM(amount) FROM entries").fetchone()[0] == 0  # always!

for problem in (
    lambda: post("bug", {"a": 100, "b": -99}),
    lambda: db.execute("UPDATE entries SET amount = 5"),
):
    try:
        problem()
        raise AssertionError("should be refused")
    except (ValueError, sqlite3.IntegrityError) as error:
        print("refused:", error)


# ---------- split without losing a paisa ----------
def split(amount: int, people: int) -> list[int]:
    each, rest = divmod(amount, people)
    return [each + 1] * rest + [each] * (people - rest)


assert split(10_000, 3) == [3334, 3333, 3333] and sum(split(10_000, 3)) == 10_000

# ---------- reconciliation ----------
ours = {"p1": 100_000, "p2": 5_000, "p4": 700}
theirs = {"p1": 100_000, "p3": 9_000, "p4": 650}
report = {
    "missing here (lost webhook?)": sorted(theirs.keys() - ours.keys()),
    "missing there (bug or fraud?)": sorted(ours.keys() - theirs.keys()),
    "different amount": sorted(k for k in ours.keys() & theirs.keys() if ours[k] != theirs[k]),
}
print("reconciliation:", report)
assert list(report.values()) == [["p3"], ["p2"], ["p4"]]
db.close()
