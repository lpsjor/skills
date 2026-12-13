from __future__ import annotations

from notify.sender import Message
from notify.service import NotificationService


async def handle_reset(service: NotificationService, email: str) -> None:
    await service.deliver_async(Message(to=email, subject="Reset", body="Reset link"))
