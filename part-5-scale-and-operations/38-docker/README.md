# 38 · Docker

> **In one minute:** Docker packs your app together with everything it needs, so it runs the same everywhere. An **image** is the recipe's finished package; a **container** is one running copy.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Docker তোমার app কে তার সব দরকারি জিনিসসহ একটা box এ ভরে, তাই "আমার laptop এ তো চলে" সমস্যা অনেক কমে যায়।

**Image** হলো তৈরি করা প্যাকেট, **container** হলো সেটা চালু অবস্থায়। Container মুছলে ভেতরের data ও যায়, তাই database এর জন্য **volume** লাগে।

Container এর ভেতরে `localhost` মানে **সেই container নিজেই**। Database এ যেতে service এর নাম (`db`) লেখো। এটাই নতুনদের সবচেয়ে সাধারণ ভুল।
</details>

🎥 Video 31

## Container or virtual machine?

A virtual machine contains a whole operating system: gigabytes, and slow to start. A container shares the host's Linux kernel and isolates only the process: small, and starts in about a second.

## Words

| | |
|---|---|
| **Dockerfile** | Instructions for building an image |
| **Image** | The finished package; doesn't change |
| **Container** | A running image; what it writes is lost when it is removed |
| **Volume** | Storage that survives |
| **Registry** | A place for images (Docker Hub, GitHub Container Registry) |
| **Compose** | Starts several containers together |

## A good Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /srv
ENV PYTHONUNBUFFERED=1

# Dependencies first: this layer is reused while requirements don't change
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Never run as root
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
```

**Why this order?** Every instruction is a cached **layer**. If one changes, everything after it is built again. Code changes daily, dependencies rarely, so dependencies come first.

Also:
- `.dockerignore` with `.git`, `.env`, `.venv`, so secrets and rubbish stay out
- Fixed versions, not `latest`
- List form of `CMD`, so SIGTERM arrives (lesson 26)
- **Never** put a secret in an image: every layer can be read, even deleted files
- **Multi-stage builds**: build in one stage, copy only the result to a small second stage

## Compose: your whole system with one command

```yaml
services:
  api:
    build: .
    ports: ["8000:8000"]
    environment:
      CERT_DATABASE_URL: postgresql+psycopg://app:app@db:5432/app
    depends_on:
      db: { condition: service_healthy }
  db:
    image: postgres:18
    environment: { POSTGRES_USER: app, POSTGRES_PASSWORD: app, POSTGRES_DB: app }
    volumes: ["pgdata:/var/lib/postgresql"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 3s
volumes:
  pgdata:
```

The database's address is `db`, the service's name, **not** `localhost`. Inside a container, `localhost` is the container itself.

## Commands

```bash
docker compose up --build       # start everything
docker compose logs -f api      # watch logs
docker compose exec api bash    # go inside
docker compose down             # stop      (add -v to also DELETE the data)
docker ps ; docker images ; docker system df
```

## Common mistakes

- `ports: "5432:5432"` on a public server. Docker can open it to the internet even when your firewall seems closed. Write `127.0.0.1:5432:5432`.
- Data without a volume
- One container with app, database and Redis inside. Use one job per container.

## Exercise

Run the [capstone](../../capstone/README.md) with `docker compose up`. Then change one line of code and build again. Which layers were reused?

Tried it yourself? → [Solution](../../solutions/README.md#lesson-38)

## Check yourself

1. Why copy `requirements.txt` before the code?
2. Your API in a container can't connect to `localhost:5432`. Why?

<details><summary>Answers</summary>

1. So the slow installation is reused when only code changes.
2. `localhost` is the API's own container. Use the service name, such as `db`.
</details>

**Next:** [39 · Deployment and DevOps](../39-deployment-and-devops/README.md)
