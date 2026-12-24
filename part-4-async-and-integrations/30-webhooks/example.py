"""Receive a webhook safely: signature, age, duplicates."""

import hashlib
import hmac
import json
import time
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.testclient import TestClient

SECRET = b"shared-with-the-payment-provider"
MAX_AGE_SECONDS = 300

app = FastAPI()
seen_events: set[str] = set()  # real app: a table with a UNIQUE event id
jobs: list[dict] = []  # real app: the queue from lesson 29


def sign(timestamp: int, body: bytes) -> str:
    return hmac.new(SECRET, f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()


@app.post("/webhooks/payments")
async def receive(
    request: Request,
    x_timestamp: Annotated[int, Header()],
    x_signature: Annotated[str, Header()],
):
    body = await request.body()  # the raw bytes, exactly as they were sent

    if not hmac.compare_digest(sign(x_timestamp, body), x_signature):
        raise HTTPException(401, "Bad signature")
    if abs(time.time() - x_timestamp) > MAX_AGE_SECONDS:
        raise HTTPException(401, "Message is too old")

    event = json.loads(body)  # only now do we trust it enough to read it
    if event["id"] in seen_events:
        return {"status": "already received"}  # still 200, so the sender stops
    seen_events.add(event["id"])
    jobs.append(event)  # do the slow work later
    return {"status": "accepted"}


client = TestClient(app)


def send(event: dict, *, timestamp: int | None = None, signature: str | None = None, body=None):
    timestamp = timestamp or int(time.time())
    original = json.dumps(event).encode()
    headers = {
        "X-Timestamp": str(timestamp),
        "X-Signature": signature or sign(timestamp, original),
    }
    return client.post("/webhooks/payments", content=body or original, headers=headers)


paid = {"id": "evt_1", "type": "payment.paid", "amount": 50000}
cheaper = json.dumps(paid | {"amount": 1}).encode()

print("real message:     ", send(paid).json())
print("same one again:   ", send(paid).json())
print("invented signature:", send(paid, signature="0" * 64).status_code)
print("changed amount:   ", send(paid, body=cheaper).status_code)
print("one hour old:     ", send(paid, timestamp=int(time.time()) - 3600).status_code)

assert len(jobs) == 1  # five requests, one real job
assert send(paid, signature="0" * 64).status_code == 401
assert send(paid, body=cheaper).status_code == 401
assert send(paid, timestamp=int(time.time()) - 3600).status_code == 401
