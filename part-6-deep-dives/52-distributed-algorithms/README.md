# 52 · Distributed algorithms you should recognise

> **In one minute:** You'll rarely write these yourself, but you use them every day inside Redis Cluster, Cassandra, Kafka and Kubernetes. Knowing the idea tells you what those tools can and can't promise.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Consistent hashing:** ১০ জনের মধ্যে কাজ ভাগ করা আছে, একজন চলে গেল। সাধারণ নিয়মে (`hash % 10`) প্রায় **সব** কাজ নতুন করে ভাগ হবে। Consistent hashing এ শুধু যে চলে গেছে **তার** কাজটুকু ভাগ হয়।

**Quorum:** ৫ জনের কমিটিতে ৩ জন রাজি হলেই সিদ্ধান্ত। যেকোনো দুটো ৩ জনের দলে অন্তত একজন common থাকে, তাই নতুন খবরটা কেউ না কেউ জানে।

**Raft:** কমিটি ভোট দিয়ে একজন নেতা বানায়। নেতা চুপ হয়ে গেলে নতুন ভোট হয়।

**Heartbeat:** "আমি বেঁচে আছি" বলে নিয়মিত মিসকল দেওয়া।
</details>

## Dividing data: consistent hashing

With `hash(key) % servers`, going from 10 to 11 servers moves about 90% of the keys: your whole cache is empty at once. **Consistent hashing** puts servers and keys on a ring; each key belongs to the next server on the ring. Adding one server moves only about 1/11. **Virtual nodes** (each server appears many times) make the shares even.

Redis Cluster uses a similar idea: 16,384 fixed **slots** which are assigned to servers.

## Copying data: quorums

`N` copies, a write waits for `W`, a read asks `R`. If **`R + W > N`**, a read meets at least one server with the newest write. Common: N=3, W=2, R=2.

**PACELC** extends CAP: during a **P**artition choose **A** or **C**; **E**lse (normal times) choose **L**atency or **C**onsistency. The second half matters every day.

## Agreeing: consensus

**Raft** (etcd, Consul, Kafka's KRaft): one **leader** is elected by a majority, and it orders all changes. A change is final when a majority has it. **Paxos** is the older, harder relative.

| Servers | Majority | May fail |
|---|---|---|
| 3 | 2 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 2 |

That's why clusters have odd numbers: 4 servers survive no more failures than 3.

## Who is alive?

**Heartbeats:** regular "I'm here" messages. Too short a limit → healthy servers are declared dead. Too long → slow reaction. You can never be *sure*: a silent server may be dead, slow or cut off.

**Gossip:** every server tells a few random others what it knows. After a few rounds everybody knows, without any centre. Used by Cassandra.

## What happened first?

Clocks differ, so timestamps from two servers can lie.

- **Lamport clock:** a counter that jumps ahead of every message received. If A caused B, then A's number is smaller.
- **Vector clock:** one counter for each server; it can also tell "these two happened independently" → a conflict to resolve.
- **CRDT:** data types that can always be merged, used in shared editing.

## Unique ids without a centre

**Snowflake:** time + machine number + counter in 64 bits: sorted, small, no coordination. UUIDv7 is the easy alternative.

## Changing several databases at once

**Two-phase commit (2PC):** first ask everybody "can you?", then tell everybody "do it". Correct, but if the coordinator dies in the middle, the others wait with their locks. That's why services usually prefer **sagas** and the outbox.

## Locks across servers

A Redis lock with a TTL is fine to avoid *double work*. For *correctness* it isn't enough: a paused process can wake up after its lock has expired. Use a **fencing token**: the storage refuses numbers smaller than the last one it saw. Or use the database's own locks.

## Example

[`example.py`](example.py): consistent hashing measured, a quorum, Lamport clocks, Snowflake ids and a fencing token.

## Exercise

Give one server twice as much memory. Change the hash ring so that it gets twice as many keys.

Tried it yourself? → [Solution](../../solutions/52_weighted_ring.py)

## Check yourself

1. N=5, W=1, R=1. Fast, but what do you give up?
2. Why does a cluster of 2 servers with majority voting survive no failure at all?

<details><summary>Answers</summary>

1. Reads may return old data, because 1 + 1 isn't larger than 5.
2. The majority of 2 is 2.
</details>

**Next:** [53 · Probabilistic and geo structures](../53-probabilistic-and-geo/README.md)
