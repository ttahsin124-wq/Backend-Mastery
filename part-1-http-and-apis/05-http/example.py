"""HTTP in action: status codes, ETag caching and a CORS preflight."""

import hashlib
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://shop.example.com"],  # name real sites, not "*"
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

ARTICLES = {1: "HTTP is only text."}


@app.get("/articles/{article_id}")
def read_article(
    article_id: int,
    response: Response,
    if_none_match: Annotated[str | None, Header()] = None,
):
    if article_id not in ARTICLES:
        raise HTTPException(status_code=404, detail="Article not found")

    text = ARTICLES[article_id]
    etag = '"' + hashlib.sha256(text.encode()).hexdigest()[:16] + '"'
    if if_none_match == etag:
        return Response(status_code=304, headers={"ETag": etag})  # no body needed
    response.headers["ETag"] = etag
    return {"id": article_id, "text": text}


client = TestClient(app)  # calls the app directly, without a real network

first = client.get("/articles/1")
print("first request: ", first.status_code, first.json(), first.headers["etag"])

second = client.get("/articles/1", headers={"If-None-Match": first.headers["etag"]})
print("second request:", second.status_code, "body bytes:", len(second.content))
assert second.status_code == 304

assert client.get("/articles/99").status_code == 404
assert client.delete("/articles/1").status_code == 405  # method not allowed

preflight = {"Access-Control-Request-Method": "POST"}
good = client.options("/articles/1", headers={"Origin": "https://shop.example.com", **preflight})
bad = client.options("/articles/1", headers={"Origin": "https://evil.example", **preflight})
print("preflight from our shop:", good.status_code, "| from a stranger:", bad.status_code)
assert good.headers["access-control-allow-origin"] == "https://shop.example.com"
assert "access-control-allow-origin" not in bad.headers
