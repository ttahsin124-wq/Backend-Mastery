# 01 · What is a backend?

> **In one minute:** The backend is a program on a computer you control. It receives requests, checks the rules, reads or changes stored data, and sends an answer. It exists because users' phones and browsers can't be trusted, and because everyone needs to share the same data.

<details><summary><b>বাংলায় সহজ করে</b></summary>

একটা রেস্টুরেন্ট ভাবো। তুমি যেখানে বসে খাও সেটা **frontend**, ওয়েটার হলো **API**, রান্নাঘর হলো **backend**, আর ভাঁড়ার ঘর হলো **database**। কাস্টমার নিজে ভাঁড়ারে ঢোকে না, ওয়েটারকে বলে।

Backend দরকার কারণ user এর ফোন বা browser কে বিশ্বাস করা যায় না, আর সবার data এক জায়গায় থাকতে হয়। প্রায় সব feature এই ছয় ধাপে চলে: request নাও → কে সে দেখো → data ঠিক আছে কিনা দেখো → সিদ্ধান্ত নাও → save করো → উত্তর দাও।
</details>

🎥 Videos 1–4

## Think of a restaurant

| Restaurant | Software |
|---|---|
| Dining room, menu | **Frontend**: what the user sees |
| Waiter carrying orders | **API**: the agreed way to ask for things |
| Kitchen | **Backend**: does the work, follows the rules |
| Storeroom | **Database**: keeps things for later |

A customer never walks into the storeroom to take food. They ask the waiter, and the kitchen decides whether the order is possible.

## What happens when you press "Like"

```mermaid
sequenceDiagram
    participant P as Phone
    participant N as Network (DNS, TCP, TLS)
    participant B as Backend
    participant D as Database
    P->>N: POST /posts/42/likes
    N->>B: request arrives
    B->>B: Who are you? Are you allowed? Is the data valid?
    B->>D: INSERT INTO likes ...
    D-->>B: saved
    B-->>P: 201 Created
```

Almost every backend feature is a variation of this: **receive → identify → validate → decide → store → respond**. Most of this course explains one of those arrows.

## Why can't the frontend do it all?

1. **Trust.** Code on a user's device can be changed by that user. If the price check happens only in the browser, someone will buy a laptop for 1 taka.
2. **Shared data.** Your friend must see your like, so it must live somewhere you both can reach.
3. **Secrets.** Database passwords and payment keys can't be shipped inside an app, because anyone can extract them.
4. **Power and connections.** A server can keep a pool of database connections and do heavy work that a cheap phone can't.

## What a backend engineer is really responsible for

- **Correct**: the money adds up, even when two people click at once
- **Secure**: people see only what they may see
- **Reliable**: it keeps working when something else breaks
- **Fast enough**: under real load, not only on your laptop
- **Changeable**: next year's developer can understand it

"It returns the right JSON" is only the beginning.

## Why "first principles"?

Frameworks change. HTTP, SQL, caching, queues and transactions have been useful for decades. If you know *why* a thing exists, a new framework is a weekend of learning.

## Exercise

Open any website, press **F12**, go to the **Network** tab and reload. Pick one request and write down its method, URL, status code and what the response contains.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-01)

## Check yourself

1. Why must validation happen on the backend even if the frontend already validates?
2. Name the six steps most requests go through.

<details><summary>Answers</summary>

1. Users control the frontend and can skip it completely, for example with `curl`. Frontend validation is for comfort; backend validation is for safety.
2. Receive, identify, validate, decide, store, respond.
</details>

**Next:** [02 · How the internet works](../02-how-the-internet-works/README.md)
