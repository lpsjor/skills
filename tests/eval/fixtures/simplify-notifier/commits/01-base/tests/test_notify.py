import asyncio
import unittest

from app.reset import handle_reset
from app.signup import handle_signup
from notify.facade import NotifierFacade
from notify.schema import to_wire
from notify.sender import EmailSender, Message
from notify.service import NotificationService


class TestNotify(unittest.TestCase):
    def test_signup_and_reset(self) -> None:
        sender = EmailSender()
        service = NotificationService(sender)
        facade = NotifierFacade(service)
        handle_signup(facade, "a@example.com")
        asyncio.run(handle_reset(service, "b@example.com"))
        self.assertEqual(len(sender.sent), 2)
        self.assertEqual(
            to_wire(sender.sent[0]),
            {"recipient": "a@example.com", "subject": "Welcome", "body": "Thanks for signing up"},
        )
