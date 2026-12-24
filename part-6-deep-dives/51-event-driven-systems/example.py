"""A mini Kafka, and a bank account that is built from its events."""

import zlib
from collections import defaultdict
from dataclasses import dataclass


# ==================== a log with partitions ====================
class Topic:
    def __init__(self, partitions: int) -> None:
        self.partitions: list[list[tuple[str, str]]] = [[] for _ in range(partitions)]
        self.offsets: dict[str, list[int]] = defaultdict(lambda: [0] * partitions)

    def publish(self, key: str, value: str) -> None:
        # crc32 is the same on every computer; Python's hash() is not.
        number = zlib.crc32(key.encode()) % len(self.partitions)
        self.partitions[number].append((key, value))

    def read(self, group: str) -> list[tuple[str, str]]:
        """Reads everything new for this group and saves its position."""
        news = []
        for number, log in enumerate(self.partitions):
            news += log[self.offsets[group][number] :]
            self.offsets[group][number] = len(log)
        return news

    def lag(self, group: str) -> int:
        return sum(len(log) for log in self.partitions) - sum(self.offsets[group])


topic = Topic(partitions=3)
for order in ("order-1", "order-2", "order-3"):
    for step in ("created", "paid", "shipped"):
        topic.publish(key=order, value=step)

billing = topic.read("billing")
for order in ("order-1", "order-2", "order-3"):
    assert [value for key, value in billing if key == order] == ["created", "paid", "shipped"]
print("billing got", len(billing), "events; every order is in the right sequence")

assert topic.read("billing") == []  # its position was remembered
assert topic.lag("analytics") == 9
assert len(topic.read("analytics")) == 9  # another group reads the same events
topic.offsets["billing"] = [0, 0, 0]  # there was a bug: read everything again
assert len(topic.read("billing")) == 9
print("two groups, own positions, and reading again is possible")


# ==================== event sourcing ====================
@dataclass(frozen=True)
class Event:
    type: str
    amount: int


class Account:
    def __init__(self, history: list[Event]) -> None:
        self.balance = 0
        self.version = 0
        self.new: list[Event] = []
        for event in history:
            self._apply(event)

    def _apply(self, event: Event) -> None:
        """Only calculates. It must never refuse something that already happened."""
        self.balance += event.amount if event.type == "deposited" else -event.amount
        self.version += 1

    def withdraw(self, amount: int) -> None:
        if amount > self.balance:  # the rule is checked BEFORE the event exists
            raise ValueError("not enough money")
        self._record(Event("withdrawn", amount))

    def deposit(self, amount: int) -> None:
        self._record(Event("deposited", amount))

    def _record(self, event: Event) -> None:
        self._apply(event)
        self.new.append(event)


store: list[Event] = []


def save(account: Account) -> None:
    if account.version - len(account.new) != len(store):
        raise RuntimeError("somebody else was faster")  # optimistic locking (lesson 16)
    store.extend(account.new)
    account.new.clear()


account = Account(store)
account.deposit(500)
account.withdraw(120)
save(account)
print("balance from events:", Account(store).balance, "| history:", store)
assert Account(store).balance == 380
assert Account(store[:1]).balance == 500  # how was it yesterday?

first, second = Account(store), Account(store)
first.withdraw(300)
second.withdraw(300)
save(first)
try:
    save(second)
    raise AssertionError("money was spent twice")
except RuntimeError as error:
    print("second withdrawal refused:", error)

# ---------- CQRS: a separate, simple table only for reading ----------
statement = {"in": 0, "out": 0}
for event in store:
    statement["in" if event.type == "deposited" else "out"] += event.amount
assert statement == {"in": 500, "out": 420}
