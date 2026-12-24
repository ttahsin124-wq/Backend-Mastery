"""The Python features that FastAPI is built from."""

import asyncio
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import Decimal
from functools import wraps


# 1. Dataclass: a small class that holds data
@dataclass
class Product:
    name: str
    price: Decimal


# 2. Your own exception: says exactly what went wrong
class ProductNotFound(Exception):
    pass


PRODUCTS = {1: Product("Tea", Decimal("20.50")), 2: Product("Rice", Decimal("80.00"))}


def get_product(product_id: int) -> Product:
    if product_id not in PRODUCTS:
        raise ProductNotFound(f"no product with id {product_id}")
    return PRODUCTS[product_id]


# 3. Decorator: this is how `@app.get("/path")` works inside
ROUTES: dict[str, Callable] = {}


def route(path: str) -> Callable:
    def register(function: Callable) -> Callable:
        @wraps(function)
        def wrapper(*args, **kwargs):
            print(f"-> calling {path}")
            return function(*args, **kwargs)

        ROUTES[path] = wrapper
        return wrapper

    return register


@route("/hello")
def hello() -> str:
    return "Hello!"


# 4. Context manager: cleanup always happens
@contextmanager
def fake_connection() -> Iterator[str]:
    print("open connection")
    try:
        yield "connection"
    finally:
        print("close connection")


# 5. Generator: one value at a time, so memory stays small
def read_rows(count: int) -> Iterator[int]:
    for number in range(count):
        yield number * 2


# 6. Async: two waits of 0.1 s together take about 0.1 s, not 0.2 s
async def slow_call(name: str) -> str:
    await asyncio.sleep(0.1)
    return name


async def main() -> float:
    start = time.perf_counter()
    print(await asyncio.gather(slow_call("users"), slow_call("orders")))
    return time.perf_counter() - start


if __name__ == "__main__":
    print(get_product(1))
    try:
        get_product(99)
    except ProductNotFound as error:
        print("handled:", error)

    print(ROUTES["/hello"]())

    try:
        with fake_connection():
            raise ValueError("something broke")
    except ValueError:
        print("the connection was still closed")

    assert sum(read_rows(5)) == 20
    assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")

    elapsed = asyncio.run(main())
    print(f"two waits took {elapsed:.2f}s")
    assert elapsed < 0.19
