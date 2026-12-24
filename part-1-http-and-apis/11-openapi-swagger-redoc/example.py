"""Documentation that explains success AND failure.

See it in the browser:  fastapi dev example.py   then open /docs and /redoc
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Tea Shop API",
    version="1.2.0",
    description="Order tea online. Prices are in **paisa**.",
    openapi_tags=[{"name": "orders", "description": "Create and read orders"}],
)


class Problem(BaseModel):
    detail: str


class OrderIn(BaseModel):
    product_id: int = Field(description="Id from GET /products", examples=[7])
    quantity: int = Field(gt=0, le=20, examples=[2])


class OrderOut(OrderIn):
    id: int


@app.post(
    "/orders",
    status_code=201,
    tags=["orders"],
    summary="Place an order",
    operation_id="placeOrder",  # becomes the method name in generated clients
    responses={409: {"model": Problem, "description": "Not enough stock"}},
)
def place_order(order: OrderIn) -> OrderOut:
    """Reserves the stock and creates the order.

    The order is cancelled automatically if it isn't paid within 30 minutes.
    """
    if order.quantity > 10:
        raise HTTPException(409, "Only 10 units are left")
    return OrderOut(id=1, **order.model_dump())


@app.get("/old-orders", deprecated=True, tags=["orders"])
def old_orders() -> list[OrderOut]:
    return []


if __name__ == "__main__":
    document = app.openapi()
    operation = document["paths"]["/orders"]["post"]
    print("OpenAPI version:", document["openapi"])
    print("Summary:", operation["summary"])
    print("Documented responses:", sorted(operation["responses"]))
    assert {"201", "409", "422"} <= set(operation["responses"])

    from fastapi.testclient import TestClient

    client = TestClient(app)
    assert "swagger" in client.get("/docs").text.lower()
    assert "redoc" in client.get("/redoc").text.lower()
