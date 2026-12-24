"""Cache-aside with stampede protection, plus a rate limiter."""

import json
import random
import threading
import time

import fakeredis

cache = fakeredis.FakeRedis(decode_responses=True)
# With a real server:  cache = redis.Redis(host="localhost", decode_responses=True)

DATABASE = {7: {"id": 7, "name": "Tea", "price": 2000}}
database_reads = 0


def slow_database_read(product_id: int) -> dict | None:
    global database_reads
    database_reads += 1
    time.sleep(0.05)
    return DATABASE.get(product_id)


def get_product(product_id: int) -> dict | None:
    key = f"product:{product_id}"
    for _attempt in range(100):
        saved = cache.get(key)
        if saved is not None:
            return json.loads(saved)  # hit

        # Miss. Only ONE caller gets the lock (nx = "only if it does not exist").
        if cache.set(f"lock:{key}", "1", nx=True, ex=5):
            try:
                product = slow_database_read(product_id)
                ttl = 60 + random.randint(0, 10) if product else 5  # cache "not found" briefly
                cache.set(key, json.dumps(product), ex=ttl)
                return product
            finally:
                cache.delete(f"lock:{key}")
        time.sleep(0.01)  # someone else is reading the database; look again soon
    return slow_database_read(product_id)


def update_price(product_id: int, price: int) -> None:
    DATABASE[product_id] = DATABASE[product_id] | {"price": price}  # 1. the truth first
    cache.delete(f"product:{product_id}")  # 2. then remove the old copy


threads = [threading.Thread(target=get_product, args=(7,)) for _ in range(50)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print(f"50 requests at the same moment -> {database_reads} database read(s)")
assert database_reads == 1

update_price(7, 2500)
assert get_product(7)["price"] == 2500
print("after the update the new price is visible:", get_product(7)["price"])

get_product(404)
get_product(404)
assert database_reads == 3  # the second "not found" came from the cache


def allowed(user: str, limit: int = 3, window_seconds: int = 60) -> bool:
    """Fixed-window rate limiter: at most `limit` calls per window."""
    key = f"rate:{user}:{int(time.time()) // window_seconds}"
    pipeline = cache.pipeline()  # both commands go together
    pipeline.incr(key)
    pipeline.expire(key, window_seconds)
    return pipeline.execute()[0] <= limit


answers = [allowed("rahim") for _ in range(5)]
print("rate limiter:", answers)
assert answers.count(True) >= 3
