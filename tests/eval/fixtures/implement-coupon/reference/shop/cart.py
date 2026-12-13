from __future__ import annotations

from typing import List, Tuple

from shop.coupons import COUPONS


class Cart:
    def __init__(self) -> None:
        self._items: List[Tuple[str, int, int]] = []
        self._discount_percent = 0

    def add(self, name: str, price_cents: int, qty: int = 1) -> None:
        if qty <= 0 or price_cents < 0:
            raise ValueError("invalid item")
        self._items.append((name, price_cents, qty))

    def apply_coupon(self, code: str) -> None:
        if self._discount_percent != 0:
            raise ValueError("coupon already applied")
        if code not in COUPONS:
            raise ValueError("unknown coupon")
        self._discount_percent = COUPONS[code]

    def total(self) -> int:
        subtotal = sum(price * qty for _, price, qty in self._items)
        return subtotal * (100 - self._discount_percent) // 100
