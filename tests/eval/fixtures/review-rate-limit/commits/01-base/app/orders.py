from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Order:
    id: str
    user_id: str
    amount_cents: int
