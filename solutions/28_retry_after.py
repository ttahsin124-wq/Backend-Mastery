"""Lesson 28: respect the Retry-After header."""

import asyncio
import random
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime, parsedate_to_datetime

import httpx2

LONGEST_WAIT = 30.0


def seconds_to_wait(response: httpx2.Response, attempt: int) -> float:
    header = response.headers.get("retry-after", "").strip()
    if header.isdecimal():  # form 1: "Retry-After: 5"
        return min(float(header), LONGEST_WAIT)
    try:  # form 2: "Retry-After: Wed, 21 Oct 2026 07:28:00 GMT"
        until = parsedate_to_datetime(header)
        return min(max((until - datetime.now(UTC)).total_seconds(), 0), LONGEST_WAIT)
    except (ValueError, TypeError):  # no header, or nonsense: our own backoff
        return random.uniform(0, min(0.1 * 2**attempt, LONGEST_WAIT))


async def get_with_retry(client: httpx2.AsyncClient, url: str, tries: int = 3) -> httpx2.Response:
    for attempt in range(1, tries + 1):
        response = await client.get(url)
        if response.status_code not in {429, 503} or attempt == tries:
            break
        wait = seconds_to_wait(response, attempt)
        print(f"status {response.status_code}, waiting {wait:.2f}s")
        await asyncio.sleep(wait)
    return response


async def main() -> None:
    answers = [
        httpx2.Response(429, headers={"Retry-After": "0"}),
        httpx2.Response(200),
    ]
    transport = httpx2.MockTransport(lambda _request: answers.pop(0))
    async with httpx2.AsyncClient(transport=transport) as client:
        assert (await get_with_retry(client, "https://example.com")).status_code == 200


asyncio.run(main())

in_ten_seconds = format_datetime(datetime.now(UTC) + timedelta(seconds=10), usegmt=True)
assert 8 < seconds_to_wait(httpx2.Response(503, headers={"Retry-After": in_ten_seconds}), 1) <= 10
assert seconds_to_wait(httpx2.Response(503, headers={"Retry-After": "99999"}), 1) == LONGEST_WAIT
assert 0 <= seconds_to_wait(httpx2.Response(503), 1) <= 0.2
# A real app that would have to wait very long should give up, or use a background job.
