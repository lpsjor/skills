from __future__ import annotations

from typing import Dict

from notify.sender import Message


def to_wire(msg: Message) -> Dict[str, str]:
    return {
        "recipient": msg.to,
        "subject": msg.subject,
        "body": msg.body,
    }
