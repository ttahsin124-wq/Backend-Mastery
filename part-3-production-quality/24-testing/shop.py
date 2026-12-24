"""A small app to test. The tests are in test_shop.py."""

from typing import Annotated, Protocol

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

FREE_DELIVERY_FROM = 100_000  # paisa
DELIVERY_FEE = 6_000


def delivery_fee(subtotal: int) -> int:
    if subtotal < 0:
        raise ValueError("subtotal can't be negative")
    return 0 if subtotal >= FREE_DELIVERY_FROM else DELIVERY_FEE


class SmsSender(Protocol):
    def send(self, phone: str, text: str) -> None: ...


class RealSms:
    def send(self, phone: str, text: str) -> None:
        raise RuntimeError("This would cost money. Tests must never come here.")


def get_sms() -> SmsSender:
    return RealSms()


class OrderIn(BaseModel):
    phone: str
    subtotal: int = Field(gt=0)


app = FastAPI()


@app.post("/orders", status_code=201)
def create_order(order: OrderIn, sms: Annotated[SmsSender, Depends(get_sms)]):
    total = order.subtotal + delivery_fee(order.subtotal)
    sms.send(order.phone, f"Your order is confirmed. Total: {total / 100:.2f} taka")
    return {"total": total}
