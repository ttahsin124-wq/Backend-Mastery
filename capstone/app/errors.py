"""Our own errors, translated to HTTP in one place (lesson 13)."""

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

log = structlog.get_logger()


class AppError(Exception):
    status = 400
    title = "Bad request"
    headers: dict[str, str] = {}


class NotFound(AppError):
    status = 404
    title = "Not found"


class Conflict(AppError):
    status = 409
    title = "Conflict"


class NotLoggedIn(AppError):
    status = 401
    title = "Not logged in"
    headers = {"WWW-Authenticate": "Bearer"}


def _answer(
    status: int, title: str, detail: str, headers: dict[str, str] | None = None
) -> JSONResponse:
    content = {"type": "about:blank", "title": title, "status": status, "detail": detail}
    return JSONResponse(content, status, headers, media_type="application/problem+json")


def add_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def expected(_request: Request, error: AppError) -> JSONResponse:
        return _answer(error.status, error.title, str(error), error.headers)

    @app.exception_handler(Exception)
    def unexpected(request: Request, error: Exception) -> JSONResponse:
        log.error("unexpected_error", path=request.url.path, exc_info=error)
        return _answer(500, "Internal error", "Something went wrong. Please try again later.")
