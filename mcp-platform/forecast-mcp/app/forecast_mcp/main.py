from mcp_framework import create_mcp_application
from mcp_framework.core.config import get_settings
from mcp_framework.infrastructure.cache.factory import create_cache
from mcp_framework.plugins.registry import PluginRegistry

from .infrastructure.repositories.mock_accounts import MockAccountRepository
from .plugins.accounts import AccountsPlugin
from .services.accounts import AccountService

settings = get_settings()
repository = MockAccountRepository()
cache = create_cache(settings)
service = AccountService(repository=repository, cache=cache, ttl_seconds=settings.default_cache_ttl_seconds)

registry = PluginRegistry()
registry.register_plugin(AccountsPlugin(service))

app = create_mcp_application(
    settings=settings,
    title="Forecast MCP",
    version="1.0.0",
    registry=registry,
)
