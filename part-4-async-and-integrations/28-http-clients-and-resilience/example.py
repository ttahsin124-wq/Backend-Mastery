"""Timeout + retry with backoff and jitter + circuit breaker."""

import asyncio
import random
import time

import httpx2

RETRY_STATUS = {429, 502, 503, 504}


async def get_with_retry(client: httpx2.AsyncClient, url: str, tries: int = 4) -> httpx2.Response:
    for attempt in range(1, tries + 1):
        try:
            response = await client.get(url)
            if response.status_code not in RETRY_STATUS:
                response.raise_for_status()  # 400, 401, 404: retrying can't help
                return response
            problem = f"status {response.status_code}"
        except httpx2.TransportError as error:  # timeouts and connection problems
            problem = type(error).__name__
        if attempt == tries:
            raise ConnectionError(f"gave up after {tries} tries: {problem}")
        longest = 0.05 * 2**attempt  # grows: 0.1, 0.2, 0.4 (use larger numbers in real life)
        wait = random.uniform(0, longest)  # jitter
        print(f"   try {attempt}: {problem}, waiting {wait:.2f}s")
        await asyncio.sleep(wait)
    raise AssertionError("not reachable")


class CircuitOpen(Exception):
    pass


class CircuitBreaker:
    def __init__(self, max_failures: int = 3, pause: float = 0.2) -> None:
        self.max_failures, self.pause = max_failures, pause
        self.failures, self.opened_at = 0, 0.0

    async def call(self, function):
        if self.failures >= self.max_failures:
            if time.monotonic() - self.opened_at < self.pause:
                raise CircuitOpen("not even trying")
            # The pause is over: let this call through as a test (half-open).
        try:
            result = await function()
        except Exception:
            self.failures += 1
            self.opened_at = time.monotonic()
            raise
        self.failures = 0
        return result


async def main() -> None:
    calls = 0
    healthy = False

    def fake_server(request: httpx2.Request) -> httpx2.Response:
        nonlocal calls
        calls += 1
        if request.url.path == "/flaky":  # fails twice, then works
            if calls == 1:
                raise httpx2.ReadTimeout("too slow", request=request)
            return httpx2.Response(503 if calls == 2 else 200, json={"ok": True})
        if request.url.path == "/missing":
            return httpx2.Response(404)
        return httpx2.Response(200 if healthy else 500)

    async with httpx2.AsyncClient(
        base_url="https://api.example.com",
        timeout=httpx2.Timeout(5.0, connect=2.0),
        transport=httpx2.MockTransport(fake_server),  # remove this line for the real internet
    ) as client:
        print("1. temporary problems are retried")
        response = await get_with_retry(client, "/flaky")
        print("   worked after", calls, "calls:", response.json())
        assert calls == 3

        print("2. a 404 is not retried")
        calls = 0
        try:
            await get_with_retry(client, "/missing")
        except httpx2.HTTPStatusError as error:
            print("   failed at once with", error.response.status_code)
        assert calls == 1

        print("3. the circuit breaker stops useless calls")
        breaker, calls = CircuitBreaker(), 0

        async def risky():
            (await client.get("/broken")).raise_for_status()

        results = []
        for _ in range(10):
            try:
                await breaker.call(risky)
            except CircuitOpen:
                results.append("skipped")
            except httpx2.HTTPStatusError:
                results.append("failed")
        print("  ", results)
        assert calls == 3  # seven useless calls were saved

        healthy = True
        await asyncio.sleep(0.25)
        await breaker.call(risky)
        assert breaker.failures == 0
        print("   the service recovered and the circuit closed again")


asyncio.run(main())
