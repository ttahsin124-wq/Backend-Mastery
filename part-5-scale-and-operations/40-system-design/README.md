# 40 · System design

> **In one minute:** System design is choosing between options and explaining the price of each. There is no perfect answer. A good engineer says "I choose A, because of this requirement, and I accept this disadvantage".

<details><summary><b>বাংলায় সহজ করে</b></summary>

System design এ একটাই সঠিক উত্তর নেই। ভালো engineer বলে: "আমি A নিলাম, এই কারণে, আর এই অসুবিধাটা মেনে নিলাম"।

সবসময় এই ক্রমে যাও: আগে **প্রশ্ন** করো (কত user, কত দ্রুত), তারপর হিসাব, API, data, সহজ ছবি, তারপর দুর্বল জায়গা ঠিক করো।

ছোট হিসাব: দিনে ১ কোটি request মানে গড়ে সেকেন্ডে প্রায় ১০০। শুনতে বড় লাগলেও একটা ভালো PostgreSQL দিয়ে শুরু করা যায়।
</details>

## A method that always works

1. **Requirements.** What must it do? How many users? How fast? What may never go wrong? *Ask before drawing.*
2. **Estimate.** Requests per second, storage per year.
3. **API.** The four or five main endpoints.
4. **Data.** Tables, keys, main queries.
5. **Simple drawing** that works for 1,000 users.
6. **Find the weak points** and improve only those.
7. **Failures.** What happens if each box dies?
8. **Trade-offs.** What did you give up?

### Estimating quickly

A day has 86,400 seconds, so say 100,000.

> 10 million requests/day ÷ 100,000 = 100 per second on average. Peak ≈ 5 × → **500 per second**.
> 1 million new rows/day × 1 KB = 1 GB/day → **about 365 GB per year**.

This tells you that one good PostgreSQL server is a sensible start.

## Worked example: a URL shortener

**Requirements:** create a short link; redirect fast; count clicks. 1 million new links and 100 million redirects each day.

**Estimate:** about 10 writes/s and 1,000 reads/s, perhaps 5,000 at peak. **Reads are 100 times more common than writes**, and that decides the design.

**API:** `POST /links` → `201 {"code": "aZ3kP9q"}` · `GET /{code}` → redirect

**Data:** `links(code PRIMARY KEY, url, owner_id, created_at, expires_at)`

**How to make the code?**

| Option | Good | Bad |
|---|---|---|
| Hash of the URL, shortened | No counter | Collisions must be handled |
| Counter in base 62 | Short, unique | Easy to guess the next link |
| **Random 7 characters + UNIQUE** | Hard to guess, simple | Retry on a rare collision |

62⁷ ≈ 3.5 trillion possibilities, so the third is a good choice.

```mermaid
flowchart LR
    U[User] --> L[Load balancer] --> A[API servers]
    A --> R[(Redis: code → url)]
    A -->|on a miss| P[(PostgreSQL)]
    A -->|click event| Q[[Queue]] --> W[Worker] --> S[(Click statistics)]
```

**301 or 302?** Browsers remember a 301, which is faster, but then you can't count later clicks. For statistics choose 302.

**Failures:** Redis down → read PostgreSQL (slower, still works). Queue down → lose some click counts but **never** the redirect. That's a decision about what matters most.

**Abuse:** people will hide dangerous links. Check URLs, limit creation, offer a report button.

## Practise these next

| System | What you learn |
|---|---|
| Rate limiter | Redis, algorithms, several servers |
| Notification service | Queues, retries, providers |
| Chat | WebSockets, order, offline users |
| News feed | Prepare at write time or at read time? |
| Ticket booking | Locks, no double selling, time limits |
| Payment system | Idempotency, ledger, reconciliation |
| File storage (like Drive) | Presigned URLs, parts, metadata |
| Search autocomplete | Prefix index, cache |

For **ticket booking** remember lesson 16. For **payments** use a **double-entry ledger**: every movement is two rows that sum to zero, and rows are never changed, only corrected by new ones.

## Common mistakes

- Kafka, Kubernetes and 12 services for 100 users
- Drawing before asking
- Naming technologies without saying *why*
- Forgetting failures, security and cost

## Write decisions down

An **ADR** (Architecture Decision Record) is half a page: the situation, the options, the decision, the consequences. In two years someone will ask why, and it may be you.

## Exercise

Design ticket booking for a train: 100,000 people want 500 seats at 8:00 in the morning. Write one page, then an ADR for your most important choice.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-40)

## Check yourself

1. Why does the ratio of reads to writes matter so much?
2. Which part of the URL shortener may fail without users noticing?

<details><summary>Answers</summary>

1. Many reads → cache and replicas help. Many writes → they don't; you need queues, partitioning or sharding.
2. The click counting.
</details>

**Next:** [41 · Becoming one of the best](../41-becoming-one-of-the-best/README.md)
