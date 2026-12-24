"""Four patterns, the Python way."""

from collections import defaultdict
from collections.abc import Callable
from typing import Protocol

# ---------- STRATEGY: a dictionary of functions ----------
FEES: dict[str, Callable[[int], int]] = {
    "cash": lambda amount: 0,
    "bkash": lambda amount: amount * 185 // 10_000,  # 1.85%, in paisa
    "card": lambda amount: amount * 2 // 100 + 500,
}


def fee(method: str, amount: int) -> int:
    if method not in FEES:
        raise ValueError(f"unknown payment method {method}")
    return FEES[method](amount)  # a new method needs no change here


print("fees for 1000 taka:", {method: fee(method, 100_000) for method in FEES})
assert fee("bkash", 100_000) == 1850

# ---------- OBSERVER: tell everybody who is interested ----------
handlers: dict[str, list[Callable[..., None]]] = defaultdict(list)
messages: list[str] = []


def on(event: str) -> Callable:
    def register(function: Callable[..., None]) -> Callable[..., None]:
        handlers[event].append(function)
        return function

    return register


def publish(event: str, **data: object) -> None:
    for handler in handlers[event]:
        handler(**data)


@on("order_paid")
def send_receipt(order_id: int) -> None:
    messages.append(f"receipt for {order_id}")


@on("order_paid")
def tell_warehouse(order_id: int) -> None:
    messages.append(f"pack order {order_id}")


# ---------- STATE: the allowed moves, written down once ----------
MOVES = {
    "pending": {"paid", "cancelled"},
    "paid": {"shipped", "refunded"},
    "shipped": {"delivered"},
}


class Order:
    def __init__(self, order_id: int) -> None:
        self.id, self.status = order_id, "pending"

    def move_to(self, new: str) -> None:
        if new not in MOVES.get(self.status, set()):
            raise ValueError(f"can't go from {self.status} to {new}")
        self.status = new
        publish(f"order_{new}", order_id=self.id)


order = Order(981)
order.move_to("paid")
print(messages)
assert messages == ["receipt for 981", "pack order 981"]
order.move_to("shipped")
try:
    order.move_to("cancelled")
    raise AssertionError("must be impossible")
except ValueError as error:
    print("refused:", error)


# ---------- DECORATOR: same interface, extra behaviour ----------
class Products(Protocol):
    def get(self, product_id: int) -> str: ...


class DatabaseProducts:
    reads = 0

    def get(self, product_id: int) -> str:
        self.reads += 1
        return f"product {product_id}"


class CachedProducts:
    """Also a `Products`, so nobody notices the difference."""

    def __init__(self, inner: Products) -> None:
        self.inner, self.saved = inner, {}

    def get(self, product_id: int) -> str:
        if product_id not in self.saved:
            self.saved[product_id] = self.inner.get(product_id)
        return self.saved[product_id]


database = DatabaseProducts()
products: Products = CachedProducts(database)
assert products.get(7) == products.get(7) == "product 7"
assert database.reads == 1
print("asked twice, read once")
