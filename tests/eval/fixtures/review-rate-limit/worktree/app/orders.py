from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from app.users import UserRepo


@dataclass
class Order:
    id: str
    user_id: str
    amount_cents: int


def summarize_orders(orders: List[Order], repo: UserRepo) -> Dict[str, int]:
    totals: Dict[str, int] = {}
    for order in orders:
        user = repo.get_user(order.user_id)
        totals[user.user_name] = totals.get(user.user_name, 0) + order.amount_cents
    return totals
