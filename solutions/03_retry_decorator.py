"""Lesson 03: @retry(times=3) calls a function again after a ConnectionError."""

from collections.abc import Callable
from functools import wraps


def retry(times: int) -> Callable:
    # Three levels: retry(times) -> decorator(function) -> wrapper(arguments)
    def decorator(function: Callable) -> Callable:
        @wraps(function)  # keeps the original name and docstring
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return function(*args, **kwargs)
                except ConnectionError:
                    if attempt == times:
                        raise  # the last try: let the caller see the real error

        return wrapper

    return decorator


calls = 0


@retry(times=3)
def works_on_third_try() -> str:
    global calls
    calls += 1
    if calls < 3:
        raise ConnectionError
    return "ok"


@retry(times=3)
def has_a_bug() -> None:
    global calls
    calls += 1
    raise ValueError("a bug is not a network problem")


assert works_on_third_try() == "ok" and calls == 3
assert works_on_third_try.__name__ == "works_on_third_try"

calls = 0
try:
    has_a_bug()
except ValueError:
    assert calls == 1  # other errors are not repeated
print("retry works")
