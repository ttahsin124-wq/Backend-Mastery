# 46 · Networking in depth: proxies, load balancers, CDN, TLS

> **In one minute:** Between the user and your code there are usually a CDN, a load balancer and a reverse proxy. Each one can cache, change, block or time out a request, so you must know what each does.

<details><summary><b>বাংলায় সহজ করে</b></summary>

বড় হাসপাতাল ভাবো। **CDN** হলো পাড়ার ফার্মেসি: সাধারণ জিনিস কাছেই পাওয়া যায়। **Load balancer** হলো রিসিপশন: কোন ডাক্তারের কাছে যাবে ঠিক করে দেয়। **Reverse proxy** হলো ডাক্তারের সহকারী: আগে কাগজপত্র দেখে নেয়।

**Forward proxy** থাকে user এর পাশে (অফিসের internet ফিল্টার)। **Reverse proxy** থাকে server এর পাশে।

`502` মানে সামনের proxy ঠিক আছে, কিন্তু পেছনের app উল্টাপাল্টা উত্তর দিয়েছে বা বন্ধ। `504` মানে app উত্তর দিতে দেরি করেছে।
</details>

## The layers

| OSI layer | Example | Your problem looks like |
|---|---|---|
| 7 Application | HTTP, DNS, gRPC | wrong status code |
| 4 Transport | TCP, UDP | connection refused, timeout |
| 3 Network | IP | no route to host |
| 1–2 Physical, link | Wi-Fi, cable | nothing works |

(TLS sits between 4 and 7; layers 5 and 6 are rarely used in practice.) When you debug, go from the bottom to the top: `ping` → `nc -zv host 443` → `openssl s_client` → `curl -v`.

## TCP facts that explain real problems

- **Handshake:** SYN, SYN-ACK, ACK: one round trip before any data. TLS 1.3 adds one more.
- **Keep-alive:** reuse connections.
- **TIME_WAIT:** closed connections stay for a while. Thousands of short connections can use up all ports; pooling fixes it.
- **Idle timeouts:** a proxy closes a quiet connection. If the proxy keeps it longer than your app does, you get random 502s. **The app's keep-alive must be longer than the proxy's.**

## Load balancers

| | Layer 4 | Layer 7 |
|---|---|---|
| Sees | IP and port | URL, headers, cookies |
| Can | Forward very fast | Route `/api` and `/images` differently, end TLS, retry |

Algorithms: round robin · weighted · **least connections** (good for uneven requests) · hash of the client (**sticky sessions**; avoid them if you can stay stateless).

The balancer itself needs a partner: **active-passive** or **active-active**.

## Nginx as a reverse proxy

```nginx
upstream api {
    least_conn;
    server 10.0.0.1:8000;
    server 10.0.0.2:8000;
    keepalive 32;
}
server {
    listen 443 ssl;
    server_name api.example.com;
    client_max_body_size 10m;
    location / {
        proxy_pass http://api;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30s;
    }
}
```

(Certificate lines are left out.) SSE needs `proxy_buffering off;`. WebSockets need the `Upgrade` headers.

## CDN and HTTP caching

| Header | Meaning |
|---|---|
| `Cache-Control: public, max-age=31536000, immutable` | Files with a hash in the name: keep for a year |
| `Cache-Control: no-cache` | Keep it, but ask me each time (ETag) |
| `Cache-Control: no-store` | Never keep it: private data |
| `s-maxage=60` | For shared caches such as a CDN only |
| `stale-while-revalidate=30` | Show the old one while fetching a new one |
| `Vary: Accept-Encoding` | Different copies for different request headers |

⚠️ `public` on a personal page can show one user's data to another. Use `private` or `no-store`.

**Compression:** `gzip`, `br` (Brotli) or `zstd` make JSON much smaller. Images and videos are already compressed.

## TLS and certificates

The server shows a certificate signed by a **CA** the client trusts. Let's Encrypt gives them for free. They expire, so **automate renewal and set an alert**; an expired certificate is one of the most common outages.

**mTLS:** the client shows a certificate too. Used between services inside a company, often through a service mesh (lesson 59).

## Private networks

Put databases in a **private subnet** with no public address. Only the load balancer is public. Administrators come through a VPN or bastion host.

## Example

[`example.py`](example.py) builds a small load balancer with health checks and two backends.

## Exercise

Users get a random `502` about once in a thousand requests. Your app's log shows nothing. List the likely causes, and how you'd check each.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-46)

## Check yourself

1. Difference between 502 and 504?
2. Why does your app see the same client IP for everyone?

<details><summary>Answers</summary>

1. 502: a bad answer or no connection. 504: no answer in time.
2. It sees the proxy. Read `X-Forwarded-For`, but only from proxies you trust.
</details>

**Next:** [47 · Inside the database](../47-database-internals/README.md)
