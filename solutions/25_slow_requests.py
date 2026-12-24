"""Lesson 25: an orders counter and a log event for slow requests."""

import time

import structlog
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from prometheus_client import Counter, generate_latest
from structlog.testing import capture_logs

SLOW_MS = 100  # the exercise says 500; shorter here, so the example is quick
ORDERS = Counter("orders_created_total", "Orders created")
log = structlog.get_logger()
app = FastAPI()


@app.middleware("http")
async def watch(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    if ms > SLOW_MS:
        log.warning("slow_request", path=request.url.path, ms=round(ms))
    return response


@app.post("/orders", status_code=201)
def create_order():
    ORDERS.inc()  # count the business event itself, not the request


@app.get("/report")
def report():
    time.sleep(0.15)  # fine in a plain `def`


client = TestClient(app)
with capture_logs() as logs:  # structlog's own helper for tests
    client.post("/orders")
    client.post("/orders")
    client.get("/report")

print(logs)
assert [entry["path"] for entry in logs if entry["event"] == "slow_request"] == ["/report"]
assert "orders_created_total 2.0" in generate_latest().decode()
