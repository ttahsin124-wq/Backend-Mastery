# Roadmap

A plan for about **10–12 hours a week**. The weeks are a suggestion; the **checkpoints** matter more. Don't go on until you can do the checkpoint without looking.

If you've never programmed, first take 2–3 weeks for basic Python.

## Weeks 1–2 · Foundations
- [ ] 00 How to use this course
- [ ] 01 What is a backend?
- [ ] 02 How the internet works
- [ ] 03 Python for backend
- [ ] 04 Terminal, Linux and Git

**Checkpoint:** explain to a friend everything that happens after pressing Enter in a browser. Push your own repository to GitHub.

## Weeks 3–5 · HTTP and APIs
- [ ] 05 HTTP
- [ ] 06 First API
- [ ] 07 Routing
- [ ] 08 Serialization and Pydantic
- [ ] 09 Validation
- [ ] 10 REST API design
- [ ] 11 OpenAPI
- [ ] 12 Architecture
- [ ] 13 Error handling

**Checkpoint:** build a library API (books, members, loans) in memory, in three layers, with good errors. No tutorial.

## Weeks 6–8 · Data (don't hurry here)
- [ ] 14 SQL and PostgreSQL
- [ ] 15 SQLAlchemy and Alembic
- [ ] 16 Transactions and indexes
- [ ] 17 NoSQL
- [ ] 18 Caching
- [ ] 19 Search
- [ ] 20 Object storage

**Checkpoint:** move the library API to PostgreSQL. Two people must never be able to borrow the last copy at the same moment, and you must have a test that proves it.

## Weeks 9–11 · Production quality
- [ ] 21 Configuration
- [ ] 22 Authentication and authorization
- [ ] 23 Security
- [ ] 24 Testing
- [ ] 25 Logging and observability
- [ ] 26 Graceful shutdown

**Checkpoint:** add login to the library. A member can't see another member's loans, and a test proves it. **You can now look for internships and junior jobs.** Keep learning meanwhile.

## Weeks 12–14 · Async and integrations
- [ ] 27 Concurrency
- [ ] 28 HTTPX and resilience
- [ ] 29 Background jobs
- [ ] 30 Webhooks
- [ ] 31 Real-time
- [ ] 32 Email and SMS
- [ ] 33 PDF and watermarking
- [ ] 34 LLM and AI

**Checkpoint:** the library sends a reminder two days before a book is due, exactly once, even if you stop the worker in the middle.

## Weeks 15–17 · Scale and operations
- [ ] 35 Performance
- [ ] 36 Distributed systems
- [ ] 37 Twelve-Factor App
- [ ] 38 Docker
- [ ] 39 Deployment
- [ ] 40 System design
- [ ] 41 Becoming one of the best

**Checkpoint:** the library runs on the internet with HTTPS, and `git push` tests it automatically.

## Weeks 18–20 · Final project
- [ ] Read the [capstone](capstone/README.md) and run it
- [ ] Change it using its exercises
- [ ] Build **your own** project from [PROJECTS.md](PROJECTS.md) and deploy it

## After that · Deep dives (Part 6)

Don't read them all in a row. Choose what your project or your job needs.

| Your goal | Lessons |
|---|---|
| **Job interviews** | 44, 47, 52, 64, then 42 |
| **Cleaner code in larger projects** | 42, 43, 62, 57 |
| **Databases and data** | 47, 48, 61, 51 |
| **Payments and finance** | 56, 55, 48, 57 |
| **Security** | 54, 55, 48 |
| **Platform, DevOps, SRE** | 45, 46, 58, 59 |
| **AI engineering** | 60, 61, 53 |
| **Large systems** | 51, 52, 53, 64, 50, 49 |
| **A second framework or language** | 63 |

**Checkpoint:** explain three of them to somebody else, and use at least one in your own project.

## If you have little time

The core that every backend job needs: **01, 04, 05, 06, 08, 09, 10, 12, 13, 14, 15, 16, 21, 22, 23, 24, 38, 39**. Come back for the rest.

## Review calendar

| When | Do |
|---|---|
| Next day | Answer "Check yourself" without reading |
| After a week | Rebuild the example from an empty file |
| After a month | Explain the "In one minute" box in your own words |
