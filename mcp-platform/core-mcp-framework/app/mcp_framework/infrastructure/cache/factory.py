from ...cache.interfaces import CachePort
from ...core.config import Settings
from .memory import InMemoryCache
from .redis_cache import RedisCache


def create_cache(settings: Settings) -> CachePort:
    if settings.use_redis_cache:
        return RedisCache(settings.redis_url)
    return InMemoryCache()
