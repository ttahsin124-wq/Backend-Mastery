"""Lesson 52: twice the memory = twice as many points on the ring."""

import bisect
import hashlib
from collections import Counter


def stable_hash(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8])


class WeightedRing:
    def __init__(self, weights: dict[str, int], points_per_weight: int = 300) -> None:
        self.points = sorted(
            (stable_hash(f"{server}#{number}"), server)
            for server, weight in weights.items()
            for number in range(weight * points_per_weight)
        )
        self.hashes = [point for point, _server in self.points]

    def find(self, key: str) -> str:
        return self.points[bisect.bisect(self.hashes, stable_hash(key)) % len(self.points)][1]


ring = WeightedRing({"small-1": 1, "small-2": 1, "big": 2})
share = Counter(ring.find(f"user:{number}") for number in range(20_000))
print({server: f"{count / 200:.0f}%" for server, count in share.items()})
assert 0.44 < share["big"] / 20_000 < 0.56  # about half
assert 0.20 < share["small-1"] / 20_000 < 0.30
