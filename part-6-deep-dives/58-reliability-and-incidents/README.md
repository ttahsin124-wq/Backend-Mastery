# 58 · Reliability, incidents and disaster recovery

> **In one minute:** Everything fails at some time. Decide how reliable you really need to be, make failures small, practise what to do, and learn from each one without blaming anybody.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Error budget:** মাসে ৯৯.৯% ঠিক রাখার কথা দিলে প্রায় ৪৩ মিনিট খারাপ থাকার "বাজেট" থাকে। বাজেট বাকি থাকলে নতুন feature দাও। শেষ হয়ে গেলে আগে system ঠিক করো।

**Incident** হলো আগুন লাগার মতো। একজন নেতা থাকবে, একজন সবাইকে খবর দেবে, বাকিরা আগুন নেভাবে। আগে **নেভাও**, তারপর কারণ খোঁজো।

**Postmortem:** "কে ভুল করেছে?" নয়, "আমাদের system এ এমন ভুল করা এত সহজ ছিল কেন?" মানুষকে দোষ দিলে পরের বার সবাই লুকাবে।
</details>

## The nines

| Availability | Down per 30 days | Per year |
|---|---|---|
| 99% | 7.2 hours | 3.7 days |
| 99.9% | 43 minutes | 8.8 hours |
| 99.99% | 4.3 minutes | 53 minutes |

Every nine costs much more than the one before. And parts multiply: five services **in a row** with 99.9% give only about 99.5%. Two **parallel** ones with 99% give 99.99%, if they really fail independently.

## Error budgets

Budget = 100% − SLO. It ends the argument between "new features" and "stability": money left → release; budget used up → fix reliability first.

**Burn-rate alerts** ask "how fast are we using the budget?". For a 99.9% target, an error rate of 1.44% uses it 14.4 times too fast, so the whole month is gone in about two days: wake someone up. A slow burn becomes a ticket for tomorrow.

## An incident, step by step

1. **Notice** (an alert, hopefully before the customers)
2. **Declare it.** Too early is better than too late.
3. **Roles:** *incident commander* (decides, doesn't type), *operations* (types), *communication* (informs)
4. **Stop the damage:** go back, switch off the feature, add capacity. **What changed recently?** is the best first question.
5. Keep a **timeline** in the chat
6. Tell users something honest, regularly, also when there's no news
7. Check that it's really over

| Severity | Example | Reaction |
|---|---|---|
| SEV1 | Nobody can pay | Now, everybody needed |
| SEV2 | Search is broken | Now, one team |
| SEV3 | A report is late | Working hours |

## Runbooks

One page per alert, written for a tired person at 3 a.m.:

> **Alert:** queue older than 10 minutes
> **Meaning:** receipts are late; orders still work
> **Look:** dashboard X, `docker compose logs worker`
> **Do:** 1. restart the worker  2. start two more  3. if the SMS provider is down, switch to the backup
> **Still bad after 15 minutes:** call …

## On-call without burning out

Share it between several people, give compensation, and delete alerts nobody acts on. A few pages in a quiet week is the goal. Repetitive manual work (**toil**) should be automated.

## Postmortem

Summary · effect on users · timeline · causes (usually several) · what went well · **actions with a name and a date**. Ask "why?" several times. "Human error" is never the last answer.

## Disaster recovery

| Strategy | Recovery time | Cost |
|---|---|---|
| Backup and restore | Hours | Low |
| Pilot light (database copy runs, servers off) | Tens of minutes | |
| Warm standby (small copy runs) | Minutes | |
| Active-active in two regions | Almost none | High |

RPO and RTO (lesson 39) decide which one you need. **Protect backups from yourself:** another account, not deletable for some days. Ransomware and `DROP TABLE` also reach replicas.

## Avoiding failure

- Small releases, feature flags, canaries
- No **single point of failure**; also people! Can someone else do it when you're ill?
- Timeouts, limits, backpressure everywhere
- **Capacity:** keep free room. At 90% load, waiting times explode.
- Watch the boring things: certificates, disk space, domain renewal, id columns that run full (`INTEGER` ends at 2.1 billion)

## Example

[`example.py`](example.py): the maths of nines, error budget and burn rate, and why a busy server suddenly becomes slow.

## Exercise

Write a postmortem for this: *a migration added an index without `CONCURRENTLY` at noon; for 12 minutes nobody could order.*

Tried it yourself? → [Solution](../../solutions/README.md#lesson-58)

## Check yourself

1. Two weeks into the month, 90% of the error budget is gone. What changes?
2. Why does a replica not replace a backup?

<details><summary>Answers</summary>

1. Slow down risky releases and put reliability work first.
2. A wrong `DELETE` is copied to the replica within a moment.
</details>

**Next:** [59 · Kubernetes and infrastructure as code](../59-kubernetes-and-iac/README.md)
