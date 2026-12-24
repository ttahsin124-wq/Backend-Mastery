"""Lesson 30: sign an event and send it, with retries."""

import asyncio
import hashlib
import hmac
import json
import time

import httpx2

SECRET = b"one secret for each customer"


def sign(timestamp: int, body: bytes) -> str:
    return hmac.new(SECRET, f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()


async def send_webhook(client: httpx2.AsyncClient, url: str, event: dict, tries: int = 4) -> bool:
    body = json.dumps(event).encode()  # make the bytes ONCE, then sign and send the same bytes
    for attempt in range(1, tries + 1):
        timestamp = int(time.time())  # a new time and signature for each try, but the same id
        headers = {
            "Content-Type": "application/json",
            "X-Timestamp": str(timestamp),
            "X-Signature": sign(timestamp, body),
        }
        try:
            response = await client.post(url, content=body, headers=headers)
            if response.is_success:
                return True
            print(f"try {attempt}: status {response.status_code}")
        except httpx2.TransportError as error:
            print(f"try {attempt}: {type(error).__name__}")
        if attempt < tries:
            await asyncio.sleep(0.01 * 2**attempt)  # real life: minutes, then hours
    return False  # now tell the customer


received = []


def customer(request: httpx2.Request) -> httpx2.Response:
    expected = sign(int(request.headers["x-timestamp"]), request.content)
    assert hmac.compare_digest(expected, request.headers["x-signature"])
    received.append(json.loads(request.content)["id"])
    return httpx2.Response(200 if len(received) == 3 else 500)


async def main() -> None:
    transport = httpx2.MockTransport(customer)
    # Don't follow redirects: they could lead to an internal address (SSRF).
    async with httpx2.AsyncClient(transport=transport, follow_redirects=False) as client:
        event = {"id": "evt_1", "type": "order.paid", "order_id": 981}
        assert await send_webhook(client, "https://customer.example.com/hook", event)
    assert received == ["evt_1"] * 3  # the same id, so the customer can ignore repeats
    print("delivered on try 3")


asyncio.run(main())
