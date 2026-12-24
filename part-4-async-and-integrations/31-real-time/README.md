# 31 · Real-time backends: SSE and WebSockets

> **In one minute:** Normal HTTP answers only when asked. For live updates, use **SSE** when only the server talks (notifications, progress, AI text) and **WebSockets** when both sides talk (chat, games).

<details><summary><b>বাংলায় সহজ করে</b></summary>

সাধারণ HTTP তে জিজ্ঞেস না করলে উত্তর আসে না। Live খবরের জন্য:

- **SSE:** রেডিওর মতো, শুধু server বলে। Notification, progress, AI এর লেখা।
- **WebSocket:** ফোনের মতো, দুজনেই বলে। Chat, game।

যেটা সবচেয়ে সহজে কাজ চালায় সেটাই নাও। অনেক সময় ৩০ সেকেন্ড পর পর জিজ্ঞেস করাই যথেষ্ট।

দুটো server থাকলে এক server এর user অন্য server এর user কে দেখতে পায় না। মাঝখানে **Redis Pub/Sub** লাগে, যা সবার কাছে খবর পৌঁছে দেয়।
</details>

🎥 Video 26

## The options

| | Direction | Good for | Notes |
|---|---|---|---|
| **Polling** | client asks repeatedly | "Every 30 seconds is fine" | Simplest. Often enough! |
| **Long polling** | server holds the answer until there is news | Old environments | |
| **SSE** | server → client | Feeds, progress, AI tokens | Plain HTTP; browser reconnects by itself |
| **WebSocket** | both ways | Chat, games, shared editing | You build reconnect and authentication |

Choose the simplest one that works.

## SSE in FastAPI

```python
from fastapi.sse import EventSourceResponse

@app.get("/progress", response_class=EventSourceResponse)
async def progress() -> AsyncIterable[Progress]:
    for percent in (0, 50, 100):
        yield Progress(percent=percent)
```

In the browser: `new EventSource("/progress").onmessage = e => ...`

## WebSocket in FastAPI

```python
@app.websocket("/chat")
async def chat(socket: WebSocket):
    await socket.accept()
    async for text in socket.iter_text():
        await socket.send_text(text)
```

The connection begins as a normal HTTP request with `Upgrade: websocket`.

## The problems that come later

**Several servers.** Rahim is connected to server 1, Karim to server 2. Server 1 can't reach Karim. Solution: every server listens to a shared channel (**Redis Pub/Sub**), and each sends the message to its own users.

```mermaid
flowchart LR
    R[Rahim] --> S1[Server 1] --> P((Redis Pub/Sub)) --> S2[Server 2] --> K[Karim]
```

**Lost messages.** Phones go through tunnels. Save messages in the database first, give them increasing ids, and let the client say "my last one was 57" when it returns.

**Dead connections.** Send a small ping regularly. Uvicorn does this for WebSockets.

**Slow clients.** If one reads slowly, its messages pile up in your memory. Limit the queue, then drop messages or disconnect. This is **backpressure**.

**Security.** Check the user when connecting, check the `Origin` header (CORS does **not** protect WebSockets), and check permission for each room. Browsers can't add an `Authorization` header to a WebSocket, so use a cookie or a short-lived one-time ticket.

**Deployments** disconnect everybody at once. Clients should reconnect after a random wait.

## Example

[`example.py`](example.py): a chat room where a slow client can't hurt others, and an SSE progress stream.

## Exercise

Add "Rahim joined" and "Rahim left" messages to the chat.

Tried it yourself? → [Solution](../../solutions/31_joined_left.py)

## Check yourself

1. An AI answer appears word by word. SSE or WebSocket?
2. Chat works on your laptop, but with two servers half of the messages are missing. Why?

<details><summary>Answers</summary>

1. SSE. Only the server is talking, and it's simpler.
2. Each server knows only its own connections. Add a shared channel such as Redis Pub/Sub.
</details>

**Next:** [32 · Email and SMS](../32-email-and-sms/README.md)
