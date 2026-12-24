"""Lesson 32: a Twilio adapter, tested with a fake client. No SMS is sent."""

import asyncio
from types import SimpleNamespace
from typing import Any

from twilio.base.exceptions import TwilioRestException


class SmsFailed(Exception):
    """Our own error, so business code never has to import Twilio."""


class TwilioSms:
    def __init__(self, client: Any, sender: str) -> None:
        self.client = client  # given from outside, so a test can give a fake
        self.sender = sender

    async def send(self, to: str, text: str) -> str:
        try:
            # The normal Twilio call blocks, so it runs in a thread (lesson 27).
            message = await asyncio.to_thread(
                self.client.messages.create, to=to, from_=self.sender, body=text
            )
        except TwilioRestException as error:
            raise SmsFailed("Twilio did not accept the message") from error
        return message.sid


class FakeMessages:
    def __init__(self) -> None:
        self.sent: list[dict] = []

    def create(self, **values: str) -> SimpleNamespace:
        if values["to"] == "+0":
            raise TwilioRestException(400, "/Messages", "invalid number")
        self.sent.append(values)
        return SimpleNamespace(sid="SM123")


async def main() -> None:
    messages = FakeMessages()
    sms = TwilioSms(SimpleNamespace(messages=messages), sender="+15005550006")

    assert await sms.send("+8801712345678", "Hi") == "SM123"
    assert messages.sent == [{"to": "+8801712345678", "from_": "+15005550006", "body": "Hi"}]
    try:
        await sms.send("+0", "Hi")
        raise AssertionError("should fail")
    except SmsFailed:
        print("the adapter works, and no SMS was paid for")
    # Real use: TwilioSms(twilio.rest.Client(account_sid, auth_token), sender="...")


asyncio.run(main())
