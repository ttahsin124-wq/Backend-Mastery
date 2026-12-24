# 44 · Data structures and algorithms for backend

> **In one minute:** You need two things: to see how work **grows** when data grows (Big O), and to pick the right container. Most "slow Python" is a list where a set or dictionary belongs. You also need this for coding interviews.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Big O** বলে data বাড়লে কাজ কত বাড়ে। ফোনবুকে নাম খোঁজা: একটা একটা করে দেখলে O(n), মাঝখান থেকে ভাগ করে করে খুঁজলে O(log n)। ১০ লাখ নামে প্রথমটায় ১০ লাখ ধাপ, দ্বিতীয়টায় মাত্র ২০।

`x in list` পুরো তালিকা দেখে। `x in set` সরাসরি জায়গায় চলে যায়। এই একটা বদলেই অনেক ধীর code দ্রুত হয়।

**Heap** সবসময় সবচেয়ে জরুরি কাজটা উপরে রাখে, হাসপাতালের emergency এর মতো। **LRU cache** জায়গা শেষ হলে যেটা সবচেয়ে বেশি দিন ধরা হয়নি সেটা ফেলে দেয়।
</details>

## Big O

| | Name | 1,000 → 1,000,000 items | Example |
|---|---|---|---|
| O(1) | constant | the same | dictionary lookup |
| O(log n) | logarithmic | 10 → 20 steps | B-tree index, binary search |
| O(n) | linear | 1000 × more | full table scan |
| O(n log n) | | ≈ 2000 × more | sorting |
| O(n²) | quadratic | 1,000,000 × more | loop inside a loop, N+1's cousin |

Big O ignores constants. For 20 items, the "worse" one can be faster. It also applies to **memory**.

## Pick the container

| You need | Use | Cost |
|---|---|---|
| Lookup by key | `dict` | O(1) on average |
| "Have I seen this?" | `set` | O(1) on average |
| Order, access by position | `list` | append O(1), `insert(0)` O(n) |
| Queue: add at one end, take from the other | `collections.deque` | O(1) |
| Always the smallest / most urgent | `heapq` | O(log n) |
| Search in sorted data | `bisect` | O(log n) search |
| Counting | `Counter` | |
| Words by prefix (autocomplete) | trie | length of the word |
| Things connected to things | graph as `dict[node, set]` | |

## Where backends use them

- **Hash table:** Redis, hash joins, caches
- **B-tree:** database indexes (lesson 47)
- **Heap:** "top 10", schedulers, priority queues
- **Queue:** jobs, breadth-first search
- **Graph:** dependencies between tasks (**topological sort**), friends of friends, permissions
- **LRU:** cache eviction
- **Sliding window:** rate limiting

## Patterns for coding interviews

Two pointers · sliding window · hash map for counting · binary search · BFS and DFS · heap for "top k" · recursion and backtracking · dynamic programming (last).

Solve two or three a week, understand them, and repeat them later. 150 understood problems beat 500 copied ones.

## Common mistakes

- `if item in big_list` inside a loop: O(n²)
- `list.pop(0)` as a queue
- Sorting everything to find the top 10. Use `heapq.nlargest`.
- Building text with `+=` in a loop. Use `"".join(parts)`.
- Loading a whole table to count it. Let the database do it.

## Example

[`example.py`](example.py): list against set, an LRU cache, a priority queue, and the order of dependent tasks.

## Exercise

Write a **sliding-window** rate limiter with `deque`: at most 3 calls in any 10 seconds. No old timestamps may stay in memory.

Tried it yourself? → [Solution](../../solutions/44_sliding_window.py)

## Check yourself

1. Find common customers in two lists with 100,000 entries each. How?
2. Why does a database use a B-tree and not a hash table for most indexes?

<details><summary>Answers</summary>

1. `set(a) & set(b)`: about 200,000 steps instead of up to 10 billion.
2. A B-tree is sorted, so it also answers `<`, `>`, `BETWEEN`, `ORDER BY` and prefix searches.
</details>

**Next:** [45 · Operating systems](../45-operating-systems/README.md)
