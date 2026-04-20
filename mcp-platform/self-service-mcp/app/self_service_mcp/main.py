from mcp_framework import create_mcp_application
from mcp_framework.core.config import get_settings
from mcp_framework.infrastructure.cache.factory import create_cache
from mcp_framework.plugins.registry import PluginRegistry

from .infrastructure.repositories.mock_cards import MockCardRepository
from .plugins.cards import CardsPlugin
from .services.cards import CardService

settings = get_settings()
repository = MockCardRepository()
cache = create_cache(settings)
service = CardService(repository=repository, cache=cache, ttl_seconds=settings.default_cache_ttl_seconds)

registry = PluginRegistry()
registry.register_plugin(CardsPlugin(service))

app = create_mcp_application(
    settings=settings,
    title="Self Service MCP",
    version="1.0.0",
    registry=registry,
)
