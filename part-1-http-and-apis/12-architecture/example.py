"""Controller -> service -> repository, plus middleware and request context."""

import uuid
from contextvars import ContextVar
from typing import Annotated, Protocol

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel

# ---------- request context: each request has its own value ----------
request_id: ContextVar[str] = ContextVar("request_id", default="-")


def log(message: str) -> None:
    print(f"[{request_id.get()}] {message}")  # nobody had to pass the id here


# ---------- repository: knows storage, knows no rules ----------
class StockRepository(Protocol):
    def get(self, product_id: int) -> int: ...
    def set(self, product_id: int, quantity: int) -> None: ...


class MemoryStock:
    def __init__(self, stock: dict[int, int]) -> None:
        self.stock = stock

    def get(self, product_id: int) -> int:
        return self.stock.get(product_id, 0)

    def set(self, product_id: int, quantity: int) -> None:
        self.stock[product_id] = quantity


# ---------- service: knows the rules, knows no HTTP and no SQL ----------
class OutOfStock(Exception):
    pass


class OrderService:
    def __init__(self, repository: StockRepository) -> None:
        self.repository = repository

    def place(self, product_id: int, quantity: int) -> int:
        available = self.repository.get(product_id)
        if quantity > available:
            raise OutOfStock(f"only {available} left")
        self.repository.set(product_id, available - quantity)
        log(f"sold {quantity} of product {product_id}")
        return available - quantity


# ---------- dependency injection: connects the layers ----------
REAL_STOCK = MemoryStock({7: 5})


def get_repository() -> StockRepository:
    return REAL_STOCK


def get_service(repository: Annotated[StockRepository, Depends(get_repository)]) -> OrderService:
    return OrderService(repository)


ServiceDep = Annotated[OrderService, Depends(get_service)]

# ---------- controller: knows HTTP only ----------
app = FastAPI()


class OrderIn(BaseModel):
    product_id: int
    quantity: int


@app.post("/orders", status_code=201)
def create_order(order: OrderIn, service: ServiceDep):
    return {"left": service.place(order.product_id, order.quantity)}


@app.exception_handler(OutOfStock)
def out_of_stock(_request: Request, error: OutOfStock) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    token = request_id.set(uuid.uuid4().hex[:8])
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id.get()
        return response
    finally:
        request_id.reset(token)


client = TestClient(app)
ok = client.post("/orders", json={"product_id": 7, "quantity": 2})
print(ok.status_code, ok.json(), ok.headers["x-request-id"])
assert ok.json() == {"left": 3}
assert client.post("/orders", json={"product_id": 7, "quantity": 99}).status_code == 409

# In a test, swap the repository without changing any other line:
app.dependency_overrides[get_repository] = lambda: MemoryStock({7: 1000})
assert client.post("/orders", json={"product_id": 7, "quantity": 99}).json() == {"left": 901}

# And the service works with no web server at all:
assert OrderService(MemoryStock({1: 1})).place(1, 1) == 0
