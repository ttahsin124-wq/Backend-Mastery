# 37 · The Twelve-Factor App

> **In one minute:** Twelve rules from the company Heroku that make an application easy to deploy, move and scale. If you've followed this course, you already do most of them.

<details><summary><b>বাংলায় সহজ করে</b></summary>

এটা app সহজে চালানো আর বড় করার ১২টা নিয়ম। আগের lesson গুলো করে থাকলে বেশিরভাগই তুমি জানো।

সবচেয়ে বেশি ভাঙে এগুলো: server এর নিজের disk এ ফাইল রাখা (দ্বিতীয় server এলেই সমস্যা), server এ ঢুকে সরাসরি code বদলানো (পরের deploy এ মুছে যাবে), আর laptop এ SQLite কিন্তু আসল server এ PostgreSQL ব্যবহার করা।
</details>

🎥 Video 28 · Original text: [12factor.net](https://12factor.net)

| # | Factor | In plain words | In this course |
|---|---|---|---|
| 1 | **Codebase** | One repository, many deployments (test, production) | Lesson 04 |
| 2 | **Dependencies** | Write down every one with its version; assume nothing is installed | `requirements.txt`, `uv.lock` |
| 3 | **Config** | Settings come from the environment | Lesson 21 |
| 4 | **Backing services** | Database, Redis, email are attached by URL and replaceable | Lessons 21, 32 |
| 5 | **Build, release, run** | Build once, add configuration, run. Never edit code on the server | Lessons 38, 39 |
| 6 | **Processes** | Stateless. Anything important lives in a database | Lesson 35 |
| 7 | **Port binding** | The app itself listens on a port | Uvicorn, lesson 06 |
| 8 | **Concurrency** | Grow by adding processes; separate web and workers | Lessons 27, 29 |
| 9 | **Disposability** | Start fast, stop politely | Lesson 26 |
| 10 | **Dev/prod parity** | The same database and versions everywhere | Lesson 38 |
| 11 | **Logs** | Write events to stdout; the platform collects them | Lesson 25 |
| 12 | **Admin processes** | Migrations and scripts run in the same environment as the app | Lesson 15 |

## The ones people break

**6 · Processes.** Uploads on local disk and sessions in memory work perfectly, until the second server.

**5 · Build, release, run.** "I quickly changed one line on the server." The next deployment deletes the fix and nobody knows why the bug is back.

**10 · Parity.** SQLite on the laptop, PostgreSQL in production, and a surprise on release day.

## What was added later

The original is from 2011. Today people usually add: **API first** (design the contract early), **telemetry** (metrics and traces, not only logs) and **security** (login and permission from day one).

## Exercise

Give one of your own GitHub projects a mark for each factor: ✅, ⚠️ or ❌. Fix the worst one.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-37)

## Check yourself

1. Which factor is broken when the test version was built separately from the production version?
2. Why should the app not write its own log files?

<details><summary>Answers</summary>

1. Number 5. Build once, and move the same package through every environment.
2. In containers the files disappear, and with several servers they're spread around. The platform can collect stdout from everywhere.
</details>

**Next:** [38 · Docker](../38-docker/README.md)
