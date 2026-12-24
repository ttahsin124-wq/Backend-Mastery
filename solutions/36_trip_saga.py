"""Lesson 36: a saga. If the car fails, the hotel and the flight are cancelled."""

from collections.abc import Callable
from dataclasses import dataclass

history: list[str] = []


@dataclass
class Step:
    name: str
    do: Callable[[], None]
    undo: Callable[[], None]


class TripFailed(Exception):
    pass


def run_saga(steps: list[Step]) -> None:
    done: list[Step] = []
    for step in steps:
        try:
            step.do()
            done.append(step)
        except Exception as error:
            for finished in reversed(done):  # undo in the opposite order
                finished.undo()
            raise TripFailed(f"{step.name} failed: {error}") from error


def step(name: str, works: bool = True) -> Step:
    def do() -> None:
        if not works:
            raise ConnectionError("no cars left")
        history.append(f"book {name}")

    return Step(name, do, undo=lambda: history.append(f"cancel {name}"))


run_saga([step("flight"), step("hotel"), step("car")])
assert history == ["book flight", "book hotel", "book car"]

history.clear()
try:
    run_saga([step("flight"), step("hotel"), step("car", works=False)])
except TripFailed as error:
    print(error, "->", history)
assert history == ["book flight", "book hotel", "cancel hotel", "cancel flight"]

# What is missing for real life:
# 1. Save the progress in a database after each step. A crash must not forget the bookings.
# 2. Retry `undo` until it works, so it must be idempotent. If it never works, alert a person.
# 3. After a timeout, the failed step may have happened anyway, so cancel that one too.
