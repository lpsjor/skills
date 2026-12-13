from __future__ import annotations

from typing import Optional


def parse_amount(raw: str) -> Optional[int]:
    try:
        return int(raw)
    except ValueError:
        return None


def parse_qty(raw: str) -> Optional[int]:
    try:
        return int(raw)
    except ValueError:
        return None
