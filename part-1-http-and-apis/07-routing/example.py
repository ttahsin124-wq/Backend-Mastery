"""Path parameters, query parameters, route order, routers and versions."""

from typing import Annotated, Literal

from fastapi import APIRouter, FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()
users = APIRouter(prefix="/users", tags=["users"])


@users.get("/me")  # the fixed path must come BEFORE the dynamic one
def read_me():
    return {"who": "the logged-in user"}


@users.get("/{user_id}")
def read_user(user_id: int):
    return {"who": user_id}


@users.get("/{user_id}/orders")
def list_orders(
    user_id: int,
    status: Literal["paid", "pending"] | None = None,  # only these values are allowed
    page: Annotated[int, Query(ge=1)] = 1,
):
    return {"user_id": user_id, "status": status, "page": page}


app.include_router(users, prefix="/v1")


@app.get("/v2/users/{user_id}", tags=["users"])  # v2 changed the shape of the answer
def read_user_v2(user_id: int):
    return {"user": {"id": user_id}}


client = TestClient(app)
for url in [
    "/v1/users/me",
    "/v1/users/42",
    "/v1/users/42/orders?status=paid&page=2",
    "/v2/users/42",
    "/v1/users/abc",
    "/v1/users/42/orders?page=0",
]:
    response = client.get(url)
    print(response.status_code, url)

assert client.get("/v1/users/me").json() == {"who": "the logged-in user"}
assert client.get("/v1/users/abc").status_code == 422
assert client.get("/v1/users/42/orders?status=stolen").status_code == 422
