"""A chat room (WebSocket) and a progress bar (SSE)."""

import asyncio
from collections import defaultdict
from collections.abc import AsyncIterable

from fastapi import FastAPI, WebSocket
from fastapi.sse import EventSourceResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()


class Room:
    """Every member has a small mailbox, so one slow member can't block the others."""

    def __init__(self) -> None:
        self.mailboxes: set[asyncio.Queue[str]] = set()

    def join(self) -> asyncio.Queue[str]:
        mailbox: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
        self.mailboxes.add(mailbox)
        return mailbox

    def leave(self, mailbox: asyncio.Queue[str]) -> None:
        self.mailboxes.discard(mailbox)

    def send_to_all(self, text: str) -> None:
        for mailbox in self.mailboxes:
            if not mailbox.full():  # backpressure: a full mailbox loses the message
                mailbox.put_nowait(text)


rooms: dict[str, Room] = defaultdict(Room)


@app.websocket("/chat/{room_name}")
async def chat(socket: WebSocket, room_name: str, name: str):
    # Real app: check a ticket or cookie, the Origin header and room permission here.
    await socket.accept()
    room = rooms[room_name]
    mailbox = room.join()

    async def deliver() -> None:
        while True:
            await socket.send_text(await mailbox.get())

    delivery = asyncio.create_task(deliver())
    try:
        async for text in socket.iter_text():  # ends when the client disconnects
            room.send_to_all(f"{name}: {text}")
    finally:
        delivery.cancel()
        room.leave(mailbox)


class Progress(BaseModel):
    percent: int


@app.get("/progress", response_class=EventSourceResponse)
async def progress() -> AsyncIterable[Progress]:
    for percent in (0, 50, 100):
        yield Progress(percent=percent)
        await asyncio.sleep(0.05)


with TestClient(app) as client:
    with (
        client.websocket_connect("/chat/python?name=Rahim") as rahim,
        client.websocket_connect("/chat/python?name=Karim") as karim,
    ):
        rahim.send_text("Assalamu alaikum!")
        assert karim.receive_text() == rahim.receive_text() == "Rahim: Assalamu alaikum!"
        karim.send_text("Walaikum assalam!")
        message = rahim.receive_text()
        print("Rahim's screen:", message)
        assert message == "Karim: Walaikum assalam!"

    response = client.get("/progress")
    print("\nSSE as it travels over the network:\n" + response.text)
    assert response.headers["content-type"].startswith("text/event-stream")
    assert '{"percent":100}' in response.text
