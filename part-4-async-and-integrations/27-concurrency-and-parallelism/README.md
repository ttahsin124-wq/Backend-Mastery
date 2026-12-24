# 27 · Concurrency and parallelism

> **In one minute:** **Concurrency** is one cook handling several pots: while one boils, he stirs another. **Parallelism** is several cooks. Backends mostly *wait* (for databases, networks), so one cook goes a long way. Heavy calculation needs more cooks.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Concurrency:** একজন রাঁধুনি, কয়েকটা চুলা। একটা ফুটতে থাকলে অন্যটা নাড়ে। **Parallelism:** কয়েকজন রাঁধুনি।

Database বা network এর জন্য **অপেক্ষা** হলে `async` দারুণ। ভারী **হিসাব** হলে আলাদা process লাগে।

সবচেয়ে বড় ভুল: `async def` এর ভেতরে `time.sleep()` এর মতো আটকে রাখা কাজ। একমাত্র রাঁধুনি একটা চুলার সামনে দাঁড়িয়ে থাকলে বাকি সব পুড়ে যায়, মানে ওই worker এর সব request থেমে যায়।
</details>

🎥 Video 23

## First question: waiting or calculating?

| | IO-bound (waiting) | CPU-bound (calculating) |
|---|---|---|
| Examples | Database, API calls, files | Image resizing, PDF creation, encryption |
| More threads or async help? | ✅ | ❌ in normal Python |
| More processes help? | Wasteful | ✅ |

## Python's three tools

| Tool | For | Weak point |
|---|---|---|
| `asyncio` | Thousands of waiting jobs | One blocking call stops everything |
| Threads | Waiting inside ordinary blocking libraries | More memory each; shared data needs care |
| Processes | Calculation | Heavy to start; data must be copied |

**The GIL:** in standard Python only one thread runs Python code at a time, so threads don't speed up calculation. While waiting for IO the lock is released, so threads do help there. A special "free-threaded" build without the GIL exists, but most production systems still run the standard one.

## How async works

One thread runs an **event loop**. A function runs until `await`; there it says "wake me when the data is here" and the loop runs somebody else.

So nobody is interrupted by force. If a function never awaits, **nobody else runs**:

```python
@app.get("/bad")
async def bad():
    time.sleep(5)            # ❌ freezes every request in this worker

@app.get("/good")
async def good():
    await asyncio.sleep(5)   # ✅ others continue

@app.get("/also-good")
def also_good():
    time.sleep(5)            # ✅ plain def: FastAPI uses a thread
```

## Do several things at once

```python
async with asyncio.TaskGroup() as group:       # if one fails, the others are cancelled
    user = group.create_task(get_user(42))
    orders = group.create_task(get_orders(42))
```

**Always set a limit.** 10,000 calls at the same moment will knock over the other side:

```python
limit = asyncio.Semaphore(10)
async with limit: ...
```

## Race conditions

When two flows touch the same data, the result can depend on timing. With async this happens around every `await` between reading and writing. A `Lock` fixes it inside one process. With several servers you need the database (lesson 16) or a Redis lock.

## Example

[`example.py`](example.py) measures all of it: one-by-one versus together, a blocked loop, a semaphore, a race and processes.

## Exercise

Download 20 pages one by one and then with a semaphore of 5. Measure both.

Tried it yourself? → [Solution](../../solutions/27_limited_downloads.py)

## Check yourself

1. You make a report that needs 10 seconds of calculation inside `async def`. What happens to other users? What do you do?
2. Why don't threads speed up image resizing written in pure Python?

<details><summary>Answers</summary>

1. Everyone on that worker waits 10 seconds. Move it to a background job or a process pool.
2. The GIL lets only one thread run Python code at a time.
</details>

**Next:** [28 · HTTP clients and resilience](../28-http-clients-and-resilience/README.md)
