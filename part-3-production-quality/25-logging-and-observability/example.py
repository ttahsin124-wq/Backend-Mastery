"""Structured logs with a request id, hidden secrets, and Prometheus metrics."""

import time
import uuid

import structlog
from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

SECRET_NAMES = {"password", "token", "card_number"}


def hide_secrets(_logger, _method, event: dict) -> dict:
    """A structlog processor: it sees every log line before it is written."""
    return {key: "***" if key in SECRET_NAMES else value for key, value in event.items()}


structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,  # adds request_id by itself
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.format_exc_info,
        hide_secrets,
        structlog.processors.JSONRenderer(),  # on your laptop: structlog.dev.ConsoleRenderer()
    ]
)
log = structlog.get_logger()

REQUESTS = Counter("http_requests_total", "Requests", ["method", "route", "status"])
DURATION = Histogram("http_request_seconds", "Time per request", ["route"])

app = FastAPI()


@app.middleware("http")
async def observe(request: Request, call_next):
    structlog.contextvars.clear_contextvars()
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    structlog.contextvars.bind_contextvars(request_id=request_id[:64])

    start = time.perf_counter()
    status = 500  # stays 500 if the handler crashes
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id[:64]
        return response
    finally:
        seconds = time.perf_counter() - start
        # The template "/orders/{order_id}", never the real path with the number
        route = getattr(request.scope.get("route"), "path", "unknown")
        REQUESTS.labels(request.method, route, status).inc()
        DURATION.labels(route).observe(seconds)
        log.info("request_finished", route=route, status=status, ms=round(seconds * 1000, 1))


@app.get("/orders/{order_id}")
def read_order(order_id: int):
    log.info("order_read", order_id=order_id, token="secret-value")  # noqa: S106
    return {"id": order_id}


@app.get("/metrics", include_in_schema=False)  # keep it private in production
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


client = TestClient(app)
for number in (1, 2, 3):
    client.get(f"/orders/{number}", headers={"X-Request-ID": f"request-{number}"})

text = client.get("/metrics").text
line = next(row for row in text.splitlines() if row.startswith("http_requests_total{"))
print("\nmetric:", line)
assert line == 'http_requests_total{method="GET",route="/orders/{order_id}",status="200"} 3.0'
