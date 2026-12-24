# 24 · Testing with pytest

> **In one minute:** Tests let you change code without fear. Test the **behaviour** a user or another program depends on, not the private details inside. A test that never fails when the code is wrong is worth nothing.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Test থাকলে নির্ভয়ে code বদলানো যায়, কিছু ভাঙলে সাথে সাথে জানা যায়। ভেতরের খুঁটিনাটি নয়, **ফলাফল** পরীক্ষা করো।

**Coverage** বলে কোন লাইন *চলেছে*, ঠিক ফল দিয়েছে কিনা তা বলে না। ১০০% coverage তেও bug থাকতে পারে।

সীমানায় bug বেশি থাকে: ৯৯৯, ১০০০, ১০০১ তিনটাই test করো। SMS বা payment এর জায়গায় নকল (**fake**) দাও। Bug পেলে আগে test লেখো, তারপর ঠিক করো।
</details>

🎥 Video 27

## Three sizes

| Kind | Tests | Speed | How many |
|---|---|---|---|
| **Unit** | One function or rule | Milliseconds | Many |
| **Integration** | Your code + real database / HTTP layer | Slower | A good number |
| **End to end** | The whole system like a user | Slow, fragile | Few, for the most important paths |

For an API, the best value is often tests that call the endpoint with a real test database.

## pytest basics

```python
def test_total_includes_discount():
    # Arrange
    cart = Cart(prices=[100, 200])
    # Act
    total = cart.total(discount=0.1)
    # Assert
    assert total == 270
```

- Files `test_*.py`, functions `test_*`, plain `assert`
- **Fixtures** prepare things and clean up with `yield`
- **`parametrize`** runs one test with many inputs
- **`pytest.raises`** expects an error
- `conftest.py` holds fixtures shared by a folder

```bash
pytest                     # all
pytest -k login -x         # names containing "login"; stop at the first failure
pytest --lf                # only the ones that failed last time
pytest --cov=app --cov-branch --cov-report=term-missing      # pytest-cov
```

## Coverage (pytest-cov): useful and misleading

Coverage tells you which lines **ran**, not which were **checked**. 100% coverage with no `assert` proves nothing. Use it to *find untested parts*, especially branches such as error handling. Don't chase the number.

## Test doubles

| Name | What it does |
|---|---|
| **Stub** | Returns a fixed answer |
| **Fake** | A simple working version (in-memory repository) |
| **Mock** | Also checks *how* it was called |

Replace what is slow, costs money or isn't yours: payments, SMS, the clock. Don't mock your own business logic, or you'll test the mock.

In FastAPI: `app.dependency_overrides[get_sms] = lambda: FakeSms()`.

For outgoing HTTP: `httpx2.MockTransport` (used in lesson 28).

## The database in tests

Use the same database as production, for example PostgreSQL in Docker or the `testcontainers` package. SQLite is convenient but behaves differently in details such as locking and types. Give each test a clean state, for instance by rolling back a transaction.

## TDD: test first

**Red** (write a failing test) → **Green** (simplest code that passes) → **Refactor** (clean up). It works very well for rules and bug fixes. **For every bug: first write the test that shows it, then fix it.**

## Common mistakes

- Tests that depend on order or on each other
- `sleep()` in tests. Control the clock instead.
- Only the happy path. Also test: empty, zero, negative, too long, duplicate, not logged in, someone else's object.
- Ignoring a "flaky" test that fails sometimes. Soon nobody trusts any test.

## Example

```bash
pytest part-3-production-quality/24-testing -v
pytest part-3-production-quality/24-testing --cov=part-3-production-quality/24-testing --cov-branch
```

See [`shop.py`](shop.py) and [`test_shop.py`](test_shop.py).

## Exercise

Change `>=` to `>` in `shop.py` and run the tests. Does one fail? This is **mutation testing** by hand, and it shows whether your tests are really watching.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-24)

## Check yourself

1. Coverage is 95% and a bug reached production. How is that possible?
2. Why override a dependency instead of patching a function by its import path?

<details><summary>Answers</summary>

1. The lines ran, but no test checked that behaviour or that input.
2. It doesn't depend on how the code is organised inside, so it survives refactoring.
</details>

**Next:** [25 · Logging and observability](../25-logging-and-observability/README.md)
