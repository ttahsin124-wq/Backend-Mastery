"""Lesson 44: at most 3 calls in ANY 10 seconds."""

from collections import defaultdict, deque


class SlidingWindow:
    def __init__(self, limit: int, seconds: float) -> None:
        self.limit, self.seconds = limit, seconds
        self.calls: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, user: str, now: float) -> bool:
        times = self.calls[user]
        while times and times[0] <= now - self.seconds:
            times.popleft()  # O(1); with a list this would be O(n)
        if len(times) >= self.limit:
            return False
        times.append(now)
        return True


limiter = SlidingWindow(limit=3, seconds=10)
answers = {second: limiter.allow("rahim", second) for second in (8, 9, 9.5, 10, 11, 18, 18.5)}
print(answers)
# A fixed window (0-10, 10-20) would have allowed the calls at 10 and 11.
assert answers == {8: True, 9: True, 9.5: True, 10: False, 11: False, 18: True, 18.5: False}
assert limiter.allow("karim", 10)  # every user has their own window
assert len(limiter.calls["rahim"]) <= 3
# Users who never return still use memory. With Redis, a TTL on each key solves that.
