"""One place that turns every error into a safe, consistent answer."""

import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

logging.basicConfig(format="LOG %(levelname)s %(message)s")
logger = logging.getLogger("app")
app = FastAPI()


class AppError(Exception):
    """Parent of every error we expect."""

    status = 400
    title = "Bad request"


class NotFound(AppError):
    status = 404
    title = "Not found"


class OutOfStock(AppError):
    status = 409
    title = "Out of stock"


def problem(status: int, title: str, detail: str, **extra: str) -> JSONResponse:
    return JSONResponse(
        {"type": "about:blank", "title": title, "status": status, "detail": detail, **extra},
        status_code=status,
        media_type="application/problem+json",
    )


@app.exception_handler(AppError)
def expected_error(_request: Request, error: AppError) -> JSONResponse:
    return problem(error.status, error.title, str(error))


@app.exception_handler(Exception)
def unexpected_error(request: Request, error: Exception) -> JSONResponse:
    error_id = uuid.uuid4().hex[:8]
    # Everything for us (exc_info=error also prints the full traceback) ...
    logger.error("error_id=%s path=%s error=%r", error_id, request.url.path, error)
    # ... and nothing private for the client.
    return problem(500, "Internal error", "Something went wrong.", error_id=error_id)


@app.get("/products/{product_id}")
def read_product(product_id: int):
    if product_id == 13:
        raise RuntimeError("password=hunter2 at /srv/app/db.py")  # a "bug" with a secret
    if product_id > 100:
        raise NotFound(f"No product with id {product_id}")
    return {"id": product_id}


client = TestClient(app, raise_server_exceptions=False)

missing = client.get("/products/999")
print(missing.status_code, missing.json())
assert missing.status_code == 404

crash = client.get("/products/13")
print(crash.status_code, crash.json())
assert crash.status_code == 500
assert "hunter2" not in crash.text  # the secret stays in our logs
