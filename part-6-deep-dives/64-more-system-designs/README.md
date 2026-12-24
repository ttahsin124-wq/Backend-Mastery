# 64 · Ten more system designs

> **In one minute:** Each system has **one hard core**. Find it first, solve it, and the rest is normal backend work. Try each one yourself for 30 minutes with the method of lesson 40 before you read.

<details><summary><b>বাংলায় সহজ করে</b></summary>

প্রতিটি বড় system এর একটা **আসল কঠিন জায়গা** থাকে। WhatsApp এ সেটা হলো offline মানুষের কাছে message পৌঁছানো। Uber এ হলো চলন্ত গাড়ির মধ্যে কাছেরটা খোঁজা। Ticket booking এ হলো একই seat দুজনকে না দেওয়া।

Interview এ সব কিছু বলার চেষ্টা কোরো না। আগে প্রশ্ন করো, কঠিন জায়গাটা ধরো, দু-তিনটা উপায় বলো, আর কেন একটা বেছে নিলে সেটা বোঝাও।
</details>

## 1. News feed (Facebook, Instagram)

**Hard core:** build the feed when writing or when reading?

| | Fan-out on write | Fan-out on read |
|---|---|---|
| How | A new post is copied into every follower's feed (Redis list) | Collect the posts when the feed is opened |
| Good | Reading is instant | Writing is cheap |
| Bad | A star with 50 million followers | Slow reading |

**Answer:** a mix. Write for normal people, read for stars, and join both when showing. Store only post ids in the feed; cursor pagination.

## 2. Chat (WhatsApp)

**Hard core:** order and delivery to people who are offline.

WebSocket servers + a table "user → which server" in Redis + a message store. The server gives each message an increasing number per conversation. The client says "my last one was 57" and gets the rest. Offline → push notification. A client-made message id stops duplicates. ✓ sent, ✓✓ delivered, read = small events. Large groups: write the message once, and let the readers' devices fetch it.

## 3. Ride sharing (Uber, Pathao)

**Hard core:** find near drivers whose position changes every few seconds.

Positions go into memory (Redis geo or H3 cells), not into the main database. Search the cell and its neighbours, then sort by *driving time*. Offer the ride to one driver with a time limit; an atomic state change (`WHERE status = 'free'`) prevents two rides. The trip itself is a **state machine** in PostgreSQL. Divide by city.

## 4. Video (YouTube)

**Hard core:** uploading large files and showing them anywhere.

Presigned multipart upload → event → queue → many workers convert to several sizes, cut in pieces of a few seconds (HLS/DASH) → object storage → **CDN**. The player chooses the quality for each piece. View counts: collect events and add them in groups, not one `UPDATE` per view.

## 5. File sync (Dropbox)

**Hard core:** send only what changed, and handle conflicts.

Cut files into blocks and name each by its **hash**. Only new blocks are uploaded, and equal blocks are stored once. The metadata database knows: file → version → list of blocks. Two people changed it at once → keep both ("conflicted copy"). A long-lived connection tells other devices.

## 6. Shared documents (Google Docs)

**Hard core:** two people type in the same place.

**Operational transformation** (a server puts operations in order and adjusts them) or **CRDTs** (every letter has an id, so all merge to the same result, also offline). WebSocket per document, an operation log plus snapshots, and cursors of others as short-lived messages that are never stored.

## 7. Distributed job scheduler (cron for everybody)

**Hard core:** every job runs, although machines die.

Table `jobs(next_run_at, ...)` with an index. Several schedulers take due rows with `FOR UPDATE SKIP LOCKED`, put them into a queue and calculate the next time. Workers hold a **lease** and extend it with heartbeats; when a lease ends, somebody else takes the job. At least once → idempotent jobs. "Every day at 00:00" means everyone at once, so add jitter.

## 8. Web crawler

**Hard core:** politeness, and not visiting the same page a million times.

A **frontier** with one queue for each domain and a waiting time between requests; respect `robots.txt`. Seen URLs: a Bloom filter first, then the database. Equal content: compare hashes (SimHash for *similar* pages). Beware of endless calendars: limit the depth. Protect yourself from internal addresses (SSRF).

## 9. Metrics and monitoring (Datadog)

**Hard core:** millions of writes per second, but questions about ranges of time.

Agents collect and send in groups → Kafka → a **time series database** (compressed by columns, divided by time). Old data becomes coarser: 10 seconds → 1 minute → 1 hour (**downsampling**). Alerts are calculated regularly. The danger is **cardinality**: `user_id` as a label.

## 10. Distributed key-value store (Dynamo)

**Hard core:** always writable, although servers die.

Consistent hashing with virtual nodes; N copies on the next servers; quorum R/W; gossip to know who is alive; vector clocks or "last write wins" for conflicts; **hinted handoff** (a neighbour keeps the data for a dead server); **Merkle trees** find differences between copies quickly; LSM-trees on disk. Lessons 47, 52 and 53 together.

## The building blocks you've used

| Problem | Block |
|---|---|
| Too many reads | Cache, replicas, CDN, prepare in advance |
| Too many writes | Queue, batches, partitioning, LSM |
| Never twice | UNIQUE, idempotency key, conditional update |
| Slow work | Queue + workers |
| Big files | Object storage + presigned URLs |
| Live updates | WebSocket/SSE + pub/sub |
| Near me | Geo cells |
| Suddenly everybody | Waiting room, jitter, rate limits |
| Must never be lost | Transaction + outbox, replication, backup |

## Reading real architectures

Company engineering blogs are free lessons. Read them with one question: *which problem forced them to do that, and do I have it?* Most of us don't have Netflix's problems.

## Exercise

Design **food delivery for one city** (50,000 orders a day). Calculate the load first. Which of the ideas above do you really need?

Tried it yourself? → [Solution](../../solutions/README.md#lesson-64)

## Check yourself

1. Why does a news feed treat stars differently?
2. What do the ride offer, the ticket and the job lease have in common?

<details><summary>Answers</summary>

1. Copying one post into 50 million feeds takes too long and is mostly wasted.
2. Something is reserved for a limited time with an atomic change, and becomes free by itself.
</details>

You've reached the end of the deep dives. Back to [41 · Becoming one of the best](../../part-5-scale-and-operations/41-becoming-one-of-the-best/README.md): now build something real.
