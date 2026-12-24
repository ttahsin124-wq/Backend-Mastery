# 43 · Clean architecture and domain-driven design

> **In one minute:** Put the business rules in the middle, with no knowledge of web, database or SDKs. Everything technical sits outside and depends on the middle, never the other way. **DDD** adds: use the same words in code as the business people do.

<details><summary><b>বাংলায় সহজ করে</b></summary>

একটা ফলের কথা ভাবো: মাঝখানে **বীজ** (ব্যবসার নিয়ম), বাইরে খোসা (web, database, SMS)। খোসা বদলালেও বীজ একই থাকে। FastAPI বদলে অন্য কিছু নিলেও "৩টার বেশি বই ধার দেওয়া যাবে না" নিয়মটা বদলায় না।

**DDD** এর মূল কথা: দোকানদার যে শব্দ বলে, code এও সেই শব্দ লেখো। সে যদি বলে "বাকি খাতা", তাহলে class এর নাম `CreditBook`, `DataManager2` নয়।

**Aggregate** হলো একটা পরিবার: বাইরের কেউ সরাসরি ভেতরের সদস্যকে বদলাতে পারে না, কর্তার মাধ্যমে যেতে হয়। তাহলে নিয়ম কখনো ভাঙে না।

ছোট CRUD app এ এসব লাগবে না।
</details>

## One idea, three names

**Hexagonal** (ports and adapters), **onion** and **clean** architecture differ in the drawing, not in the main rule:

```mermaid
flowchart LR
    W[Web: FastAPI] --> A
    C[Command line] --> A
    subgraph core [Core: no frameworks]
        A[Application<br/>use cases] --> D[Domain<br/>rules]
        A --> P{{Ports<br/>interfaces}}
    end
    DB[PostgreSQL adapter] -.implements.-> P
    S[SMS adapter] -.implements.-> P
```

**The dependency rule:** arrows point inwards. The domain imports nothing from outside.

## DDD: the words

| Word | Meaning | Example |
|---|---|---|
| **Ubiquitous language** | The same words in meetings and in code | "loan", "overdue" |
| **Entity** | Has an identity; may change | a member |
| **Value object** | Defined only by its values; never changes | `Money(500, "BDT")` |
| **Aggregate** | A group changed only through its root | an order with its lines |
| **Domain event** | Something that happened | `BookBorrowed` |
| **Domain service** | A rule that belongs to no single entity | transfer between accounts |
| **Bounded context** | A border inside which a word has one meaning | "product" means different things in the shop and in the warehouse |
| **Anti-corruption layer** | Translates another system's model into yours | wrapper around an old ERP |

Bounded contexts are the most useful part, even if you use nothing else. They show where to cut modules, and later services.

**Aggregate rule:** one transaction changes one aggregate. Keep them small.

## Value objects remove whole kinds of bugs

`def pay(amount: int, user: int)` lets you swap the two by accident. `def pay(amount: Money, user: UserId)` doesn't. `Money` refuses to add taka to dollars. **Make illegal states impossible to write.**

## Is it worth it?

| Your app | Use |
|---|---|
| CRUD, few rules | Three simple layers (lesson 12) |
| Many rules that change often | Domain model + ports |
| Large company, several teams | Also bounded contexts |

The price: more files, and mapping between domain objects and database rows.

## Common mistakes

- Folders called `domain/` and `ports/`, while the rules still live in the controllers
- **Anemic model:** classes with only data, and all the rules somewhere else
- One huge aggregate (`User` with everything)

## Example

[`example.py`](example.py): a loan system where the core knows nothing about storage, with a unit of work.

## Exercise

Add the rule "a member with an overdue book can't borrow". Where does it go? Write the test first.

Tried it yourself? → [Solution](../../solutions/43_overdue_rule.py)

## Check yourself

1. The domain needs the current time. How does it get it?
2. Is an email address an entity or a value object?

<details><summary>Answers</summary>

1. As a parameter. Then it stays independent and easy to test.
2. A value object: two equal addresses are the same.
</details>

**Next:** [44 · Data structures and algorithms](../44-data-structures-and-algorithms/README.md)
