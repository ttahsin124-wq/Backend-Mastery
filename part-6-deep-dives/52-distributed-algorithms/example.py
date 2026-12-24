"""Consistent hashing, quorum, Lamport clock, Snowflake ids and a fencing token."""

import bisect
import hashlib
import threading
import time
from collections import Counter


def stable_hash(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8])


# ---------- consistent hashing ----------
class HashRing:
    def __init__(self, servers: list[str], virtual_nodes: int = 200) -> None:
        points = [
            (stable_hash(f"{server}#{number}"), server)
            for server in servers
            for number in range(virtual_nodes)
        ]
        self.points = sorted(points)
        self.hashes = [point for point, _server in self.points]

    def find(self, key: str) -> str:
        # The next server clockwise; after the last one, start again at 0.
        position = bisect.bisect(self.hashes, stable_hash(key)) % len(self.points)
        return self.points[position][1]


keys = [f"user:{number}" for number in range(10_000)]
ten, eleven = [f"cache-{n}" for n in range(10)], [f"cache-{n}" for n in range(11)]
simple = sum(stable_hash(key) % 10 != stable_hash(key) % 11 for key in keys)
old_ring, new_ring = HashRing(ten), HashRing(eleven)
ring = sum(old_ring.find(key) != new_ring.find(key) for key in keys)
print(f"one server added -> keys that move: modulo {simple / 100:.0f}%, ring {ring / 100:.0f}%")
assert simple > 8500 and ring < 1500
print("share per server:", sorted(Counter(map(old_ring.find, keys)).values()))

# ---------- quorum: N=3, W=2, R=2 ----------
replicas: list[tuple[int, str]] = [(1, "old")] * 3  # (version, value)
for number in (0, 1):  # W=2: the third server was not reachable
    replicas[number] = (2, "new")
for pair in ((0, 1), (0, 2), (1, 2)):  # whichever two servers we ask ...
    assert max(replicas[number] for number in pair)[1] == "new"  # ... one knows the news
assert replicas[2][1] == "old"  # R=1 could have hit this one
print("R + W > N: every read finds the newest value")


# ---------- Lamport clock ----------
class Process:
    def __init__(self) -> None:
        self.time = 0

    def send(self) -> int:
        self.time += 1
        return self.time

    def receive(self, message_time: int) -> int:
        self.time = max(self.time, message_time) + 1
        return self.time


fast, slow = Process(), Process()
fast.time = 40
sent = fast.send()
received = slow.receive(sent)
print(f"sent at {sent}, received at {received}: the cause is always smaller")
assert sent < received


# ---------- Snowflake id: 41 bits time | 10 bits machine | 12 bits counter ----------
class Snowflake:
    START = 1_767_225_600_000  # 2026-01-01 in milliseconds

    def __init__(self, machine: int) -> None:
        self.machine, self.last, self.counter = machine, -1, 0
        self.lock = threading.Lock()

    def new_id(self) -> int:
        with self.lock:
            now = max(time.time_ns() // 1_000_000, self.last)  # the clock may jump back
            self.counter = (self.counter + 1) % 4096 if now == self.last else 0
            if now == self.last and self.counter == 0:
                now += 1  # 4096 ids in this millisecond are used up
            self.last = now
            return (now - self.START) << 22 | self.machine << 12 | self.counter


one, two = Snowflake(machine=1), Snowflake(machine=2)
ids = [one.new_id() for _ in range(10_000)]
assert ids == sorted(set(ids))  # unique and in order
assert not set(ids) & {two.new_id() for _ in range(10_000)}
print("20,000 ids from two machines, no duplicates. Example:", ids[0])


# ---------- fencing token ----------
class Storage:
    highest_token = 0

    def write(self, token: int, text: str) -> str:
        if token < self.highest_token:
            return f"refused: {text}"
        self.highest_token = token
        return f"saved: {text}"


storage = Storage()
token_a = 33  # A gets the lock, and then its process freezes for a minute
token_b = 34  # the lock expired, so B gets it with the next number
print(storage.write(token_b, "from B"), "|", storage.write(token_a, "from A, too late"))
assert storage.write(token_a, "x").startswith("refused")
