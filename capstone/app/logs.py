"""Structured logs and a request id for every request (lesson 25)."""

import re
import time
import uuid

import structlog
from fastapi import FastAPI, Request

log = structlog.get_logger()


def configure_logs(environment: str) -> None:
    pretty = environment == "dev"
    renderer = (
        [structlog.dev.ConsoleRenderer()]
        if pretty
        else [structlog.processors.dict_tracebacks, structlog.processors.JSONRenderer()]
    )
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            *renderer,
        ]
    )


def add_request_logs(app: FastAPI) -> None:
    @app.middleware("http")
    async def observe(request: Request, call_next):
        # Accept an id from outside only if it looks harmless.
        given = request.headers.get("X-Request-ID", "")
        request_id = given if re.fullmatch(r"[\w-]{1,64}", given) else uuid.uuid4().hex
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)
        start = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Content-Type-Options"] = "nosniff"
            return response
        finally:
            route = getattr(request.scope.get("route"), "path", "unknown")
            log.info(
                "request_finished",
                method=request.method,
                route=route,
                status=status,
                ms=round((time.perf_counter() - start) * 1000, 1),
            )
