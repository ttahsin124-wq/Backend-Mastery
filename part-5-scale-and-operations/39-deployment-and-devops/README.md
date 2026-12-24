# 39 · Deployment and DevOps

> **In one minute:** Every change goes the same automatic way: tests → build → release → watch. Small, frequent releases with a quick way back are safer than rare, big ones.

<details><summary><b>বাংলায় সহজ করে</b></summary>

প্রতিটি বদল একই স্বয়ংক্রিয় পথে যাবে: test → build → release → নজর রাখা। একবারে বড় বদলের চেয়ে ছোট ছোট বদল নিরাপদ, কারণ ভাঙলে কারণ খোঁজা সহজ।

কিছু ভাঙলে **আগে পুরোনো version এ ফিরে যাও**, কারণ খোঁজো পরে। আগুন লাগলে আগে নেভাও, তারপর তদন্ত।

যে backup কখনো ফিরিয়ে এনে দেখোনি, সেটা backup নয়, শুধু আশা।
</details>

🎥 Video 31

## CI/CD

```mermaid
flowchart LR
    P[git push] --> L[Lint, types] --> T[Tests] --> S[Security scan] --> B[Build image]
    B --> ST[Deploy to staging] --> C{Smoke test OK?}
    C -->|yes| PR[Production] --> M[Watch metrics]
    M -->|bad| RB[Go back]
```

- **CI** (continuous integration): every push is tested automatically
- **CD** (continuous delivery): every good version can be released with one click, or automatically

This repository has a real example: [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml). It runs every example and test.

## Where to deploy

| Way | Good for | You manage |
|---|---|---|
| **Platform** (Render, Railway, Fly.io, FastAPI Cloud…) | First projects | Almost nothing |
| **One server (VPS)** + Docker Compose + Caddy | Learning, small companies, low fixed cost | The server: updates, backups |
| **Cloud containers** (AWS ECS, Google Cloud Run) | Growing products | Some of it |
| **Kubernetes** | Many services, large teams | A lot |
| **Serverless** (Lambda) | Rare or very uneven traffic | Little; beware of cold starts and database connections |

Do a VPS deployment by hand once. It teaches you what the others hide.

## Reverse proxy

**Nginx** or **Caddy** stands in front of your app: HTTPS certificates (Caddy gets them automatically), compression, static files, request limits.

```
api.example.com {
    reverse_proxy 127.0.0.1:8000
}
```

That is a complete Caddyfile. Your app now sees the proxy's address instead of the client's, so tell Uvicorn which proxy to trust (`--forwarded-allow-ips`). Never trust `X-Forwarded-For` from everyone, because clients can invent it.

## Releasing without downtime

| Strategy | Idea |
|---|---|
| **Rolling** | Replace servers one after another |
| **Blue-green** | Start the complete new version, then switch all traffic |
| **Canary** | 5% of users first; watch; then everyone |
| **Feature flag** | The code is there but switched off |

Old and new versions run **together** for a while, so database changes must work for both: *expand, then contract* (lesson 15).

## Kubernetes in five words

**Pod** (your container), **Deployment** (keeps N pods running and updates them), **Service** (a stable address), **Ingress/Gateway** (the entrance from outside), **ConfigMap/Secret** (settings). Learn it when you need it, after Docker feels easy.

**Infrastructure as code** (Terraform, OpenTofu): servers and networks described in files, reviewed in Git, and repeatable.

## Backups

- **3-2-1:** three copies, two kinds of storage, one somewhere else
- Point-in-time recovery for PostgreSQL
- **A backup you've never restored is only a hope.** Practise it every few months.
- **RPO:** how much data may we lose? **RTO:** how long may we be down?

## When something breaks

1. **Stop the damage first**: go back to the old version. Look for the cause later.
2. Tell people what is happening.
3. Afterwards write a **blameless postmortem**: what happened, why it was possible, what we change. Look for the hole in the system, not for a guilty person.

## Exercise

Deploy your API from lesson 06 to a free or cheap platform and open it from your phone.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-39)

## Check yourself

1. The release made errors rise. First step?
2. Why must a new database change work with the old code?

<details><summary>Answers</summary>

1. Go back to the previous version. Then investigate.
2. During the release, both versions run at the same time, and you may need to go back.
</details>

**Next:** [40 · System design](../40-system-design/README.md)
