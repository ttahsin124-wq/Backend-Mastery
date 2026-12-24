"""The numbers behind reliability."""

import math
import random

MINUTES = 30 * 24 * 60

print("How long may we be down in 30 days?")
for target in (0.99, 0.999, 0.9999):
    print(f"   {target:.2%}: {MINUTES * (1 - target):6.1f} minutes")
assert round(MINUTES * 0.001, 1) == 43.2

in_a_row = math.prod([0.999] * 5)
parallel = 1 - (1 - 0.99) ** 2
print(f"five services in a row, 99.9% each: {in_a_row:.2%}")
print(f"two servers side by side, 99% each: {parallel:.2%}")
assert round(in_a_row, 4) == 0.995 and round(parallel, 4) == 0.9999


# ---------- burn rate ----------
def burn_rate(errors: int, requests: int, slo: float) -> float:
    """1 = the budget lasts exactly 30 days. 10 = it is gone after 3 days."""
    return (errors / requests) / (1 - slo) if requests else 0.0


def decide(long_window: float, short_window: float) -> str:
    # Two windows: the long one proves it is serious, the short one that it's STILL happening.
    if long_window > 14.4 and short_window > 14.4:
        return "wake someone up"
    if long_window > 1 and short_window > 1:
        return "ticket for tomorrow"
    return "nothing"


cases = {
    "normal day": (50, 100_000, 5, 10_000),
    "half broken": (2_000, 100_000, 250, 10_000),
    "slowly worse": (300, 100_000, 30, 10_000),
    "was bad, is over": (2_000, 100_000, 1, 10_000),
}
for name, (errors, requests, recent_errors, recent_requests) in cases.items():
    long, short = (
        burn_rate(errors, requests, 0.999),
        burn_rate(recent_errors, recent_requests, 0.999),
    )
    print(f"   {name:<17} burn {long:4.1f} / {short:4.1f} -> {decide(long, short)}")
assert decide(burn_rate(2_000, 100_000, 0.999), burn_rate(1, 10_000, 0.999)) == "nothing"


# ---------- why a busy server suddenly becomes slow ----------
def average_time(load: float, requests: int = 200_000) -> float:
    """One worker, 10 ms of work per request on average, random arrivals."""
    random.seed(7)
    clock = free_at = total = 0.0
    for _ in range(requests):
        clock += random.expovariate(load / 10)
        free_at = max(free_at, clock) + random.expovariate(1 / 10)
        total += free_at - clock
    return total / requests


times = {load: average_time(load) for load in (0.5, 0.8, 0.9, 0.95)}
print("time per request (the work itself takes 10 ms):")
for load, milliseconds in times.items():
    print(f"   {load:.0%} busy: {milliseconds:4.0f} ms {'#' * round(milliseconds / 5)}")
assert times[0.5] < 25 and times[0.95] > 5 * times[0.5]
