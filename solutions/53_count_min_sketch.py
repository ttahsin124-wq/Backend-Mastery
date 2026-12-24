"""Lesson 53: find frequent words with a small, fixed amount of memory."""

import hashlib
import random
from collections import Counter


class CountMinSketch:
    def __init__(self, width: int = 1000, depth: int = 5) -> None:
        self.width = width
        self.rows = [[0] * width for _ in range(depth)]

    def _cells(self, item: str) -> list[tuple[list[int], int]]:
        digest = hashlib.blake2b(item.encode(), digest_size=4 * len(self.rows)).digest()
        return [
            (row, int.from_bytes(digest[4 * i : 4 * i + 4]) % self.width)
            for i, row in enumerate(self.rows)
        ]

    def add(self, item: str) -> int:
        for row, column in self._cells(item):
            row[column] += 1
        return self.count(item)

    def count(self, item: str) -> int:
        # Others can only ADD to a counter, so the smallest is the closest to the truth.
        return min(row[column] for row, column in self._cells(item))


random.seed(1)
popular = {"tea": 5000, "rice": 4000, "fish": 3000, "oil": 2000, "salt": 1500}
stream = [word for word, count in popular.items() for _ in range(count)]
stream += [f"rare{random.randrange(20_000)}" for _ in range(20_000)]
random.shuffle(stream)

sketch = CountMinSketch()
top: dict[str, int] = {}  # we remember only five words
for word in stream:
    top[word] = sketch.add(word)
    if len(top) > 5:
        del top[min(top, key=top.__getitem__)]

print("found:", sorted(top.items(), key=lambda item: -item[1]))
assert set(top) == set(popular)
truth = Counter(stream)
assert all(sketch.count(word) >= truth[word] for word in truth)  # never too low
assert all(sketch.count(word) - truth[word] < 100 for word in popular)
