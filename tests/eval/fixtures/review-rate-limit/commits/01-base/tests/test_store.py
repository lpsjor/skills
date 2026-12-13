import asyncio
import unittest

from app.store import MemoryStore


class TestMemoryStore(unittest.TestCase):
    def test_incr_with_ttl(self) -> None:
        async def run() -> int:
            store = MemoryStore(io_delay=0.0)
            first = await store.incr_with_ttl("1.2.3.4", 60)
            second = await store.incr_with_ttl("1.2.3.4", 60)
            return first + second

        self.assertEqual(asyncio.run(run()), 3)
