from fastapi import FastAPI

from .api.health import router as health_router
from .core.config import Settings
from .middleware.exception_handlers import register_exception_handlers
from .middleware.http import register_middlewares
from .observability.metrics import setup_metrics
from .observability.tracing import configure_tracing
from .plugins.registry import PluginRegistry


def create_mcp_application(
    *,
    settings: Settings,
    title: str,
    version: str,
    registry: PluginRegistry,
) -> FastAPI:
    app = FastAPI(title=title, version=version, docs_url="/docs", openapi_url="/openapi.json")
    app.state.settings = settings
    app.state.plugin_registry = registry

    register_middlewares(app, settings)
    register_exception_handlers(app)
    setup_metrics(app)
    configure_tracing(app, settings)

    app.include_router(health_router, prefix="")
    registry.attach(app)

    return app
