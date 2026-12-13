from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


@dataclass
class Message:
    to: str
    subject: str
    body: str


class Sender(ABC):
    @abstractmethod
    def send(self, msg: Message) -> None:
        raise NotImplementedError

    @abstractmethod
    async def send_async(self, msg: Message) -> None:
        raise NotImplementedError


class EmailSender(Sender):
    def __init__(self) -> None:
        self.sent: List[Message] = []

    def send(self, msg: Message) -> None:
        self.sent.append(msg)

    async def send_async(self, msg: Message) -> None:
        self.send(msg)
