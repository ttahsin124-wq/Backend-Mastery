"""Lesson 18: GET /top-products cached for 30 seconds and cleared by a sale."""

import json
from collections import Counter

import fakeredis
from fastapi import FastAPI
from fastapi.testclient import TestClient

cache = fakeredis.FakeRedis(decode_responses=True)
app = FastAPI()
sales = Counter({"Tea": 5, "Rice": 3})  # pretends to be a database
KEY = "top-products"
database_reads = 0


@app.get("/top-products")
def top_products() -> list[str]:
    global database_reads
    saved = cache.get(KEY)
    if saved is not None:
        return json.loads(saved)
    database_reads += 1
    result = [name for name, _count in sales.most_common(3)]
    cache.set(KEY, json.dumps(result), ex=30)
    return result


@app.post("/sales/{product}", status_code=201)
def sell(product: str, quantity: int):
    sales[product] += quantity  # 1. change the truth
    cache.delete(KEY)  # 2. remove the old answer


client = TestClient(app)
assert client.get("/top-products").json() == ["Tea", "Rice"]
client.get("/top-products")
assert database_reads == 1
assert 0 < cache.ttl(KEY) <= 30

client.post("/sales/Rice?quantity=10")
assert client.get("/top-products").json() == ["Rice", "Tea"]
print("cached, and correct again after a sale")
# Think: with 100 sales per second this cache would always be empty.
# Then it's better to delete nothing and accept an answer that is 30 seconds old.
