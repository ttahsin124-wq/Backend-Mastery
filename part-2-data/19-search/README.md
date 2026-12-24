# 19 · Full-text search and Elasticsearch

> **In one minute:** `LIKE '%tea%'` reads every row and can't rank results. Search engines use an **inverted index**: a list that says, for each word, which documents contain it.

<details><summary><b>বাংলায় সহজ করে</b></summary>

`LIKE '%tea%'` মানে পুরো বই পাতা ধরে ধরে পড়া। Search engine আগে থেকেই একটা তালিকা বানিয়ে রাখে: কোন শব্দ কোন কোন পাতায় আছে। একে বলে **inverted index**।

ফলাফল সাজানোর সময় বিরল শব্দের দাম বেশি, আর ছোট লেখায় মিললে নম্বর বেশি।

শুরুতে PostgreSQL এর search ই যথেষ্ট। Elasticsearch ব্যবহার করলেও আসল data থাকবে PostgreSQL এ, search engine শুধু একটা কপি।
</details>

🎥 Video 15

## The inverted index

| Word | Documents |
|---|---|
| green | 1, 3 |
| tea | 1, 2, 3 |
| cup | 2 |

Searching "green tea" means taking two short lists and combining them. It's the index at the back of a book.

## What happens to text

**Analysis** prepares text, at saving time *and* at search time:

`"The Runners were Running!"` → split → lowercase → remove "the", "were" → reduce to roots → `runner, run`

If saving and searching use different rules, nothing matches. That is the most common search bug.

## Ranking: which result comes first?

The usual formula is **BM25**. A document scores higher when:

- it contains the word more often (with less and less benefit),
- the word is rare in the whole collection,
- the document is short.

You can add your own signals: a match in the title counts triple, newer is better, popular is better.

## PostgreSQL first

```sql
ALTER TABLE products ADD COLUMN search tsvector
  GENERATED ALWAYS AS (to_tsvector('english', name || ' ' || coalesce(description, ''))) STORED;
CREATE INDEX ON products USING gin (search);

SELECT name FROM products
WHERE search @@ websearch_to_tsquery('english', 'green tea')
ORDER BY ts_rank(search, websearch_to_tsquery('english', 'green tea')) DESC;
```

`coalesce` matters: in SQL, text joined with `NULL` becomes `NULL`, so without it a product with no description could never be found.

For spelling mistakes, add the `pg_trgm` extension. This is enough for a great many apps.

## When to use Elasticsearch or OpenSearch

Autocomplete, typo tolerance, filter counts ("Brand: Apple (12)"), several languages with special rules, or many millions of documents. Smaller, simpler engines such as Meilisearch and Typesense are also good for product search.

**It is a copy, not the truth.** Keep the real data in PostgreSQL and send changes to the search engine.

```mermaid
flowchart LR
    A[App] -->|write| P[(PostgreSQL)]
    P -->|outbox or change capture| Q[Queue] --> E[(Search engine)]
    A -->|search| E
```

Don't write to both directly from the request. If the second write fails, they disagree forever. Lesson 36 explains the **outbox pattern**. Also keep a command that rebuilds the whole index from the database.

## Search by meaning

**Vector search** turns text into numbers so that "cheap phone" can find "affordable mobile". **Hybrid search** combines it with BM25 and is often better than either one alone. See lesson 34.

## Example

[`example.py`](example.py) builds an inverted index with BM25 in about 40 lines.

## Exercise

Make matches in the title count three times as much as in the body.

Tried it yourself? → [Solution](../../solutions/19_title_boost.py)

## Check yourself

1. Why is `LIKE '%tea%'` slow even with a normal index?
2. The search engine is lost. What did you lose?

<details><summary>Answers</summary>

1. The pattern starts with a wildcard, so the sorted order of a B-tree index doesn't help.
2. Nothing permanent, if PostgreSQL holds the truth. You rebuild the index.
</details>

**Next:** [20 · Object storage and files](../20-object-storage/README.md)
