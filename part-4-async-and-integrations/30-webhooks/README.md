# 30 · Webhooks

> **In one minute:** Instead of asking "is the payment finished?" every five seconds, you give the payment service a URL and it calls *you*. Because anyone can send a request to that URL, you must **verify the signature**, **answer quickly** and **expect duplicates**.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Polling** মানে প্রতি ৫ মিনিটে "পার্সেল এসেছে?" জিজ্ঞেস করা। **Webhook** মানে দরজায় bell বাজলে জানা।

কিন্তু যে কেউ bell বাজাতে পারে। তাই:

1. **Signature** মিলিয়ে দেখো আসল লোক কিনা
2. সময় দেখো, পুরোনো message কিনা
3. Event এর id মনে রাখো, কারণ একই খবর দুবার আসতে পারে
4. সাথে সাথে `200` দাও, ভারী কাজ পরে করো
</details>

🎥 Video 30

| Polling | Webhook |
|---|---|
| You ask again and again | They tell you once |
| Simple, wasteful, late | Efficient, almost immediate, more care needed |

## Receiving: five rules

**1. Verify the signature** over the **raw bytes** of the body, before you parse it. The sender and you share a secret:

`signature = HMAC-SHA256(secret, timestamp + "." + body)`

Compare with `hmac.compare_digest`, which takes the same time whether the first or the last character is wrong.

**2. Check the timestamp.** Refuse messages older than about five minutes, so a recorded message can't be used again (a **replay attack**).

**3. Remember the event id.** Senders retry, so the same event will come twice. Save the id with a UNIQUE constraint.

**4. Answer fast.** Save the event, return `200`, and do the work in a background job. If you're slow, the sender times out and sends it again.

**5. Don't trust the order.** `order.paid` may arrive before `order.created`. When it matters, ask the sender's API for the current state.

## Sending: if you offer webhooks

- Sign each message, with one secret per customer
- Retry with backoff for hours or days, then stop and tell the customer
- Include `id`, `type`, `created_at` and a version
- Offer a page where customers can see deliveries and send one again
- **Protect against SSRF** (lesson 23): the customer chooses the URL, so block private addresses

The [Standard Webhooks](https://www.standardwebhooks.com/) specification describes sensible names and signatures, so you needn't invent them.

## Testing on your laptop

`localhost` isn't reachable from the internet. Use a tunnel such as `cloudflared` or `ngrok`, or the provider's own command-line tool.

## Safety net

Webhooks do get lost. Run a job every hour or night that compares your data with the provider's (**reconciliation**), especially for money.

## Example

[`example.py`](example.py): a real message, a fake one, a changed one, an old one, and a duplicate.

## Exercise

Write the sending side: a function that signs an event and sends it with the retry function from lesson 28.

Tried it yourself? → [Solution](../../solutions/30_send_webhook.py)

## Check yourself

1. Why verify the raw bytes and not the parsed JSON?
2. Your endpoint takes 40 seconds and customers get two receipts. Why?

<details><summary>Answers</summary>

1. Converting JSON to an object and back can change spaces or order, which changes the signature.
2. The sender timed out and retried, and you didn't check the event id.
</details>

**Next:** [31 · Real-time backends](../31-real-time/README.md)
