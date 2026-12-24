# 18 · Caching with Redis

> **In one minute:** A cache keeps the answer to an expensive question so you needn't ask again. Reading it is easy. Knowing **when the saved answer is no longer true** is the hard part.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Cache হলো বারবার লাগা জিনিস হাতের কাছে রাখা। প্রতিবার গুদামে না গিয়ে টেবিলে রাখা কপি দেখা।

কঠিন অংশ হলো কপিটা **কখন পুরোনো হয়ে গেল** বোঝা। দুটো নিয়ম: সবসময় মেয়াদ (**TTL**) দাও, আর আসল data বদলালে কপিটা মুছে দাও।

**Stampede:** জনপ্রিয় কপির মেয়াদ শেষ, আর ১০০০ জন একসাথে গুদামে দৌড়াল। সমাধান: একজন যাবে, বাকিরা অপেক্ষা করবে।
</details>

🎥 Video 13

## Where caches live

Browser → CDN (servers near the user) → your app's memory → **Redis** → the database's own cache.

The closer to the user, the faster it is, and the harder it is to delete something wrong.

**Redis** is a separate server that keeps data in memory. All your workers share it. (**Valkey** is an open-source fork that works almost the same way.)

## Cache-aside: the pattern you'll use most

```mermaid
flowchart LR
    A[Need product 7] --> B{In Redis?}
    B -->|yes: hit| C[Return it]
    B -->|no: miss| D[Read database]
    D --> E[Save in Redis with a TTL]
    E --> C
```

| Pattern | How | Note |
|---|---|---|
| **Cache-aside** | App fills the cache on a miss | Default choice |
| **Write-through** | Write to cache and database together | Fresh cache, slower writes |
| **Write-behind** | Write to cache now, database later | Fast, but a crash can lose data |

## Keeping it true

1. **TTL (time to live):** the entry disappears after, say, 60 seconds. Always set one, as a safety net.
2. **Delete on change:** after updating the database, delete the key. Delete it *after* the commit, and delete rather than update, because two updates can arrive in the wrong order.

Ask the business: "Is it OK if this is one minute old?" For a product description, yes. For a payment, no.

## Three famous failures

| Name | What happens | Fix |
|---|---|---|
| **Stampede** | A popular key expires and 1,000 requests hit the database together | Let one request rebuild while the others wait (a lock) |
| **Penetration** | Repeated requests for things that don't exist | Cache "not found" briefly |
| **Avalanche** | Thousands of keys expire in the same second | Add a random amount to each TTL |

**One detail about locks.** The example simply deletes its lock at the end. If the work takes longer than the lock lives, you could delete a lock that already belongs to somebody else. Real code stores a random value in the lock and deletes it only if the value is still its own. `redis-py` does this for you with `cache.lock(...)`.

**And if Redis is down?** The app should be slower, not broken. Catch the error and read the database.

## Redis can do more

| Structure | Use |
|---|---|
| String + `INCR` | Counters, rate limits |
| Hash | One object with fields |
| List / Stream | Simple queue / event log |
| Set | Unique visitors |
| Sorted set | Leaderboards, sliding-window rate limit |
| Pub/Sub | Send a message to all workers (lesson 31) |

When memory is full, Redis follows its eviction policy. For a pure cache choose `allkeys-lru` (remove the least recently used).

## What to cache

Good: read often, changed rarely, expensive to compute. Bad: different for every request, or must always be exact.

**Privacy bug to remember:** if the answer depends on the user, the key must contain the user. `cart:{user_id}`, never `cart`.

## Example

[`example.py`](example.py) uses `fakeredis`, which behaves like Redis inside Python. For a real server, change one line to `redis.Redis(host="localhost")`.

## Exercise

Add a `GET /top-products` endpoint cached for 30 seconds, and clear it when a sale is made.

Tried it yourself? → [Solution](../../solutions/18_top_products.py)

## Check yourself

1. Why add randomness to a TTL?
2. After updating a product, why delete the cache key instead of writing the new value?

<details><summary>Answers</summary>

1. So keys don't all expire at once and overload the database.
2. Two updates may write to the cache in the wrong order and leave old data there. A delete makes the next reader fetch the truth.
</details>

**Next:** [19 · Full-text search](../19-search/README.md)
