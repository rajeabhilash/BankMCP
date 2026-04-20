import unittest

from mcp_framework.infrastructure.cache.memory import InMemoryCache


class InMemoryCacheTests(unittest.IsolatedAsyncioTestCase):
    async def test_in_memory_cache_round_trip(self):
        cache = InMemoryCache()
        await cache.set("key", {"value": 1}, 30)
        self.assertEqual(await cache.get("key"), {"value": 1})

    async def test_in_memory_cache_delete(self):
        cache = InMemoryCache()
        await cache.set("key", {"value": 1}, 30)
        await cache.delete("key")
        self.assertIsNone(await cache.get("key"))
