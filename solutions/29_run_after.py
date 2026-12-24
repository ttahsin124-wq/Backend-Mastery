"""Lesson 29: every failed try waits longer than the one before."""

import sqlite3

db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("""
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY, name TEXT, status TEXT DEFAULT 'waiting',
    attempts INTEGER DEFAULT 0, run_after REAL DEFAULT 0
)""")
MAX_ATTEMPTS = 4


def take_job(now: float) -> tuple | None:
    return db.execute(
        """UPDATE jobs SET status = 'running', attempts = attempts + 1
           WHERE id = (SELECT id FROM jobs WHERE status = 'waiting' AND run_after <= ?
                       ORDER BY run_after, id LIMIT 1)
           RETURNING id, attempts""",
        (now,),
    ).fetchone()


def job_failed(job_id: int, attempts: int, now: float) -> None:
    if attempts >= MAX_ATTEMPTS:
        db.execute("UPDATE jobs SET status = 'dead' WHERE id = ?", (job_id,))
        return
    wait = 10 * 2 ** (attempts - 1)  # 10, 20, 40 seconds
    db.execute(
        "UPDATE jobs SET status = 'waiting', run_after = ? WHERE id = ?", (now + wait, job_id)
    )


# `now` is a parameter, so the test needs no sleep(): we simply move the clock.
db.execute("INSERT INTO jobs (name) VALUES ('send_sms')")
tried_at = []
for second in range(200):
    job = take_job(second)
    if job:
        tried_at.append(second)
        job_failed(*job, now=second)

print("tried at second:", tried_at)
assert tried_at == [0, 10, 30, 70]
assert db.execute("SELECT status FROM jobs").fetchone() == ("dead",)
db.close()
