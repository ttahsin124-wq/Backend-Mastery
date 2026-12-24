# Backend Mastery

Backend engineering from zero to advanced, with Python and FastAPI. 65 short lessons in simple English with a Bangla explanation (বাংলা ব্যাখ্যা) in each, runnable code, solutions to the exercises, and one complete final project.

**New here?** Start with [00 · How to use this course](part-0-foundations/00-how-to-use-this-course/README.md), then follow [ROADMAP.md](ROADMAP.md).

**Forgot something?** Use one of these:

| I forgot… | Open |
|---|---|
| what a word means | [GLOSSARY.md](GLOSSARY.md) |
| a command or some syntax | [CHEATSHEET.md](CHEATSHEET.md) |
| an idea | the "In one minute" box at the top of that lesson, or the Bangla box below it |
| how to solve an exercise | [solutions](solutions/README.md) (try it yourself first!) |
| which lesson has a topic | [INDEX.md](INDEX.md), every topic from A to Z |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/run_examples.py     # every example
pytest                             # every test
```

Needs Python 3.11 or newer. No paid account, database server or API key is needed.

## Lessons

### Part 0 · Foundations
- [00 How to use this course](part-0-foundations/00-how-to-use-this-course/README.md)
- [01 What is a backend?](part-0-foundations/01-what-is-a-backend/README.md)
- [02 How the internet works](part-0-foundations/02-how-the-internet-works/README.md)
- [03 Python for backend](part-0-foundations/03-python-for-backend/README.md)
- [04 Terminal, Linux and Git](part-0-foundations/04-terminal-linux-git/README.md)

### Part 1 · HTTP and APIs
- [05 HTTP](part-1-http-and-apis/05-http/README.md)
- [06 Your first API: FastAPI and Uvicorn](part-1-http-and-apis/06-first-api-fastapi-uvicorn/README.md)
- [07 Routing](part-1-http-and-apis/07-routing/README.md)
- [08 Serialization and Pydantic](part-1-http-and-apis/08-serialization-and-pydantic/README.md)
- [09 Validation](part-1-http-and-apis/09-validation/README.md)
- [10 REST API design](part-1-http-and-apis/10-rest-api-design/README.md)
- [11 OpenAPI, Swagger UI and ReDoc](part-1-http-and-apis/11-openapi-swagger-redoc/README.md)
- [12 Architecture](part-1-http-and-apis/12-architecture/README.md)
- [13 Error handling](part-1-http-and-apis/13-error-handling/README.md)

### Part 2 · Data
- [14 SQL and PostgreSQL](part-2-data/14-sql-and-postgresql/README.md)
- [15 SQLAlchemy and Alembic](part-2-data/15-sqlalchemy-and-alembic/README.md)
- [16 Transactions, locking and indexes](part-2-data/16-transactions-and-indexes/README.md)
- [17 NoSQL and choosing a database](part-2-data/17-nosql/README.md)
- [18 Caching with Redis](part-2-data/18-caching-redis/README.md)
- [19 Full-text search](part-2-data/19-search/README.md)
- [20 Object storage and uploads](part-2-data/20-object-storage/README.md)

### Part 3 · Production quality
- [21 Configuration and Pydantic Settings](part-3-production-quality/21-configuration/README.md)
- [22 Authentication and authorization](part-3-production-quality/22-authentication-and-authorization/README.md)
- [23 Security](part-3-production-quality/23-security/README.md)
- [24 Testing with pytest](part-3-production-quality/24-testing/README.md)
- [25 Logging and observability](part-3-production-quality/25-logging-and-observability/README.md)
- [26 Graceful shutdown](part-3-production-quality/26-graceful-shutdown/README.md)

### Part 4 · Async and integrations
- [27 Concurrency and parallelism](part-4-async-and-integrations/27-concurrency-and-parallelism/README.md)
- [28 HTTPX and resilience](part-4-async-and-integrations/28-http-clients-and-resilience/README.md)
- [29 Background jobs](part-4-async-and-integrations/29-background-jobs/README.md)
- [30 Webhooks](part-4-async-and-integrations/30-webhooks/README.md)
- [31 Real-time: SSE and WebSockets](part-4-async-and-integrations/31-real-time/README.md)
- [32 Email and SMS gateways](part-4-async-and-integrations/32-email-and-sms/README.md)
- [33 PDF and watermarking](part-4-async-and-integrations/33-pdf-and-watermarking/README.md)
- [34 LLM and AI](part-4-async-and-integrations/34-llm-and-ai/README.md)

### Part 5 · Scale and operations
- [35 Performance and scaling](part-5-scale-and-operations/35-performance-and-scaling/README.md)
- [36 Distributed systems](part-5-scale-and-operations/36-distributed-systems/README.md)
- [37 The Twelve-Factor App](part-5-scale-and-operations/37-twelve-factor-app/README.md)
- [38 Docker](part-5-scale-and-operations/38-docker/README.md)
- [39 Deployment and DevOps](part-5-scale-and-operations/39-deployment-and-devops/README.md)
- [40 System design](part-5-scale-and-operations/40-system-design/README.md)
- [41 Becoming one of the best](part-5-scale-and-operations/41-becoming-one-of-the-best/README.md)

### Part 6 · Deep dives
After the final project, or when you need one of them. Any order.
- [42 SOLID and design patterns](part-6-deep-dives/42-solid-and-design-patterns/README.md)
- [43 Clean architecture and domain-driven design](part-6-deep-dives/43-clean-architecture-and-ddd/README.md)
- [44 Data structures and algorithms for backend](part-6-deep-dives/44-data-structures-and-algorithms/README.md)
- [45 Operating systems for backend](part-6-deep-dives/45-operating-systems/README.md)
- [46 Networking in depth: proxies, load balancers, CDN, TLS](part-6-deep-dives/46-networking-in-depth/README.md)
- [47 Inside the database](part-6-deep-dives/47-database-internals/README.md)
- [48 Data modelling in real projects](part-6-deep-dives/48-data-modelling/README.md)
- [49 GraphQL](part-6-deep-dives/49-graphql/README.md)
- [50 gRPC and Protocol Buffers](part-6-deep-dives/50-grpc/README.md)
- [51 Event-driven systems: Kafka, CQRS, event sourcing, CDC](part-6-deep-dives/51-event-driven-systems/README.md)
- [52 Distributed algorithms you should recognise](part-6-deep-dives/52-distributed-algorithms/README.md)
- [53 Probabilistic and geo data structures](part-6-deep-dives/53-probabilistic-and-geo/README.md)
- [54 OAuth in code, SSO, MFA and scopes](part-6-deep-dives/54-enterprise-login/README.md)
- [55 Encryption and keys](part-6-deep-dives/55-encryption-and-keys/README.md)
- [56 Payments and ledgers](part-6-deep-dives/56-payments-and-ledgers/README.md)
- [57 Advanced testing: property-based, contract, load, chaos](part-6-deep-dives/57-advanced-testing/README.md)
- [58 Reliability, incidents and disaster recovery](part-6-deep-dives/58-reliability-and-incidents/README.md)
- [59 Kubernetes, infrastructure as code and cloud basics](part-6-deep-dives/59-kubernetes-and-iac/README.md)
- [60 AI backends: agents, tools and MCP](part-6-deep-dives/60-ai-agents-and-mcp/README.md)
- [61 Files, batches and data pipelines](part-6-deep-dives/61-batch-and-data-pipelines/README.md)
- [62 Working in a team: reviews, commits, versions, documentation](part-6-deep-dives/62-working-in-a-team/README.md)
- [63 Other frameworks and languages](part-6-deep-dives/63-frameworks-and-languages/README.md)
- [64 Ten more system designs](part-6-deep-dives/64-more-system-designs/README.md)

### Final project
**[Certificate API](capstone/README.md)**: users, login, PostgreSQL, watermarked PDFs, email, SMS, AI, a background worker, tests, Docker and CI, all in one real application.

More: [INDEX.md](INDEX.md) · [RESOURCES.md](RESOURCES.md) · [PROJECTS.md](PROJECTS.md) · [INTERVIEW_QUESTIONS.md](INTERVIEW_QUESTIONS.md)

## Find a tool

| Tool | Lesson | In the final project |
|---|---|---|
| Python | [03](part-0-foundations/03-python-for-backend/README.md) | everywhere |
| FastAPI | [06](part-1-http-and-apis/06-first-api-fastapi-uvicorn/README.md) | [`main.py`](capstone/app/main.py) |
| Uvicorn | [06](part-1-http-and-apis/06-first-api-fastapi-uvicorn/README.md), [26](part-3-production-quality/26-graceful-shutdown/README.md) | [`Dockerfile`](capstone/Dockerfile) |
| Pydantic | [08](part-1-http-and-apis/08-serialization-and-pydantic/README.md), [09](part-1-http-and-apis/09-validation/README.md) | [`schemas.py`](capstone/app/schemas.py) |
| Pydantic Settings | [21](part-3-production-quality/21-configuration/README.md) | [`config.py`](capstone/app/config.py) |
| HTTPX | [28](part-4-async-and-integrations/28-http-clients-and-resilience/README.md) | [`gateways.py`](capstone/app/gateways.py) |
| Pytest, pytest-cov | [24](part-3-production-quality/24-testing/README.md) | [`tests/`](capstone/tests) |
| Swagger UI, ReDoc | [11](part-1-http-and-apis/11-openapi-swagger-redoc/README.md) | `/docs` and `/redoc` |
| structlog | [25](part-3-production-quality/25-logging-and-observability/README.md) | [`logs.py`](capstone/app/logs.py) |
| PDF and watermarking | [33](part-4-async-and-integrations/33-pdf-and-watermarking/README.md) | [`pdf.py`](capstone/app/pdf.py) |
| SMS and email SDKs | [32](part-4-async-and-integrations/32-email-and-sms/README.md) | [`gateways.py`](capstone/app/gateways.py) |
| LLM / AI SDK | [34](part-4-async-and-integrations/34-llm-and-ai/README.md) | [`gateways.py`](capstone/app/gateways.py) |

## Videos and lessons

This course follows the playlist [Backend from first principles](https://youtube.com/playlist?list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1) by Sriniously (31 videos, about 35 hours). The lessons are written independently, in their own words, and add topics that the playlist has no separate video for.

| Video | Lesson |
|---|---|
| 1–4 Roadmap, mindset, what is a backend | 01, 41 |
| 5 HTTP | 05 |
| 6 Routing | 07 |
| 7 Serialization | 08 |
| 8 Authentication and authorization | 22 |
| 9 Validation and transformation | 09 |
| 10 Controllers, services, middleware, context | 12 |
| 11 REST API design | 10 |
| 12 Databases with Postgres | 14, 15, 16 |
| 13 Caching | 18 |
| 14 Task queues and background jobs | 29 |
| 15 Elasticsearch | 19 |
| 16 Error handling and fault tolerance | 13, 28 |
| 17 Configuration | 21 |
| 18 Logging, monitoring, observability | 25 |
| 19 Graceful shutdown | 26 |
| 20 Security | 23 |
| 21–22 Scaling and performance (2 parts) | 35 |
| 23 Concurrency and parallelism | 27 |
| 24–25 Object storage (2 parts) | 20 |
| 26 Real-time backends | 31 |
| 27 Testing | 24 |
| 28 Twelve-Factor App | 37 |
| 29 OpenAPI | 11 |
| 30 Webhooks | 30 |
| 31 DevOps | 38, 39 |

Lessons with no separate video: 02, 03, 04, 06, 17, 32, 33, 34, 36, 40, and all of Part 6.
