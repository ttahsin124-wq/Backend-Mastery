# 42 · SOLID and design patterns

> **In one minute:** Patterns are names for solutions that people keep finding again. Learn the *problem* each one solves. In Python many of them are just a function, a dictionary or a `Protocol`, so don't copy the big class diagrams from Java books.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Design pattern হলো রান্নার পরিচিত কৌশলের নামের মতো। "ভুনা" বললেই রাঁধুনি বোঝে কী করতে হবে, তেমনি "Strategy" বললেই programmer বোঝে।

**Strategy:** একই কাজের কয়েকটা উপায়, যেটা দরকার সেটা বেছে নাও (bKash, card, cash)। **Adapter:** বিদেশি plug এর জন্য converter। **Observer:** একজন খবর দিল, যারা যারা শুনতে চায় সবাই পেল।

আগে সমস্যা, তারপর pattern। শুধু pattern ব্যবহার করার জন্য code জটিল কোরো না।
</details>

## SOLID in plain words

| | Means | Sign that you're breaking it |
|---|---|---|
| **S** Single responsibility | One reason to change | "This class sends email *and* calculates tax" |
| **O** Open/closed | Add a new case without editing old code | A growing `if/elif` in five places |
| **L** Liskov substitution | A replacement keeps the promises of the original | A subclass raises "not supported" |
| **I** Interface segregation | Small interfaces | A fake needs 12 methods and uses one |
| **D** Dependency inversion | Rules depend on an interface, not on a tool | Business code imports `twilio` |

You already use the last one: lesson 12 (repository) and lesson 32 (SMS).

## Patterns you'll really meet in backends

| Pattern | Problem | In Python |
|---|---|---|
| **Strategy** | Several ways to do one thing | dictionary of functions |
| **Factory** | Choosing which object to create | a function: `create_sms(settings)` |
| **Adapter** | Someone else's API doesn't fit yours | small wrapper class |
| **Decorator** | Add behaviour around something | `@decorator`, or a wrapper with the same interface |
| **Observer** | Others want to know that something happened | list of handlers, events |
| **Repository** | Hide where data lives | class with `get`, `add` |
| **Unit of work** | Several changes, one commit | SQLAlchemy's `Session` is one |
| **Facade** | A complicated system needs a simple entrance | one function or class |
| **State** | Allowed actions depend on the current state | a table of allowed moves |
| **Template method** | Same steps, one differs | a function that takes a function |
| **Singleton** | Exactly one | a module, or `@lru_cache` |

**State machines** deserve special attention. Orders, payments and jobs all have one. Write the allowed moves down once, and "a delivered order was cancelled" becomes impossible.

## Other principles

- **DRY:** don't repeat *knowledge*. Two pieces of code that look alike but change for different reasons are not a repetition.
- **YAGNI:** you aren't going to need it. Don't build for an imagined future.
- **KISS:** the simplest thing that works.
- **Composition over inheritance:** give an object its parts instead of building family trees.

## Common mistakes

- A factory for something that has only one kind
- Five levels of inheritance
- Wrong abstraction. It costs more than some repetition, so wait until you've seen the case about three times.

## Example

[`example.py`](example.py): strategy, state machine, observer, and a caching decorator with the same interface.

## Exercise

Add a `rocket` payment method with a fee of 1.5%, and a "loyalty points" handler, without editing any existing function.

Tried it yourself? → [Solution](../../solutions/42_new_payment_method.py)

## Check yourself

1. Which pattern lets you add caching to a repository without changing it?
2. When is an `if/elif` better than a strategy?

<details><summary>Answers</summary>

1. Decorator: a class with the same methods that asks the cache first.
2. When there are two or three cases, in one place, that rarely change.
</details>

**Next:** [43 · Clean architecture and DDD](../43-clean-architecture-and-ddd/README.md)
