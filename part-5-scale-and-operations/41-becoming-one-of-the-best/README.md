# 41 · Becoming one of the best

> **In one minute:** Nobody becomes excellent by finishing a course. You get there by building things that real people use, keeping them running, and understanding deeply why they broke.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Course শেষ করে কেউ সেরা হয় না। সেরা হয় এমন জিনিস বানিয়ে যা **আসল মানুষ ব্যবহার করে**, আর ভাঙলে কেন ভাঙল তা বুঝে।

অভ্যাস করো: এক ধাপ গভীরে যাও, error message পুরোটা পড়ো, bug ঠিক করার আগে সেটা আবার ঘটিয়ে দেখো, আর কাজ **শেষ** করো।

বিশটা copy করা project এর চেয়ে তিনটা ভালো, চালু project অনেক দামি।
</details>

## What each level looks like

| Level | You can |
|---|---|
| **Beginner** | Follow a lesson and change it |
| **Junior** | Build a CRUD API with login, tests and a database, with some help |
| **Mid** | Own a feature from idea to production, and fix problems alone |
| **Senior** | Choose between designs, foresee failures, make the team better |
| **Staff** | Find the right problem to solve across several teams |

After the junior level, progress depends less on new tools and more on **judgement**. You collect that only from real systems.

## Habits that make the difference

1. **Go one level deeper.** You use an ORM: read the SQL it creates. You use a cache: learn how eviction works.
2. **Reproduce the problem before you fix it**, then write a test for it.
3. **Read good code.** Start with small libraries such as Starlette or `tenacity`.
4. **Read error messages fully,** from the last line upwards. Beginners skip this and lose hours.
5. **Write.** A short README or blog post shows you what you don't yet understand.
6. **Finish.** One deployed project with users teaches more than ten tutorials.
7. **Work with AI wisely.** Let it explain, review and write routine code. You stay responsible: read every line, and be able to explain it.

## Your portfolio

Recruiters spend very little time on a repository. Three good projects are better than twenty copies.

Each one needs: a clear README with a picture or diagram, a **working link**, tests and CI, sensible commits, and a section "decisions and trade-offs".

[PROJECTS.md](../../PROJECTS.md) has ideas from easy to hard.

## Interviews

- **Coding:** arrays, strings, hash maps, trees, graphs. A little every day.
- **SQL:** joins, grouping, window functions
- **Backend knowledge:** [INTERVIEW_QUESTIONS.md](../../INTERVIEW_QUESTIONS.md). Answer out loud.
- **System design:** the method from lesson 40
- **Stories:** a hard bug, a disagreement, a mistake, and what you learned

## Books worth your time

| Book | Why |
|---|---|
| *Designing Data-Intensive Applications* (Martin Kleppmann) | The best one on databases and distributed systems. Read it after Part 5; a second edition exists. |
| *The Pragmatic Programmer* (Hunt, Thomas) | How professionals think |
| *Release It!* (Michael Nygard) | Why systems fail in production |
| *Architecture Patterns with Python* (Percival, Gregory) | Clean structure; free to read online |
| *Site Reliability Engineering* (Google) | Free online; for operations |

Free online: the [FastAPI documentation](https://fastapi.tiangolo.com), [PostgreSQL documentation](https://www.postgresql.org/docs/), [Use The Index, Luke](https://use-the-index-luke.com), [roadmap.sh/backend](https://roadmap.sh/backend).

## After this course, choose one direction

Data and databases · platform and reliability · security · AI engineering · payments and finance · high-performance systems (learn **Go** or **Rust** as a second language).

[Part 6](../../part-6-deep-dives/42-solid-and-design-patterns/README.md) of this course opens each of these doors a little, so you can see which one you like.

Go broad first, then deep in one. That shape is called a "T-shaped" engineer.

## Last exercise

Build something that one real person needs: your university club, a shop in your area, your family. Deploy it. When it breaks, fix it, and write down why. Then do it again.
