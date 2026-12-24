"""Stop a real server while a request is running. The request must still succeed."""

import asyncio
import signal
import socket
import subprocess
import sys
import threading
import time
from collections.abc import AsyncIterator
from typing import Annotated

import httpx2
from fastapi import Depends, FastAPI


async def database_pool() -> AsyncIterator[str]:
    print("SERVER: open database pool", flush=True)
    yield "pool"
    print("SERVER: close database pool", flush=True)


Pool = Annotated[str, Depends(database_pool, scope="lifespan")]  # once per process
app = FastAPI()


@app.get("/slow")
async def slow(pool: Pool):
    print("SERVER: slow request started", flush=True)
    await asyncio.sleep(1)
    print("SERVER: slow request finished, still using the", pool, flush=True)
    return {"done": True}


def main() -> None:
    with socket.socket() as probe:  # find a free port
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]

    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "example:app", "--port", str(port)]
        + ["--timeout-graceful-shutdown", "5", "--log-level", "warning"],
        cwd=sys.path[0],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        url = f"http://127.0.0.1:{port}"
        for _ in range(100):  # wait until it answers
            try:
                httpx2.get(url + "/openapi.json", trust_env=False)
                break
            except httpx2.ConnectError:
                time.sleep(0.1)

        answers: list[int] = []
        request = threading.Thread(
            target=lambda: answers.append(
                httpx2.get(url + "/slow", trust_env=False, timeout=10).status_code
            )
        )
        request.start()
        time.sleep(0.4)
        print("US:     send SIGTERM in the middle of the request")
        server.send_signal(signal.SIGTERM)
        request.join()
        output, _ = server.communicate(timeout=10)
        print(output)
        print("US:     the request got", answers)
        assert answers == [200]
        assert output.index("slow request finished") < output.index("close database pool")
    finally:
        server.kill()


if __name__ == "__main__":
    main()
