"""Small structures for big questions: Bloom filter, HyperLogLog and geohash."""

import hashlib
import math


def hash64(text: str, seed: int = 0) -> int:
    return int.from_bytes(hashlib.blake2b(f"{seed}:{text}".encode(), digest_size=8).digest())


# ---------- Bloom filter ----------
class BloomFilter:
    def __init__(self, items: int, error: float) -> None:
        self.size = math.ceil(-items * math.log(error) / math.log(2) ** 2)
        self.hashes = max(1, round(self.size / items * math.log(2)))
        self.bits = bytearray(self.size // 8 + 1)

    def _positions(self, item: str) -> list[int]:
        return [hash64(item, seed) % self.size for seed in range(self.hashes)]

    def add(self, item: str) -> None:
        for position in self._positions(item):
            self.bits[position // 8] |= 1 << position % 8

    def __contains__(self, item: str) -> bool:
        return all(self.bits[p // 8] >> p % 8 & 1 for p in self._positions(item))


seen = BloomFilter(items=10_000, error=0.01)
for number in range(10_000):
    seen.add(f"user{number}")
assert all(f"user{number}" in seen for number in range(10_000))  # never a false "no"
wrong = sum(f"stranger{number}" in seen for number in range(10_000)) / 10_000
print(f"Bloom filter: {len(seen.bits) / 1000:.0f} kB, false 'maybe': {wrong:.2%}")
assert wrong < 0.02


# ---------- HyperLogLog ----------
class HyperLogLog:
    """Many zeros at the start of a hash are rare. Seeing them means: many items."""

    def __init__(self, power: int = 12) -> None:
        self.power, self.count = power, 1 << power
        self.registers = bytearray(self.count)

    def add(self, item: str) -> None:
        value = hash64(item)
        register = value >> 64 - self.power
        rest = value & (1 << 64 - self.power) - 1
        zeros = 64 - self.power - rest.bit_length() + 1
        self.registers[register] = max(self.registers[register], zeros)

    def estimate(self) -> int:
        alpha = 0.7213 / (1 + 1.079 / self.count)
        raw = alpha * self.count**2 / sum(2.0**-value for value in self.registers)
        empty = self.registers.count(0)
        if raw <= 2.5 * self.count and empty:  # better formula for small numbers
            raw = self.count * math.log(self.count / empty)
        return round(raw)


visitors = HyperLogLog()
for number in range(200_000):
    visitors.add(f"visitor{number % 50_000}")  # everybody comes four times
estimate = visitors.estimate()
print(f"HyperLogLog: really 50,000 different, estimate {estimate:,} with 4 kB")
assert abs(estimate - 50_000) / 50_000 < 0.06

# ---------- geohash ----------
LETTERS = "0123456789bcdefghjkmnpqrstuvwxyz"


def geohash(latitude: float, longitude: float, length: int = 6) -> str:
    """Halve the map again and again, longitude and latitude in turn."""
    lat, lon = [-90.0, 90.0], [-180.0, 180.0]
    number = 0
    for step in range(length * 5):
        area, value = (lon, longitude) if step % 2 == 0 else (lat, latitude)
        middle = sum(area) / 2
        number = number << 1 | (value >= middle)
        area[0 if value >= middle else 1] = middle
    return "".join(LETTERS[number >> 5 * i & 31] for i in reversed(range(length)))


def kilometres(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    half = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * 6371 * math.asin(math.sqrt(half))


places = {
    "Shahbag": (23.7381, 90.3957),
    "Dhaka University": (23.7340, 90.3928),
    "Sylhet": (24.8949, 91.8687),
}
for name, place in places.items():
    distance = kilometres(places["Shahbag"], place)
    print(f"   {geohash(*place)}  {name}, {distance:.1f} km from Shahbag")
assert geohash(57.64911, 10.40744, 11) == "u4pruydqqvj"  # the well-known test value
assert geohash(*places["Shahbag"])[:4] == geohash(*places["Dhaka University"])[:4]

west, east = (23.7, 89.99999), (23.7, 90.00001)  # two metres apart, on a cell border
print(f"   {geohash(*west)} and {geohash(*east)} are {kilometres(west, east) * 1000:.0f} m apart!")
assert geohash(*west)[:2] != geohash(*east)[:2]  # so search the neighbouring cells too
