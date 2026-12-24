"""Lesson 08: a Decimal price survives the trip through JSON."""

from datetime import UTC, datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class ProductIn(BaseModel):
    name: str
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class ProductOut(ProductIn):
    id: int
    created_at: datetime


product = ProductOut(id=1, name="Tea", price=Decimal("20.10"), created_at=datetime.now(UTC))
text = product.model_dump_json()
print(text)  # the price is text in JSON: "20.10"

assert '"20.10"' in text
back = ProductOut.model_validate_json(text)
assert back.price == Decimal("20.10")  # exactly the same
assert back == product
