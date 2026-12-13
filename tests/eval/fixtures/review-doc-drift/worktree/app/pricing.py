from __future__ import annotations


def apply_bulk_discount(qty: int, unit_cents: int) -> int:
    if qty >= 10:
        return (qty * unit_cents * 90) // 100
    return qty * unit_cents
