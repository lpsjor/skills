import asyncio
import unittest
from unittest.mock import AsyncMock

from app.limiter import RateLimiter


class TestRateLimiter(unittest.TestCase):
    def test_allow_updates_store(self) -> None:
        async def run() -> bool:
            store = AsyncMock()
            store.get.return_value = 0
            limiter = RateLimiter(store)
            return await limiter.allow("1.2.3.4"), store

        allowed, store = asyncio.run(run())
        self.assertTrue(allowed)
        store.set.assert_called_once()
