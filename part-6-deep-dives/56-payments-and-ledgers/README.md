# 56 · Payments and ledgers

> **In one minute:** Never store only a balance. Store every movement as two entries that sum to zero (**double entry**), never change them, and compare your books with the payment company's every day. Assume that every message can be missing, late or doubled.

<details><summary><b>বাংলায় সহজ করে</b></summary>

মুদি দোকানের হিসাব ভাবো। শুধু "ক্যাশে ৫০০০ টাকা" লিখে রাখলে কম পড়লে কারণ বোঝা যায় না। প্রতিটি লেনদেন লিখলে বোঝা যায়।

**Double entry:** টাকা হাওয়া থেকে আসে না, হাওয়ায় মিলিয়েও যায় না। রহিমের থেকে ৫০০ কমলে অন্য কোথাও ৫০০ বাড়বে। দুটো মিলে সবসময় **শূন্য**। শূন্য না হলে বুঝবে bug আছে।

ভুল হলে পুরোনো লেখা মুছবে না, উল্টো একটা নতুন লেখা যোগ করবে।

Customer এর page এ "সফল" দেখালেই টাকা এসেছে ধরে নিও না। আসল প্রমাণ gateway এর signed webhook, বা তাদের API তে জিজ্ঞেস করা।
</details>

## Life of a card payment

**Authorize** (reserve) → **capture** (take) → **settle** (arrives at your bank, days later) → maybe **refund** or **chargeback** (the customer's bank takes it back).

Mobile wallets such as bKash or Nagad usually combine the first two. The idea of states stays the same:

```mermaid
stateDiagram-v2
    [*] --> created
    created --> pending: sent to the provider
    pending --> succeeded
    pending --> failed
    succeeded --> refunded
```

**`pending` may last minutes or days.** A timeout is *not* a failure: you don't know. Ask the provider before you try again.

## The safe flow

1. Create your own payment row **before** calling the provider.
2. Call with an **idempotency key**.
3. Send the customer to the provider's page. **Never let card numbers touch your server.** That keeps most of the PCI DSS rules away from you.
4. The customer's return page is only for display. Someone can open it by hand.
5. Believe only a **verified webhook** or your own question to the provider's API. Check **amount, currency and your order id** too.
6. Change the state and write the ledger in **one transaction**.
7. A job asks about payments that have been pending for too long.

## Double entry

| Entry | Account | Amount |
|---|---|---|
| Customer pays 1,000 | `provider_receivable` | +1,000 |
| | `customer_wallet:42` | −1,000 |
| Provider's fee 18.50 | `fees` | +18.50 |
| | `provider_receivable` | −18.50 |

(The sign is only a convention; choose one and keep it. Accountants call the sides *debit* and *credit*.)

Rules:
- Each transaction sums to **zero**
- Entries are **never** updated or deleted. Fix a mistake with a reversing entry.
- A balance is the sum of the entries. For speed you may keep a stored balance too, changed in the same transaction and checked against the sum.
- Integers in the smallest unit, always with a currency
- Lock accounts in a fixed order (lesson 16)

**Rounding:** 100 taka split among 3 people = 33.34 + 33.33 + 33.33. Decide who gets the extra paisa. The sum must be exact.

## Reconciliation

Every day, compare your ledger with the provider's report:

| Case | Usually means |
|---|---|
| They have it, you don't | A webhook was lost |
| You have it, they don't | A bug, or fraud |
| Different amounts | Fee, currency, partial refund |

Someone must look at each difference. This job finds bugs that tests don't.

## Subscriptions

Billing dates (31 January + 1 month?), free trials, changing the plan in the middle (**proration**), failed payments (**dunning**: try again, then warn, then stop). Consider the provider's subscription product before you build your own.

## Rules and law

Storing other people's money often needs a **licence**. Ask a lawyer or your payment partner before you build a wallet.

## Example

[`example.py`](example.py): a ledger that refuses wrong entries, idempotent webhooks, splitting without losing a paisa, and reconciliation.

## Exercise

Add a refund: full or partial, never more than was paid, and safe against a double click.

Tried it yourself? → [Solution](../../solutions/56_refunds.py)

## Check yourself

1. The provider's API times out after "capture". What do you tell the customer, and what do you do?
2. An entry was wrong by 10 taka. Why not simply correct the row?

<details><summary>Answers</summary>

1. "We're checking your payment." Then ask the provider with the same idempotency key or payment id. Don't charge again.
2. History must stay provable. Add a reversing entry and the right one.
</details>

**Next:** [57 · Advanced testing](../57-advanced-testing/README.md)
