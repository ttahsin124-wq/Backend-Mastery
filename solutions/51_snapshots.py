"""Lesson 51: a snapshot after every 100 events makes loading fast."""

from dataclasses import dataclass

EVERY = 100


@dataclass(frozen=True)
class Snapshot:
    version: int  # number of events that are included
    balance: int


class Store:
    def __init__(self) -> None:
        self.events: list[int] = []  # positive = deposit, negative = withdrawal
        self.snapshot = Snapshot(0, 0)
        self.events_read = 0

    def load_balance(self) -> int:
        newer = self.events[self.snapshot.version :]
        self.events_read = len(newer)
        return self.snapshot.balance + sum(newer)

    def append(self, amount: int) -> None:
        self.events.append(amount)
        if len(self.events) - self.snapshot.version >= EVERY:
            self.snapshot = Snapshot(len(self.events), self.load_balance())


store = Store()
for number in range(1_050):
    store.append(10 if number % 2 == 0 else -4)

balance = store.load_balance()
print(f"{len(store.events)} events, only {store.events_read} read, balance {balance}")
assert balance == sum(store.events)
assert store.events_read == 50

# A snapshot is only a cache. It can be thrown away and calculated again,
# and it MUST be, when the calculation itself changes.
store.snapshot = Snapshot(0, 0)
assert store.load_balance() == balance
