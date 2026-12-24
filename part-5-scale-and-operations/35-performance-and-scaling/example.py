"""Measure, find the slow part, fix it, measure again. And: why averages lie."""

import cProfile
import pstats
import statistics
import time


# ---------- 1. a slow report ----------
def find_customer(customers: list[dict], customer_id: int) -> dict:
    return next(customer for customer in customers if customer["id"] == customer_id)


def slow_report(customers: list[dict], orders: list[dict]) -> int:
    total = 0
    for order in orders:
        customer = find_customer(customers, order["customer_id"])  # searches from the start
        total += order["amount"] if customer["active"] else 0
    return total


def fast_report(customers: list[dict], orders: list[dict]) -> int:
    by_id = {customer["id"]: customer for customer in customers}  # an "index" in memory
    return sum(order["amount"] for order in orders if by_id[order["customer_id"]]["active"])


customers = [{"id": number, "active": number % 3 != 0} for number in range(2000)]
orders = [{"customer_id": number % 2000, "amount": 10} for number in range(6000)]

profiler = cProfile.Profile()
slow_answer = profiler.runcall(slow_report, customers, orders)
print("Who used the time? (the profiler knows, guessing doesn't)")
statistics_table = pstats.Stats(profiler)
for (_file, _line, name), row in sorted(
    statistics_table.stats.items(), key=lambda item: -item[1][2]
)[:2]:
    print(f"   {name:<20} calls: {row[0]:>9,}   seconds: {row[2]:.2f}")


def seconds(function) -> float:
    start = time.perf_counter()
    function(customers, orders)
    return time.perf_counter() - start


before, after = seconds(slow_report), seconds(fast_report)
print(f"before {before * 1000:.0f} ms, after {after * 1000:.1f} ms: {before / after:.0f}x faster")
assert fast_report(customers, orders) == slow_answer  # still correct!
assert after < before / 10

# ---------- 2. averages lie ----------
response_times = [50] * 95 + [6000] * 5  # milliseconds
percentiles = statistics.quantiles(response_times, n=100)
print("\n95 requests take 50 ms, 5 requests take 6 seconds")
print(f"   average {statistics.mean(response_times):.0f} ms <- describes nobody")
print(f"   p50     {percentiles[49]:.0f} ms <- the typical user is happy")
print(f"   p99     {percentiles[98]:.0f} ms <- some users are leaving")
