# 61 · Files, batches and data pipelines

> **In one minute:** Large files and large tables must flow through your program in small pieces, never all at once. Import jobs must report errors per row and be safe to run again. Analytics belongs in another database than your customers' orders.

<details><summary><b>বাংলায় সহজ করে</b></summary>

পুকুরের সব পানি এক বালতিতে তোলা যায় না, কিন্তু পাইপ দিয়ে একটু একটু করে সব সরানো যায়। বড় ফাইলও তেমনি: পুরোটা memory তে না এনে **একটু একটু করে** পড়ো।

৫০০ student এর CSV এ ৩টা সারি ভুল থাকলে সব বাতিল না করে, কোন সারিতে কী ভুল সেটা জানাও। আর একই ফাইল দুবার দিলে যেন দুবার যোগ না হয়।

দোকানের ক্যাশ কাউন্টারে বসে সারা বছরের হিসাব মেলাতে গেলে customer দাঁড়িয়ে থাকবে। তাই হিসাবের কাজ আলাদা database (**data warehouse**) এ করো।
</details>

## Streaming instead of loading

| Bad | Good |
|---|---|
| `file.read()` | `for line in file` |
| `session.scalars(query).all()` | `.yield_per(1000)` |
| Build the whole CSV, then send | `StreamingResponse(generator())` |
| `OFFSET 1000000` | `WHERE id > :last ORDER BY id LIMIT 1000` |

Measure it: memory must stay flat when the file becomes ten times larger.

## A good import

1. Save the uploaded file, create a job, answer `202`
2. Read it row by row; check every row with Pydantic
3. Write in **batches** of about 1,000 rows, one transaction each
4. **Upsert:** `INSERT ... ON CONFLICT (sku) DO UPDATE`, so running it twice is harmless
5. Remember the **progress** to continue after a crash
6. Give back a report: 497 fine, 3 wrong, with line number and reason

PostgreSQL's **`COPY`** is by far the fastest way to load many rows. Load into a temporary table, check, then move.

## CSV traps

- Encoding: Excel often adds a BOM; read with `utf-8-sig`
- Separator `;` instead of `,`, and line breaks inside quotes → use the `csv` module, never `split(",")`
- Leading zeros: `01712345678` becomes `1712345678` in Excel
- **CSV injection:** a cell beginning with `=`, `+`, `-` or `@` can run as a formula when somebody opens your export. Put a `'` in front of such text.

## Changing millions of rows

`UPDATE big_table SET ...` for everything locks rows for a long time and causes bloat. Do it in small batches with a short pause (**backfill**), and watch the replication lag.

## Formats

| | Good for |
|---|---|
| CSV | People, Excel |
| JSON Lines (one object per line) | Logs, streaming |
| **Parquet** | Analytics: stored by column, compressed, typed |
| Avro, Protobuf | Events |

## Pipelines and warehouses

**OLTP** = many small changes (your app). **OLAP** = few large questions (analytics); column databases such as ClickHouse, BigQuery, Snowflake or DuckDB.

**ETL:** transform, then load. **ELT:** load raw data, then transform with SQL, often with **dbt**. An **orchestrator** (Airflow, Dagster, Prefect) runs the steps in order, repeats them and shows failures.

A **star schema** has one *fact* table (sales) and several *dimension* tables (product, day, shop).

Rules for pipelines: a run for one day can be repeated with the same result · keep the raw data · check the quality (row counts, missing values, duplicates) · say which time zone "a day" means.

## Example

[`example.py`](example.py): an import with a report, safe to repeat, with flat memory, and a streaming export.

## Exercise

Make the import continue after a crash: save the last finished line together with each batch.

Tried it yourself? → [Solution](../../solutions/61_resume_import.py)

## Check yourself

1. Why save the progress in the *same* transaction as the batch?
2. The report query makes the shop slow. Three possible solutions?

<details><summary>Answers</summary>

1. Otherwise a crash between the two loses or repeats a batch.
2. Run it on a read replica; use a materialized view; copy the data to a warehouse.
</details>

**Next:** [62 · Working in a team](../62-working-in-a-team/README.md)
