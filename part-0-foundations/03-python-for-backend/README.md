# 03 · Python for backend

> **In one minute:** You don't need all of Python. You need functions, dictionaries, classes, exceptions, type hints, decorators, context managers and `async`. FastAPI is built from exactly these.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Backend এর জন্য পুরো Python লাগে না। Function, dictionary, class, exception, type hint, decorator, `with`, `yield` আর `async` ভালো করে জানলেই চলবে, কারণ FastAPI এগুলো দিয়েই তৈরি।

দুটো নিয়ম সবসময় মনে রেখো: টাকার হিসাবে কখনো `float` নয় (পয়সায় integer বা `Decimal`), আর সময় সবসময় **UTC** তে save করবে, শুধু দেখানোর সময় বাংলাদেশের সময়ে বদলাবে।
</details>

If you have never programmed, first spend two or three weeks on the [official Python tutorial](https://docs.python.org/3/tutorial/) (chapters 3 to 9). Then come back.

## The parts you will use every day

**Type hints.** Python ignores them when running, but FastAPI and Pydantic read them to validate data and write documentation.

```python
def total(prices: list[float], discount: float | None = None) -> float: ...
```

`float | None` means "a float or nothing". `= None` makes it optional. They are two separate things.

**Dataclasses.** Small classes that hold data, without boilerplate.

**Exceptions.** Raise a specific one where the problem is found; catch it where you can do something useful about it.

```python
try:
    user = find_user(user_id)
except UserNotFound:
    ...        # good: you know what this means
# except Exception: pass   ← bad: hides every bug
```

**Decorators.** A function that wraps another function. `@app.get("/users")` is one.

**Context managers.** `with` guarantees cleanup, even after an error. Use it for files, connections, locks and transactions.

**Generators.** `yield` produces values one at a time, so you can process a huge file without loading it all. FastAPI also uses `yield` for "set up → use → clean up".

**async / await.** `await` means "I am waiting for something slow, so let others run". Lesson [27](../../part-4-async-and-integrations/27-concurrency-and-parallelism/README.md) explains this fully.

All of these are in [`example.py`](example.py), short and commented.

## Money: never use float

```python
>>> 0.1 + 0.2
0.30000000000000004
```

Store money as an integer number of the smallest unit (paisa, cents) or use `Decimal`.

## Time: always store UTC

```python
from datetime import UTC, datetime
datetime.now(UTC)      # good: knows its timezone
datetime.now()         # bad: a time with no timezone
```

Convert to `Asia/Dhaka` (or the user's zone) only when showing it.

## Project tools

| Tool | Job |
|---|---|
| `venv` + `pip` | Separate packages per project (`uv` is a much faster all-in-one alternative) |
| `ruff` | Finds mistakes and formats code |
| `mypy` | Checks that your type hints are true |
| `pytest` | Runs tests |

## Common mistakes

- **Mutable default argument:** `def add(item, items=[])` shares one list between all calls. Use `None` and create the list inside.
- **Installing packages globally**, so two projects fight over versions.
- **Naming your file `json.py` or `fastapi.py`.** Python then imports your file instead of the library.

## Exercise

Write a decorator `@retry(times=3)` that calls a function again if it raises `ConnectionError`. You will meet it again in lesson 28.

Tried it yourself? → [Solution](../../solutions/03_retry_decorator.py)

## Check yourself

1. What is the difference between `x: int | None` and `x: int | None = None`?
2. What does `with` give you that calling `.close()` doesn't?

<details><summary>Answers</summary>

1. Both accept `None`. Only the second may be left out.
2. It closes even when an exception happens in the middle.
</details>

**Next:** [04 · Terminal, Linux and Git](../04-terminal-linux-git/README.md)
