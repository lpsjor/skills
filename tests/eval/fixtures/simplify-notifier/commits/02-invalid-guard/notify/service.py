from __future__ import annotations

from typing import List

from notify.sender import Message, Sender

ENABLE_BATCHING = False


class NotificationService:
    def __init__(self, sender: Sender) -> None:
        self._sender = sender
        self._batch: List[Message] = []

    def deliver(self, msg: Message) -> None:
        if msg.to.endswith("@test.invalid"):
            return
        if ENABLE_BATCHING:
            self._batch.append(msg)
            return
        self._sender.send(msg)

    async def deliver_async(self, msg: Message) -> None:
        if msg.to.endswith("@test.invalid"):
            return
        if ENABLE_BATCHING:
            self._batch.append(msg)
            return
        await self._sender.send_async(msg)
