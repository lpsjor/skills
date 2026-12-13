from __future__ import annotations

import asyncio
from typing import Dict


class MemoryStore:
    def __init__(self, io_delay: float = 0.005) -> None:
        self._data: Dict[str, int] = {}
        self._io_delay = io_delay

    async def get(self, key: str) -> int:
        await asyncio.sleep(self._io_delay)
        return self._data.get(key, 0)

    async def set(self, key: str, value: int, ttl: int = 60) -> None:
        await asyncio.sleep(self._io_delay)
        self._data[key] = value

    async def incr_with_ttl(self, key: str, ttl: int = 60) -> int:
        await asyncio.sleep(self._io_delay)
        next_val = self._data.get(key, 0) + 1
        self._data[key] = next_val
        return next_val
