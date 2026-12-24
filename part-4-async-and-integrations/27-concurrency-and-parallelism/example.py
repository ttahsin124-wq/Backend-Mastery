"""Measure the difference instead of believing it."""

import asyncio
import time
from concurrent.futures import ProcessPoolExecutor


async def database_query(seconds: float = 0.1) -> None:
    await asyncio.sleep(seconds)  # pretends to wait for a database


async def one_by_one_or_together() -> None:
    start = time.perf_counter()
    for _ in range(5):
        await database_query()
    slow = time.perf_counter() - start

    start = time.perf_counter()
    async with asyncio.TaskGroup() as group:
        for _ in range(5):
            group.create_task(database_query())
    fast = time.perf_counter() - start
    print(f"5 queries one by one: {slow:.2f}s, together: {fast:.2f}s")
    assert fast < slow / 2


async def blocked_loop() -> None:
    """A tiny task wants to run every 10 ms. How long is its longest pause?"""

    async def longest_pause(work) -> float:
        pauses, running = [], True

        async def heartbeat():
            last = time.perf_counter()
            while running:
                await asyncio.sleep(0.01)
                now = time.perf_counter()
                pauses.append(now - last)
                last = now

        beat = asyncio.create_task(heartbeat())
        await asyncio.sleep(0.03)
        await work()
        await asyncio.sleep(0.03)
        running = False
        await beat
        return max(pauses)

    async def bad():
        time.sleep(0.3)  # noqa: ASYNC251 - blocking on purpose

    async def good():
        await asyncio.to_thread(time.sleep, 0.3)  # the same work in a thread

    frozen, smooth = await longest_pause(bad), await longest_pause(good)
    print(f"everyone else froze for: blocking {frozen:.2f}s, in a thread {smooth:.2f}s")
    assert frozen > 0.28 > smooth


async def semaphore() -> None:
    limit, active, most = asyncio.Semaphore(3), 0, 0

    async def polite_call():
        nonlocal active, most
        async with limit:
            active += 1
            most = max(most, active)
            await asyncio.sleep(0.01)
            active -= 1

    await asyncio.gather(*(polite_call() for _ in range(20)))
    print("20 calls, but at most", most, "at the same time")
    assert most == 3


async def race_condition() -> None:
    counter = 0
    lock = asyncio.Lock()

    async def add_unsafe():
        nonlocal counter
        value = counter  # read
        await asyncio.sleep(0)  # someone else runs here
        counter = value + 1  # write an old value + 1

    async def add_safe():
        async with lock:
            await add_unsafe()

    await asyncio.gather(*(add_unsafe() for _ in range(100)))
    unsafe, counter = counter, 0
    await asyncio.gather(*(add_safe() for _ in range(100)))
    print(f"100 additions: without lock = {unsafe}, with lock = {counter}")
    assert unsafe < 100 and counter == 100


def heavy_calculation(limit: int) -> int:
    return sum(number * number for number in range(limit))


if __name__ == "__main__":  # needed when you start other processes
    asyncio.run(one_by_one_or_together())
    asyncio.run(blocked_loop())
    asyncio.run(semaphore())
    asyncio.run(race_condition())

    jobs = [3_000_000] * 4
    start = time.perf_counter()
    expected = [heavy_calculation(job) for job in jobs]
    single = time.perf_counter() - start
    with ProcessPoolExecutor() as pool:
        start = time.perf_counter()
        assert list(pool.map(heavy_calculation, jobs)) == expected
        many = time.perf_counter() - start
    print(f"calculation: one process {single:.2f}s, several processes {many:.2f}s")
