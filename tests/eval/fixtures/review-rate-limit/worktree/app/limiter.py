from __future__ import annotations

from abc import ABC, abstractmethod

from app.store import MemoryStore


class RateStore(ABC):
    @abstractmethod
    async def get(self, key: str) -> int:
        raise NotImplementedError

    @abstractmethod
    async def set(self, key: str, value: int, ttl: int = 60) -> None:
        raise NotImplementedError

    @abstractmethod
    async def incr_with_ttl(self, key: str, ttl: int = 60) -> int:
        raise NotImplementedError


class MemoryRateStore(RateStore):
    def __init__(self, inner: MemoryStore) -> None:
        self._inner = inner

    async def get(self, key: str) -> int:
        return await self._inner.get(key)

    async def set(self, key: str, value: int, ttl: int = 60) -> None:
        await self._inner.set(key, value, ttl)

    async def incr_with_ttl(self, key: str, ttl: int = 60) -> int:
        return await self._inner.incr_with_ttl(key, ttl)


class RateLimiter:
    def __init__(self, store: RateStore, limit: int = 60, ttl: int = 60) -> None:
        self._store = store
        self._limit = limit
        self._ttl = ttl

    async def allow(self, ip: str) -> bool:
        count = await self._store.get(ip)
        if count >= self._limit:
            return False
        await self._store.set(ip, count + 1, self._ttl)
        return True
