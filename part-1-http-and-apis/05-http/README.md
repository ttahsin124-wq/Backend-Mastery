# 05 · HTTP

> **In one minute:** HTTP is a conversation in text: the client sends one **request** (method + path + headers + body) and the server sends one **response** (status code + headers + body). HTTP is **stateless**: the server remembers nothing between requests unless you build that yourself.

<details><summary><b>বাংলায় সহজ করে</b></summary>

HTTP হলো চিঠি আদান-প্রদান। Client একটা চিঠি পাঠায় (**request**), server একটা উত্তর দেয় (**response**)। Server আগের চিঠির কথা মনে রাখে না, একে বলে **stateless**।

**Idempotent** মানে একই কাজ পাঁচবার করলেও ফল একবারের মতোই। লিফটের বোতাম বারবার চাপলে লিফট একবারই আসে। কিন্তু "৫০০ টাকা কাটো" পাঁচবার করলে সর্বনাশ।

**401** = তুমি কে জানি না। **403** = তোমাকে চিনি, কিন্তু অনুমতি নেই। **4xx** client এর ভুল, **5xx** server এর ভুল।
</details>

🎥 Video 5

## What the messages look like

```http
POST /orders HTTP/1.1            ← method, path, version
Host: api.example.com            ← headers
Content-Type: application/json
Authorization: Bearer eyJhbGci...
                                 ← empty line
{"product_id": 7, "quantity": 2} ← body
```

```http
HTTP/1.1 201 Created
Content-Type: application/json
Location: /orders/981

{"id": 981, "status": "pending"}
```

## Methods

| Method | Meaning | Safe? | Idempotent? |
|---|---|---|---|
| GET | Read | ✅ | ✅ |
| POST | Create, or run an action | ❌ | ❌ |
| PUT | Replace completely | ❌ | ✅ |
| PATCH | Change some fields | ❌ | not guaranteed |
| DELETE | Remove | ❌ | ✅ |

**Safe** = changes nothing. **Idempotent** = doing it five times leaves the same result as doing it once.

Idempotency is about surviving retries. If the network dies after "delete order 5", you can safely send it again. If it dies after "charge 500 taka", you can't, unless you design for it (lesson 10).

## Status codes

| Range | Meaning | Learn these |
|---|---|---|
| 2xx | Worked | 200 OK, 201 Created, 202 Accepted (will do later), 204 No Content |
| 3xx | Look elsewhere | 301 moved, 304 Not Modified, 307/308 redirect keeping the method |
| 4xx | **Client's** mistake | 400, 401, 403, 404, 409 Conflict, 422 invalid data, 429 too many requests |
| 5xx | **Server's** mistake | 500 bug, 502/504 bad or no answer from the server behind, 503 unavailable |

- **401** = "I don't know who you are." **403** = "I know who you are, and no."
- Never answer `200` with `{"error": ...}`. Monitoring tools, caches and clients all trust the status code.

## Headers worth knowing

| Header | Job |
|---|---|
| `Content-Type` | What format the body is in |
| `Accept` | What format the client wants |
| `Authorization` | Who the client is |
| `Cookie` / `Set-Cookie` | Small data the browser sends back automatically |
| `Cache-Control`, `ETag` | May this be reused? Has it changed? |
| `Retry-After` | When to try again |

**ETag in practice:** the server sends `ETag: "abc"`. Next time the client sends `If-None-Match: "abc"`. If nothing changed, the server answers `304` with no body, which saves bandwidth.

## CORS, the error everybody meets

Browsers stop a page on `https://shop.com` from *reading* responses from `https://api.com` unless `api.com` allows it with `Access-Control-Allow-Origin`.

Before a "non-simple" request (JSON body, `Authorization` header, `PUT`, `DELETE`…), the browser first sends an `OPTIONS` request called a **preflight** to ask permission.

- CORS is enforced by **browsers only**. `curl` and Postman ignore it, which explains "it works in Postman!".
- It protects your users, not your server. It does not replace authentication.
- List real origins. Don't allow every origin together with credentials.

## Versions

| Version | Main idea |
|---|---|
| HTTP/1.1 | Text; one request at a time per connection; keeps connections open |
| HTTP/2 | Binary; many requests together on one connection |
| HTTP/3 | Like 2, but over QUIC/UDP, so one lost packet doesn't block everything |

Methods, headers and status codes mean the same in all three. **HTTPS** is HTTP inside TLS encryption. Use it always.

## Example

[`example.py`](example.py) shows methods, status codes, ETags and a CORS preflight.

## Exercise

Using `curl -i`, find a real URL for each of these codes: 200, 301, 404. Explain the headers you see.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-05)

## Check yourself

1. A client sends valid JSON, but `age` is `-5`. Which status code?
2. Why does "stateless" make it easier to run ten servers?
3. Your API works in Postman but not in React. First suspect?

<details><summary>Answers</summary>

1. 422 (FastAPI's default), or 400 if your API uses that. Be consistent.
2. Any server can answer any request, because no server holds private memory about the user.
3. CORS.
</details>

**Next:** [06 · Your first API](../06-first-api-fastapi-uvicorn/README.md)
