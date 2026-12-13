from __future__ import annotations

from typing import List, Tuple


class Cart:
    def __init__(self) -> None:
        self._items: List[Tuple[str, int, int]] = []

    def add(self, name: str, price_cents: int, qty: int = 1) -> None:
        if qty <= 0 or price_cents < 0:
            raise ValueError("invalid item")
        self._items.append((name, price_cents, qty))

    def total(self) -> int:
        return sum(price * qty for _, price, qty in self._items)
