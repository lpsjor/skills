from __future__ import annotations


def parse_amount(raw: str) -> int:
    return int(raw.strip().replace(",", ""))


def parse_qty(raw: str) -> int:
    return int(raw.strip().replace(",", ""))
