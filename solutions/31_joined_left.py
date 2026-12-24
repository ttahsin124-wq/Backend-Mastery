"""Lesson 31: tell the others when somebody joins or leaves."""

import asyncio

from fastapi import FastAPI, WebSocket
from fastapi.testclient import TestClient

app = FastAPI()
mailboxes: set[asyncio.Queue[str]] = set()


def tell_everybody(text: str) -> None:
    for mailbox in mailboxes:
        if not mailbox.full():
            mailbox.put_nowait(text)


@app.websocket("/chat")
async def chat(socket: WebSocket, name: str):
    await socket.accept()
    tell_everybody(f"{name} joined")  # before adding the own mailbox: only OTHERS see it
    mailbox: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
    mailboxes.add(mailbox)

    async def deliver() -> None:
        while True:
            await socket.send_text(await mailbox.get())

    delivery = asyncio.create_task(deliver())
    try:
        async for text in socket.iter_text():
            tell_everybody(f"{name}: {text}")
    finally:  # runs on a normal goodbye AND when the connection breaks
        delivery.cancel()
        mailboxes.discard(mailbox)
        tell_everybody(f"{name} left")


with TestClient(app) as client, client.websocket_connect("/chat?name=Rahim") as rahim:
    with client.websocket_connect("/chat?name=Karim") as karim:
        assert rahim.receive_text() == "Karim joined"
        karim.send_text("Hi!")
        assert rahim.receive_text() == "Karim: Hi!"
    assert rahim.receive_text() == "Karim left"
print("joined and left messages work")
