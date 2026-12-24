# 63 · Other frameworks and languages

> **In one minute:** The ideas in this course are the same everywhere; only the names change. Master one stack first. Then a second language teaches you more than a second framework in the same language.

<details><summary><b>বাংলায় সহজ করে</b></summary>

গাড়ি চালানো একবার শিখলে অন্য গাড়িতে শুধু বোতামের জায়গা খুঁজতে হয়। Backend ও তাই: routing, validation, transaction, cache সব জায়গায় একই ভাবনা, শুধু নাম আলাদা।

আগে **একটা stack** খুব ভালো করে শেখো (Python + FastAPI + PostgreSQL)। তারপর তোমার এলাকার চাকরির বিজ্ঞাপন দেখে দ্বিতীয়টা বেছে নাও।

"কোন language সেরা?" প্রশ্নটা ভুল। ঠিক প্রশ্ন: "এই কাজে, এই team এ, কোনটা সবচেয়ে মানায়?"
</details>

## In Python

| | Strong point | Choose it for |
|---|---|---|
| **FastAPI** | Types, validation, automatic docs, async | APIs, AI services |
| **Django** | Everything included: ORM, **admin panel**, login, forms | Business systems, content, small teams with many features |
| **Django REST Framework / Django Ninja** | APIs on top of Django | An API in a Django project |
| **Flask** | Very small and simple | Small tools, older projects |
| **Litestar** | Similar to FastAPI | An alternative |

Django's admin panel alone can save weeks when staff need to edit data. For FastAPI there's **SQLAdmin**.

## The dictionary

| Idea | FastAPI | Django | Express / NestJS | Spring Boot | Go |
|---|---|---|---|---|---|
| Route | `@app.get` | `urls.py` | `app.get` / `@Get()` | `@GetMapping` | `mux.HandleFunc` |
| Validation | Pydantic | forms, serializers | Zod / class-validator | Bean Validation | validator |
| Database | SQLAlchemy | Django ORM | Prisma, Drizzle, TypeORM | JPA / Hibernate | sqlc, GORM, pgx |
| Migrations | Alembic | `makemigrations` | Prisma Migrate | Flyway, Liquibase | goose, golang-migrate |
| Jobs | Celery | Celery, Django Tasks | BullMQ | Spring Batch, Quartz | River, Asynq |
| Injection | `Depends` | – | NestJS providers | Spring beans | constructor functions |
| Tests | pytest | pytest-django | Vitest, Jest | JUnit | `go test` |
| Middleware | middleware | middleware | middleware | filters, interceptors | `func(http.Handler) http.Handler` |

Look up a word here when you read another project's code.

## Languages

| Language | Strong | Typical work |
|---|---|---|
| **Python** | Fast to write, data and AI | APIs, AI, automation |
| **TypeScript** (Node.js, Bun, Deno) | One language for front and back | Startups, web products |
| **Java / Kotlin** | Very mature, huge companies | Banks, telecoms, large systems |
| **Go** | Simple, fast, one program file, easy concurrency | Cloud tools, network services |
| **C#** (.NET) | Excellent tools | Companies using Microsoft |
| **Rust** | Speed and memory safety without a garbage collector | Databases, very fast services |
| **PHP** (Laravel) | Quick, cheap hosting | Websites, shops, agencies |
| **Elixir** | Huge numbers of connections | Chat, live systems |

**After Python:** Go shows you how things work with little magic. TypeScript opens full-stack jobs. Java opens large companies. Look at 30 job advertisements where you want to work, count, and decide.

## The same endpoint in Go

```go
http.HandleFunc("GET /tasks/{id}", func(w http.ResponseWriter, r *http.Request) {
    id, err := strconv.Atoi(r.PathValue("id"))
    if err != nil {
        http.Error(w, "id must be a number", http.StatusUnprocessableEntity)
        return
    }
    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(map[string]any{"id": id, "title": "Learn Go"})
})
```

You see by hand what FastAPI does for you: read the parameter, check it, write the header, create the JSON.

## Backend as a service

**Supabase**, **Firebase**, **Appwrite** and **PocketBase** give you a database, login and storage without your own server. Excellent for prototypes and small apps. The client talks almost directly to the database, so the **access rules are your backend**: write and test them carefully.

**Serverless functions** are fine for rare or uneven work. Remember cold starts, time limits, and that each copy opens its own database connections (use a pooler).

## How to learn a new framework in a weekend

1. Hello world, then a route with a parameter
2. Validation and errors
3. Database + migration
4. Login
5. A test and a deployment

It's the same list every time: Part 1 to 3 of this course.

## Exercise

Build the task API from lesson 06 in Django or Go. Write down five things that are easier and five that are harder than in FastAPI.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-63)

## Check yourself

1. A small company needs a system where 10 employees edit products and orders. FastAPI or Django?
2. "Rust is the fastest, so we should use it." What do you ask?

<details><summary>Answers</summary>

1. Probably Django, because of the admin panel.
2. Is the language really the bottleneck? Usually it's the database. And who in the team knows it?
</details>

**Next:** [64 · Ten more system designs](../64-more-system-designs/README.md)
