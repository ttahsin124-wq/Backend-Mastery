# 57 · Advanced testing: property-based, contract, load, chaos

> **In one minute:** Normal tests check the cases you thought of. **Property-based** tests search for cases you didn't. **Contract** tests keep two services compatible. **Load** and **chaos** tests show what happens on a bad day, before that day comes.

<details><summary><b>বাংলায় সহজ করে</b></summary>

সাধারণ test এ তুমি নিজে উদাহরণ দাও: ২+২=৪। **Property-based test** এ তুমি নিয়মটা বলো ("ভাগ করা টাকার যোগফল সবসময় মোট টাকার সমান"), আর computer শত শত অদ্ভুত উদাহরণ বানিয়ে নিয়ম ভাঙার চেষ্টা করে। ভাঙতে পারলে সবচেয়ে **ছোট** উদাহরণটা দেখায়।

**Load test:** বিয়ের আগে রান্নাঘর ৫০০ জনের রান্না সামলাতে পারবে কিনা দেখা।

**Chaos test:** ইচ্ছা করে একটা চুলা বন্ধ করে দেখা বাকি রান্না চলে কিনা। আগে test system এ, ছোট করে।
</details>

## Property-based testing (Hypothesis)

```python
@given(st.integers(min_value=0), st.integers(min_value=1, max_value=50))
def test_split_is_exact(amount, people):
    assert sum(split(amount, people)) == amount
```

Hypothesis tries many inputs, and when it finds a failure it **shrinks** it to the simplest one.

Good properties:
- **Round trip:** `decode(encode(x)) == x`
- **Something never changes:** the sum of a ledger is 0
- **Twice is the same as once:** cleaning, idempotent operations
- **Compare with a simple, slow version**
- **Never crashes:** any text → 422, never 500 (this is **fuzzing**)

**Stateful testing** runs random *sequences* of actions, which finds bugs like "cancel, then pay, then cancel".

For APIs, **Schemathesis** reads your OpenAPI file and tries strange requests by itself. It's one of the best values for little work.

## Contract testing

Service A uses B. Unit tests with fakes still pass when B renames a field, because the fake doesn't know.

- **Consumer-driven contracts** (Pact): A writes down what it needs, and B's CI checks it.
- Simpler: compare B's old and new OpenAPI file in CI, and stop on breaking changes.

## The real database in tests

```python
with PostgresContainer("postgres:18") as postgres:      # package: testcontainers
    engine = create_engine(postgres.get_connection_url())
```

For speed, start it once per session and roll back a transaction after each test.

**Race conditions** need a test too: start two threads with a `Barrier`, so both begin at the same moment, and check that only one wins.

## Load testing

```javascript
// k6 run load.js
import http from 'k6/http';
import { check } from 'k6';
export const options = {
  scenarios: { steady: { executor: 'constant-arrival-rate', rate: 100, timeUnit: '1s',
                         duration: '5m', preAllocatedVUs: 200 } },
  thresholds: { http_req_failed: ['rate<0.01'], http_req_duration: ['p(95)<300'] },
};
export default function () {
  check(http.get('https://staging.example.com/tasks'), { ok: (r) => r.status === 200 });
}
```

Use a constant **arrival rate**. If each virtual user waits for an answer before sending the next request, a slow server gets *less* load, and the result looks better than the truth.

**Locust** does the same in Python.

## Chaos engineering

1. Say what "normal" looks like (for example 99.9% success).
2. Form a hypothesis: "if Redis dies, we're slower but still correct".
3. Break it in **staging**, on a small scale, with a stop button.
4. Fix what surprised you.

Begin with simple things: stop Redis, add 2 seconds to the database, fill the disk, let a certificate expire.

## Snapshot, mutation and smoke tests

- **Snapshot:** compare with a saved result. Easy to write, easy to accept wrongly.
- **Mutation** (`mutmut`): changes your code and checks that a test fails
- **Smoke:** three or four requests right after a deployment

## Example

[`example.py`](example.py): Hypothesis finds a real bug in code that looks right, plus fuzzing an API and a race-condition test.

## Exercise

Write a property test for the `slugify` function in the solution's header: only `a-z`, `0-9` and `-`; no `-` at either end; twice = once.

Tried it yourself? → [Solution](../../solutions/57_slugify_properties.py)

## Check yourself

1. Which property would you test for a JSON export and import?
2. Why is a test with 100% fakes risky between two services?

<details><summary>Answers</summary>

1. The round trip: `import(export(x)) == x`.
2. The fake repeats what you *believe* about the other service, not what it really does.
</details>

**Next:** [58 · Reliability and incidents](../58-reliability-and-incidents/README.md)
