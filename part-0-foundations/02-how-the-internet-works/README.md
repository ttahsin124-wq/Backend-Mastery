# 02 · How the internet works

> **In one minute:** DNS turns a name into an IP address. TCP makes a reliable connection to that address and port. TLS encrypts it. HTTP is the language spoken over it.

<details><summary><b>বাংলায় সহজ করে</b></summary>

কাউকে ফোন করার মতো ভাবো। প্রথমে নাম দেখে নম্বর খোঁজো (**DNS**), তারপর call করে সংযোগ হয় (**TCP**), তারপর এমন ভাষায় কথা বলো যা অন্য কেউ বুঝবে না (**TLS**), শেষে আসল কথা বলো (**HTTP**)।

IP address হলো বাড়ির ঠিকানা, আর **port** হলো সেই বাড়ির নির্দিষ্ট দরজা। "Connection refused" মানে দরজায় কেউ নেই। "Timeout" মানে কোনো উত্তরই আসেনি।
</details>

## The journey of a request

You type `https://api.example.com/users`:

| Step | What | Like |
|---|---|---|
| 1. **DNS** | `api.example.com` → `203.0.113.10` | Looking up a phone number |
| 2. **TCP** | Open a connection to `203.0.113.10`, port `443` | Dialling, and both saying "hello" |
| 3. **TLS** | Prove the server's identity, agree on secret keys | Switching to a private language |
| 4. **HTTP** | `GET /users` | Asking your question |

Each step costs at least one trip across the network. That is why reusing connections matters so much for speed.

## Words you must know

- **IP address**: a computer's address. `127.0.0.1` (localhost) always means "this same computer".
- **Port**: a numbered door on that computer. HTTP 80, HTTPS 443, PostgreSQL 5432, Redis 6379. FastAPI uses 8000 in development.
- **`0.0.0.0`**: "listen on every network interface". `127.0.0.1` means "only accept connections from this computer". This confuses everyone the first time they use Docker.
- **Packet**: a small piece of data. Large messages are cut into many.
- **Latency**: how long one trip takes. **Bandwidth**: how much fits through at once.
- **Firewall**: rules about which ports may be reached.

## TCP and UDP

**TCP** guarantees that data arrives complete and in order, and resends what is lost. Web, database and email use it. **UDP** just sends; it is faster but gives no guarantee, which suits video calls and games. HTTP/3 builds its own reliability on top of UDP through a protocol called QUIC.

## DNS records you will meet

| Record | Meaning |
|---|---|
| `A` / `AAAA` | name → IPv4 / IPv6 address |
| `CNAME` | name → another name |
| `MX` | where to deliver email for this domain |
| `TXT` | free text; used for email security (SPF, DKIM, DMARC) |

Answers are cached for a time called the **TTL**, so a DNS change can take a while to reach everyone.

## See it with your own eyes

[`example.py`](example.py) builds an HTTP server from a raw TCP socket. No framework. Once you see that a "web server" only reads and writes text, frameworks stop looking like magic.

```bash
python part-0-foundations/02-how-the-internet-works/example.py
```

Useful commands: `nslookup example.com`, `ping example.com`, `curl -v https://example.com`.

## Common mistakes

- "Connection refused" means nothing is listening on that port. "Timeout" means no answer came back at all, often because of a firewall. They need different fixes.
- Using `localhost` inside a container to reach the database. There, `localhost` is the container itself.

## Exercise

Run `curl -v https://example.com` and find the DNS, TCP, TLS and HTTP steps in the output.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-02)

## Check yourself

1. What does a port add to an IP address?
2. Why is the first request to a site slower than the second?

<details><summary>Answers</summary>

1. The IP finds the computer; the port finds the program on it.
2. The first needs DNS, TCP and TLS setup. The second can reuse the DNS answer and the open connection.
</details>

**Next:** [03 · Python for backend](../03-python-for-backend/README.md)
