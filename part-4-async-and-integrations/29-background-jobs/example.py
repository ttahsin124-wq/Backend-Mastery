"""A real job queue in one database table: retries, dead letters, idempotency."""

import json
import sqlite3

db = sqlite3.connect(":memory:", isolation_level=None)
db.executescript("""
CREATE TABLE jobs (
    id       INTEGER PRIMARY KEY,
    name     TEXT NOT NULL,
    payload  TEXT NOT NULL,
    status   TEXT NOT NULL DEFAULT 'waiting',   -- waiting, running, done, dead
    attempts INTEGER NOT NULL DEFAULT 0,
    error    TEXT
);
CREATE TABLE sent_receipts (order_id INTEGER PRIMARY KEY);
""")

MAX_ATTEMPTS = 3
HANDLERS = {}
sms_really_sent: list[int] = []
provider_is_down = 2  # the SMS provider fails for the first two calls


def job(function):
    HANDLERS[function.__name__] = function
    return function


def enqueue(name: str, **payload) -> int:
    cursor = db.execute(
        "INSERT INTO jobs (name, payload) VALUES (?, ?)", (name, json.dumps(payload))
    )
    return cursor.lastrowid


@job
def send_receipt(order_id: int) -> None:
    global provider_is_down
    already = db.execute("SELECT 1 FROM sent_receipts WHERE order_id = ?", (order_id,)).fetchone()
    if already:
        print(f"   order {order_id}: receipt was already sent, nothing to do")
        return
    if provider_is_down:
        provider_is_down -= 1
        raise ConnectionError("SMS provider is down")
    sms_really_sent.append(order_id)
    db.execute("INSERT INTO sent_receipts VALUES (?)", (order_id,))


@job
def broken_job() -> None:
    raise ValueError("this can never work")


def work_until_empty() -> None:
    while True:
        # Take one job and mark it in ONE statement, so two workers can't share it.
        row = db.execute("""
            UPDATE jobs SET status = 'running', attempts = attempts + 1
            WHERE id = (SELECT id FROM jobs WHERE status = 'waiting' ORDER BY id LIMIT 1)
            RETURNING id, name, payload, attempts
        """).fetchone()
        if row is None:
            return
        job_id, name, payload, attempts = row
        try:
            HANDLERS[name](**json.loads(payload))
        except Exception as error:  # a worker must survive every bad job
            status = "dead" if attempts >= MAX_ATTEMPTS else "waiting"
            db.execute("UPDATE jobs SET status=?, error=? WHERE id=?", (status, str(error), job_id))
            print(f"job {job_id} {name}: try {attempts} failed ({error}) -> {status}")
        else:
            db.execute("UPDATE jobs SET status='done', error=NULL WHERE id=?", (job_id,))
            print(f"job {job_id} {name}: done on try {attempts}")


enqueue("send_receipt", order_id=981)
enqueue("broken_job")
enqueue("send_receipt", order_id=981)  # the same job again: this WILL happen in real life
work_until_empty()

statuses = [row[0] for row in db.execute("SELECT status FROM jobs ORDER BY id")]
print("statuses:", statuses, "| SMS really sent:", sms_really_sent)
assert statuses == ["done", "dead", "done"]
assert sms_really_sent == [981]  # two jobs, one SMS
