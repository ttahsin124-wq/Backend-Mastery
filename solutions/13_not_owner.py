"""Lesson 13: a new error needs no new handler, and a bug never leaks its message."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

app = FastAPI()


class AppError(Exception):
    status = 400


class NotOwner(AppError):  # this is the whole solution: the handler stays the same
    status = 403


@app.exception_handler(AppError)
def expected(_request: Request, error: AppError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, error.status)


@app.exception_handler(Exception)
def unexpected(_request: Request, _error: Exception) -> JSONResponse:
    return JSONResponse({"detail": "Something went wrong."}, 500)


@app.delete("/posts/{post_id}")
def delete_post(post_id: int):
    if post_id == 0:
        return 1 / 0  # a bug
    raise NotOwner("Only the author may delete this post")


client = TestClient(app, raise_server_exceptions=False)
assert client.delete("/posts/5").status_code == 403

crash = client.delete("/posts/0")
assert crash.status_code == 500
assert "division" not in crash.text and "Zero" not in crash.text
print("403 works, and the bug stays private")
