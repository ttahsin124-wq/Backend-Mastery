# 06 · Your first API: FastAPI and Uvicorn

> **In one minute:** **Uvicorn** is the server: it listens on a port and speaks HTTP. **FastAPI** is the framework: it decides which of your functions answers. They talk through a standard called **ASGI**, so either can be replaced.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Uvicorn** হলো দোকানের দারোয়ান, যে দরজায় দাঁড়িয়ে request নেয়। **FastAPI** হলো ম্যানেজার, যে ঠিক করে কোন function উত্তর দেবে।

`async def` ব্যবহার করবে শুধু যখন ভেতরের সব কাজ async। নিশ্চিত না হলে সাধারণ `def` লেখো, FastAPI নিজেই সামলে নেবে।

প্রতিটি worker এর memory আলাদা। তাই গুরুত্বপূর্ণ data global variable এ রাখবে না, database এ রাখবে।
</details>

## Who does what

```mermaid
flowchart LR
    C[Client] -->|HTTP bytes| U[Uvicorn<br/>server]
    U -->|ASGI| F[FastAPI<br/>routes, validation, docs]
    F -->|calls| Y[Your function]
    F -.built on.-> S[Starlette: web parts]
    F -.built on.-> P[Pydantic: data parts]
```

**WSGI** is the older standard (Flask, traditional Django): one request keeps one worker busy. **ASGI** supports `async`, WebSockets and streaming.

## Run it

```bash
cd part-1-http-and-apis/06-first-api-fastapi-uvicorn
fastapi dev example.py
```

Open:
- <http://127.0.0.1:8000/tasks>: your data
- <http://127.0.0.1:8000/docs>: **Swagger UI**, where you can try every endpoint
- <http://127.0.0.1:8000/redoc>: **ReDoc**, clean reading documentation

You wrote no documentation. FastAPI built it from your type hints.

## The commands

| Command | When |
|---|---|
| `fastapi dev app.py` | Development: restarts when you save |
| `fastapi run app.py --workers 4` | Production: no reload, four processes |
| `uvicorn app:app --host 0.0.0.0 --port 8000` | The same server, started directly |

`app:app` means "in file `app.py`, the variable `app`". The `fastapi` command starts Uvicorn for you. You will see direct `uvicorn` commands in many projects, so know both.

**Workers:** each worker is a separate process with **separate memory**. A Python dictionary in worker 1 is invisible to worker 2. That's why shared data belongs in a database or Redis.

## `def` or `async def`?

- Your function uses `await` on an async library → `async def`
- Your function uses ordinary blocking code (`time.sleep`, `requests`, most file work) → plain `def`; FastAPI runs it in a thread
- Not sure → plain `def`

The one real mistake is **blocking code inside `async def`**: it freezes every other request in that worker. Lesson 27 proves it.

## Common mistakes

- Using `--reload` or `fastapi dev` in production.
- Storing data in global variables and wondering why it disappears after a restart. `example.py` does this only to stay small.
- Returning passwords because the function returned the whole object. Declare a return type that leaves them out (lesson 08).

## Exercise

Add `PATCH /tasks/{task_id}` that marks a task as done and returns 404 for an unknown id. Try it in `/docs`.

Tried it yourself? → [Solution](../../solutions/06_patch_task.py)

## Check yourself

1. What would you lose if you had FastAPI but no Uvicorn?
2. Why is a global dictionary a bad place for a login counter with four workers?

<details><summary>Answers</summary>

1. Nothing would listen on a port, so no request could arrive.
2. Each worker has its own copy, so you'd get four different counts.
</details>

**Next:** [07 · Routing](../07-routing/README.md)
