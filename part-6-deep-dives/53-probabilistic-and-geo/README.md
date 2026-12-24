# 53 · Probabilistic and geo data structures

> **In one minute:** If you accept a small, known error, you can answer "have I seen this?" or "how many different visitors?" for billions of items with a few kilobytes. And if you turn a map into cells, "who is near me?" becomes a normal index search.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Bloom filter:** দারোয়ান যে বলতে পারে "এই লোক **নিশ্চিতভাবে** আগে আসেনি" বা "**হয়তো** এসেছে"। "না" বললে ১০০% ঠিক, "হ্যাঁ" বললে মাঝে মাঝে ভুল। কিন্তু তার খুব ছোট একটা খাতা লাগে।

**HyperLogLog:** লাখ লাখ মানুষের নাম না লিখেও আন্দাজ করা কতজন **আলাদা** মানুষ এসেছে, সামান্য ভুলসহ।

**Geohash:** দেশের ম্যাপকে ছোট ছোট ঘরে ভাগ করা, প্রতি ঘরের একটা code। কাছাকাছি জায়গার code এর শুরুটা প্রায়ই একই। Pathao বা Uber এর "কাছের গাড়ি" খোঁজার মূল ভাবনা এটাই।
</details>

## Bloom filter: "definitely not" or "maybe"

A row of bits. Each item switches on a few bits chosen by hash functions. Are all its bits on? → maybe. One is off? → **definitely not** seen.

- Never a false "no"; sometimes a false "yes"
- About 10 bits for each item give roughly 1% false "yes"
- You can't delete (a **counting Bloom** or **cuckoo filter** can)

**Used for:** skipping useless disk reads (Cassandra, RocksDB), "is this username taken?" before asking the database, crawlers: "have I seen this URL?".

## HyperLogLog: how many different?

Counting unique visitors exactly means remembering all of them. HyperLogLog looks at the rarest hash pattern so far; rare patterns mean many different items. Redis uses at most 12 kB with a standard error of 0.81%:

```
PFADD visitors:2026-01-10 user1 user2
PFCOUNT visitors:2026-01-10
PFMERGE visitors:week visitors:2026-01-10 visitors:2026-01-11
```

## Count-min sketch: how often?

A small table of counters that finds the most frequent items in a stream. It may count too high, never too low.

**Reservoir sampling:** keep a fair random sample of 1,000 events from a stream of unknown length.

## "Who is near me?"

A normal index sorts by one dimension; a map has two.

| Way | Idea | Used by |
|---|---|---|
| **Geohash** | Cells with text codes; common beginning = near | Redis (a similar encoding) |
| **Quadtree** | Split a square into four when it's too full | Maps, games |
| **R-tree** | Boxes inside boxes | PostGIS |
| **H3 / S2** | Hexagons / cells on a sphere | Uber / Google |

⚠️ Two neighbours can be on different sides of a cell border, so **always search the 8 surrounding cells too**, and then calculate the real distance.

In practice:
```sql
-- PostGIS: within 2 km, nearest first
SELECT name FROM shops
WHERE ST_DWithin(location, ST_MakePoint(90.4125, 23.8103)::geography, 2000)
ORDER BY location <-> ST_MakePoint(90.4125, 23.8103)::geography LIMIT 20;
```
(The longitude comes **first**.) For moving drivers use Redis: `GEOADD` and `GEOSEARCH`, because positions change every few seconds.

## Example

[`example.py`](example.py): a Bloom filter with a measured error, HyperLogLog, and geohash with the neighbour problem.

## Exercise

Write a count-min sketch, and find the five most frequent words in a stream.

Tried it yourself? → [Solution](../../solutions/53_count_min_sketch.py)

## Check yourself

1. A Bloom filter says "maybe" for a username. What do you do?
2. Why aren't equal beginnings of two geohashes a complete test for "near"?

<details><summary>Answers</summary>

1. Ask the database. When it says "no", you've saved that question.
2. Two close points on both sides of a cell border can have quite different codes.
</details>

**Next:** [54 · Enterprise login](../54-enterprise-login/README.md)
