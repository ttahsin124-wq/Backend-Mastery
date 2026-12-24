"""Lesson 27: 20 downloads one by one, and then 5 at a time.

A pretend server is used, so it works offline. For real pages, remove `transport=...`.
"""

import asyncio
import time

import httpx2

active = most_active = 0


async def pretend_server(_request: httpx2.Request) -> httpx2.Response:
    global active, most_active
    active += 1
    most_active = max(most_active, active)
    await asyncio.sleep(0.03)
    active -= 1
    return httpx2.Response(200, text="page")


async def main() -> None:
    urls = [f"https://example.com/{number}" for number in range(20)]
    limit = asyncio.Semaphore(5)

    async with httpx2.AsyncClient(transport=httpx2.MockTransport(pretend_server)) as client:
        start = time.perf_counter()
        for url in urls:
            await client.get(url)
        one_by_one = time.perf_counter() - start

        async def download(url: str) -> str:
            async with limit:
                return (await client.get(url)).text

        start = time.perf_counter()
        pages = await asyncio.gather(*(download(url) for url in urls))
        together = time.perf_counter() - start

    print(f"one by one {one_by_one:.2f}s, five at a time {together:.2f}s")
    assert len(pages) == 20 and most_active == 5
    assert together < one_by_one / 2


asyncio.run(main())
