"""Lesson 42: new behaviour is ADDED. No existing function is edited."""

from collections import defaultdict
from collections.abc import Callable

# ----- existing code, unchanged -----
FEES: dict[str, Callable[[int], int]] = {"cash": lambda amount: 0}
handlers: dict[str, list[Callable[..., None]]] = defaultdict(list)


def fee(method: str, amount: int) -> int:
    return FEES[method](amount)


def publish(event: str, **data: int) -> None:
    for handler in handlers[event]:
        handler(**data)


# ----- the new file -----
def rocket_fee(amount: int) -> int:
    return amount * 15 // 1000  # 1.5% with integers, never with 0.015


FEES["rocket"] = rocket_fee

points: dict[int, int] = defaultdict(int)


def add_loyalty_points(user_id: int, amount: int) -> None:
    points[user_id] += amount // 10_000  # one point for each 100 taka


handlers["order_paid"].append(add_loyalty_points)

assert fee("rocket", 100_000) == 1500
publish("order_paid", user_id=1, amount=250_000)
assert points[1] == 25
print("a new method and a new handler, with zero edits in the old code")
