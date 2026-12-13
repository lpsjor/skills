from __future__ import annotations

from notify.sender import Message
from notify.service import NotificationService


class NotifierFacade:
    def __init__(self, service: NotificationService) -> None:
        self._service = service

    def notify(self, to: str, subject: str, body: str) -> None:
        self._service.deliver(Message(to=to, subject=subject, body=body))
