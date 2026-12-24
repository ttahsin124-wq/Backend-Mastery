"""Cursor pagination and idempotency keys: two things that separate juniors from seniors."""

import base64
import json
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Query, Response
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()
POSTS = [{"id": number, "text": f"post {number}"} for number in range(1, 8)]


# ---------- cursor pagination ----------
def encode_cursor(last_id: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"id": last_id}).encode()).decode()


def decode_cursor(cursor: str) -> int:
    try:
        return int(json.loads(base64.urlsafe_b64decode(cursor))["id"])
    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(400, "Invalid cursor") from error


@app.get("/posts")
def list_posts(after: str | None = None, limit: Annotated[int, Query(ge=1, le=100)] = 3):
    newest_first = sorted(POSTS, key=lambda post: -post["id"])
    if after:
        last_id = decode_cursor(after)
        newest_first = [post for post in newest_first if post["id"] < last_id]
    page = newest_first[: limit + 1]  # take one extra to learn if there is more
    has_more = len(page) > limit
    page = page[:limit]
    return {"items": page, "next": encode_cursor(page[-1]["id"]) if has_more else None}


# ---------- idempotency key ----------
class PaymentIn(BaseModel):
    amount: int  # in paisa, never a float


SAVED: dict[str, tuple[PaymentIn, dict]] = {}
CHARGES: list[int] = []


@app.post("/payments", status_code=201)
def pay(data: PaymentIn, response: Response, idempotency_key: Annotated[str, Header()]):
    if idempotency_key in SAVED:
        old_request, old_result = SAVED[idempotency_key]
        if old_request != data:
            raise HTTPException(422, "This key was already used for a different payment")
        response.status_code = 200
        return old_result
    CHARGES.append(data.amount)  # the money moves here, exactly once
    result = {"payment_id": len(CHARGES), "amount": data.amount}
    SAVED[idempotency_key] = (data, result)
    return result


client = TestClient(app)

cursor, seen = None, []
while True:
    page = client.get("/posts", params={"after": cursor} if cursor else {}).json()
    seen += [post["id"] for post in page["items"]]
    POSTS.append({"id": 100 + len(seen), "text": "new post arrives while we scroll"})
    cursor = page["next"]
    if cursor is None:
        break
print("seen while scrolling:", seen)
assert seen == [7, 6, 5, 4, 3, 2, 1]  # nothing repeated, nothing lost

headers = {"Idempotency-Key": "abc-123"}
first = client.post("/payments", json={"amount": 50000}, headers=headers)
retry = client.post("/payments", json={"amount": 50000}, headers=headers)
print("first:", first.json(), "| retry:", retry.json(), "| real charges:", len(CHARGES))
assert first.json() == retry.json() and len(CHARGES) == 1
