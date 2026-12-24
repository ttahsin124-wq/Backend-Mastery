"""Lesson 60: the agent stops BEFORE its budget is used up."""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    finished: bool = False


class Budget:
    def __init__(self, limit: float, input_price: float, output_price: float) -> None:
        self.limit, self.spent = limit, 0.0
        self.input_price, self.output_price = input_price, output_price  # per million tokens

    def cost(self, input_tokens: int, output_tokens: int) -> float:
        return (input_tokens * self.input_price + output_tokens * self.output_price) / 1e6

    def can_afford(self, input_tokens: int, max_output: int) -> bool:
        # Count the WORST case: the model may use all of max_output.
        return self.spent + self.cost(input_tokens, max_output) <= self.limit

    def add(self, reply: Reply) -> None:
        self.spent += self.cost(reply.input_tokens, reply.output_tokens)


def run(model: Callable[[int], Reply], budget: Budget, max_output: int = 500) -> str:
    history_tokens = 1000
    while budget.can_afford(history_tokens, max_output):
        reply = model(history_tokens)
        budget.add(reply)
        if reply.finished:
            return reply.text
        # The history grows, so every step costs more than the one before.
        history_tokens += reply.output_tokens + 800
    return f"I stopped to stay inside the budget (used ${budget.spent:.4f})."


def endless(history: int) -> Reply:
    return Reply("still thinking", history, 400)


def quick(history: int) -> Reply:
    return Reply("Done!", history, 50, finished=True)


# Example prices. Look up the real ones, and keep them in your settings.
budget = Budget(limit=0.05, input_price=1, output_price=5)
answer = run(endless, budget)
print(answer)
assert answer.startswith("I stopped") and 0.03 < budget.spent <= 0.05
assert run(quick, Budget(limit=0.05, input_price=1, output_price=5)) == "Done!"
