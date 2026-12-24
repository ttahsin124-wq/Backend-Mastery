"""A small layer-7 load balancer: least connections, health checks, retry on a dead server."""

import asyncio
from collections import Counter

import httpx2


class Backend:
    def __init__(self, name: str, delay: float) -> None:
        self.name, self.delay = name, delay
        self.alive, self.active = True, 0  # active = requests running now

    async def handle(self, request: httpx2.Request) -> httpx2.Response:
        """Pretends to be one server behind the balancer."""
        if not self.alive:
            raise httpx2.ConnectError("connection refused", request=request)
        if request.url.path == "/health":
            return httpx2.Response(200)
        await asyncio.sleep(self.delay)
        return httpx2.Response(200, text=self.name)


class LoadBalancer:
    def __init__(self, backends: list[Backend]) -> None:
        self.healthy = {backend.name: backend for backend in backends}
        self.all = backends
        self.clients = {
            backend.name: httpx2.AsyncClient(
                base_url="http://backend",
                transport=httpx2.MockTransport(backend.handle),
            )
            for backend in backends
        }

    async def check_health(self) -> None:
        for backend in self.all:
            try:
                (await self.clients[backend.name].get("/health")).raise_for_status()
                self.healthy[backend.name] = backend
            except httpx2.HTTPError:
                self.healthy.pop(backend.name, None)

    async def get(self, path: str) -> str:
        tried: set[str] = set()
        while candidates := [b for name, b in self.healthy.items() if name not in tried]:
            backend = min(candidates, key=lambda b: b.active)  # least connections
            backend.active += 1
            try:
                return (await self.clients[backend.name].get(path)).text
            except httpx2.ConnectError:  # nothing was sent, so trying another is safe
                tried.add(backend.name)
            finally:
                backend.active -= 1
        return "503"


async def main() -> None:
    fast, slow = Backend("fast", 0.01), Backend("slow", 0.05)
    balancer = LoadBalancer([fast, slow])

    async def user(requests: int) -> list[str]:
        return [await balancer.get("/") for _ in range(requests)]

    async def traffic() -> Counter[str]:
        results = await asyncio.gather(*(user(10) for _ in range(6)))
        return Counter(name for answers in results for name in answers)

    count = await traffic()
    print("both alive:  ", dict(count), "<- the fast server gets more work by itself")
    assert count["fast"] > count["slow"] and "503" not in count

    fast.alive = False
    count = await traffic()
    print("fast is dead:", dict(count), "<- users noticed nothing")
    assert count == {"slow": 60}

    await balancer.check_health()
    assert list(balancer.healthy) == ["slow"]  # no more useless tries
    fast.alive = True
    await balancer.check_health()
    assert len(balancer.healthy) == 2
    print("fast is back in the group")


asyncio.run(main())
