from __future__ import annotations

from typing import List, Tuple

from billing.tax_rates import RATES


class Invoice:
    def __init__(self) -> None:
        self._lines: List[Tuple[str, int, int]] = []

    def add_line(self, description: str, unit_cents: int, qty: int = 1) -> None:
        if qty <= 0 or unit_cents < 0:
            raise ValueError("invalid line")
        self._lines.append((description, unit_cents, qty))

    def subtotal(self) -> int:
        return sum(unit_cents * qty for _, unit_cents, qty in self._lines)

    def total_with_tax(self, state: str) -> int:
        sub = self.subtotal()
        rate = RATES[state]
        return sub + (sub * rate) // 10000
