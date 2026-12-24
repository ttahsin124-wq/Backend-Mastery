# 32 · Email and SMS gateways

> **In one minute:** You don't send SMS yourself. You call a **gateway** company's API or SDK. Hide each provider behind your own small interface, so you can change companies, test for free, and have a backup.

<details><summary><b>বাংলায় সহজ করে</b></summary>

নিজে SMS পাঠানো যায় না, একটা **gateway** কোম্পানির API ব্যবহার করতে হয়। কোম্পানির code সরাসরি সব জায়গায় লিখবে না, নিজের একটা ছোট interface এর পেছনে রাখো। তাহলে কোম্পানি বদলালেও শুধু এক জায়গা বদলাবে।

**খরচের কথা:** ইংরেজি SMS এ ১৬০ অক্ষর ধরে, কিন্তু একটা বাংলা অক্ষর বা emoji থাকলেই মাত্র ৭০। তাই বাংলা SMS এ টাকা বেশি লাগতে পারে।

"Accepted" মানে gateway নিয়েছে, customer পেয়েছে তা নয়।
</details>

## The most important design decision

```python
class SmsSender(Protocol):
    async def send(self, to: str, text: str) -> str: ...   # returns the message id
```

Your business code knows only this. Behind it: `TwilioSms`, `LocalGatewaySms`, `ConsoleSms` for development, `FakeSms` for tests. This is the **adapter pattern**, and it works the same way for payments, storage and AI.

## SMS

```python
from twilio.rest import Client
message = Client(account_sid, auth_token).messages.create(
    to="+8801712345678", from_="+15005550006", body="Your code is 482913")
print(message.sid)      # "accepted", NOT "delivered"
```

What surprises beginners:

- **Accepted isn't delivered.** The real result comes later through a **delivery webhook** (lesson 30).
- **Length costs money.** One SMS holds 160 simple characters. **One Bangla letter or emoji changes the encoding**, and then only 70 fit. Longer messages are split (153 or 67 per part), and you pay for every part. The example calculates it.
- **Sender names and message types are regulated**, differently in each country. Local gateways are often cheaper for local numbers. Read their rules before you launch.
- **SMS pumping:** criminals make your site send thousands of SMS to expensive numbers. Limit by phone, IP and day, allow only the countries you serve, and set a spending alert.

## One-time codes (OTP)

- Create with `secrets`, never `random`
- Store only a hash, valid for about 5 minutes, usable once
- At most 5 wrong tries, otherwise a 6-digit code can be guessed
- Compare with `hmac.compare_digest`
- For important accounts prefer an authenticator app or passkey. SMS codes can be stolen by taking over a phone number.

## Email

| Way | When |
|---|---|
| `smtplib` / SMTP | Learning, small internal tools |
| Provider API (Amazon SES, SendGrid, Postmark, Resend…) | Production: better delivery, statistics, webhooks |

**Why does my email go to spam?** You must prove that you own the domain, with three DNS records:

| Record | Says |
|---|---|
| **SPF** | which servers may send for this domain |
| **DKIM** | a signature showing that the message wasn't changed |
| **DMARC** | what to do if the checks fail |

Also: remove addresses that **bounce**, include an unsubscribe link in marketing mail, and send marketing from another subdomain than receipts.

**Transactional** (receipt, password reset) and **marketing** messages have different laws and need different consent.

For development, use a tool like Mailpit: it catches all email on your computer and shows it in the browser.

## Always send from a background job

The provider may be slow or down, and that must not break the order. Use a job with retry and an idempotency record (lesson 29).

## Example

[`example.py`](example.py): the interface, a backup provider, SMS cost, a real email object with an attachment, and OTP codes. Nothing is really sent.

## Exercise

Write a `TwilioSms` class for the interface. Test it with a fake client object, not with real SMS.

Tried it yourself? → [Solution](../../solutions/32_twilio_sms.py)

## Check yourself

1. Why does "প্রিয় গ্রাহক" cost more than "Dear customer" in a long message?
2. The gateway answered "accepted" but the customer got nothing. Where do you look?

<details><summary>Answers</summary>

1. Bangla uses the 70-character encoding, so the text splits into more parts.
2. The delivery status that arrives through the webhook, or the provider's dashboard.
</details>

**Next:** [33 · PDF and watermarking](../33-pdf-and-watermarking/README.md)
