"""Lesson 61: an import that continues exactly where it stopped."""

import sqlite3
from itertools import islice

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE numbers (value INTEGER);          -- no UNIQUE: a repeated batch would be visible
CREATE TABLE imports (file TEXT PRIMARY KEY, lines_done INTEGER NOT NULL);
""")
FILE = [str(number) for number in range(1000)]


class Crash(Exception):
    pass


def run_import(name: str, crash_at: int | None = None, size: int = 100) -> None:
    db.execute("INSERT INTO imports VALUES (?, 0) ON CONFLICT DO NOTHING", (name,))
    db.commit()
    done = db.execute("SELECT lines_done FROM imports WHERE file = ?", (name,)).fetchone()[0]
    lines = islice(FILE, done, None)  # jump over the finished lines
    while batch := list(islice(lines, size)):
        with db:  # the rows and the progress: together or not at all
            db.executemany("INSERT INTO numbers VALUES (?)", [(int(line),) for line in batch])
            if crash_at is not None and done >= crash_at:
                raise Crash  # power failure after the rows, before the progress
            done += len(batch)
            db.execute("UPDATE imports SET lines_done = ? WHERE file = ?", (done, name))


try:
    run_import("a.csv", crash_at=300)
except Crash:
    count = db.execute("SELECT count(*) FROM numbers").fetchone()[0]
    print("crashed, saved so far:", count)
    assert count == 300  # the half-finished batch was rolled back

run_import("a.csv")
run_import("a.csv")  # already finished: does nothing
rows, different = db.execute("SELECT count(*), count(DISTINCT value) FROM numbers").fetchone()
print(f"{rows} rows, {different} different: nothing lost, nothing twice")
assert rows == different == 1000
db.close()
# Use a hash of the file's content as its name, so a changed file isn't mistaken for the old one.
