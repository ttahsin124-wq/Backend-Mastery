"""Containers that change slow code into fast code."""

import heapq
import time
from collections import OrderedDict
from collections.abc import Callable
from graphlib import CycleError, TopologicalSorter


def milliseconds(function: Callable[[], object]) -> float:
    start = time.perf_counter()
    function()
    return (time.perf_counter() - start) * 1000


# ---------- list or set? ----------
numbers = list(range(20_000))
as_set = set(numbers)
wanted = range(19_000, 21_000)
slow = milliseconds(lambda: [n for n in wanted if n in numbers])
fast = milliseconds(lambda: [n for n in wanted if n in as_set])
print(f"2000 lookups: list {slow:.0f} ms, set {fast:.2f} ms")
assert fast < slow / 10


# ---------- LRU cache: throw away what wasn't used for the longest time ----------
class LruCache:
    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.items: OrderedDict[str, object] = OrderedDict()

    def get(self, key: str) -> object | None:
        if key not in self.items:
            return None
        self.items.move_to_end(key)  # now it is the newest
        return self.items[key]

    def put(self, key: str, value: object) -> None:
        self.items[key] = value
        self.items.move_to_end(key)
        if len(self.items) > self.capacity:
            self.items.popitem(last=False)  # the oldest goes


cache = LruCache(2)
cache.put("tea", 1)
cache.put("rice", 2)
cache.get("tea")  # used again, so "rice" is now the oldest
cache.put("oil", 3)
print("in the cache:", list(cache.items))
assert cache.get("rice") is None and cache.get("tea") == 1

# ---------- priority queue: the most urgent job first ----------
jobs: list[tuple[int, int, str]] = []
for number, (priority, name) in enumerate(
    [(5, "newsletter"), (1, "password reset"), (5, "report")]
):
    heapq.heappush(jobs, (priority, number, name))  # the number keeps equal ones in order
order = [heapq.heappop(jobs)[2] for _ in range(3)]
print("order of work:", order)
assert order == ["password reset", "newsletter", "report"]

# ---------- top 3 without sorting everything ----------
sales = {"tea": 50, "rice": 90, "oil": 70, "salt": 10, "fish": 85}
assert heapq.nlargest(3, sales, key=sales.__getitem__) == ["rice", "fish", "oil"]

# ---------- graph: in which order must things start? ----------
needs = {"api": {"database", "redis"}, "worker": {"redis"}, "proxy": {"api"}}
start_order = list(TopologicalSorter(needs).static_order())
print("start order:", start_order)
assert start_order.index("database") < start_order.index("api") < start_order.index("proxy")
try:
    list(TopologicalSorter({"a": {"b"}, "b": {"a"}}).static_order())
    raise AssertionError("should find the circle")
except CycleError:
    print("a needs b and b needs a: found")
