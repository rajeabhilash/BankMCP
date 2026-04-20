import time
import uuid

import structlog
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from ..core.config import Settings
from ..core.constants import CORRELATION_ID_HEADER
from ..domain.exceptions import AuthenticationError
from ..observability.logging import configure_logging
from ..security.jwt import JWTService


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        correlation_id = request.headers.get(CORRELATION_ID_HEADER, str(uuid.uuid4()))
        request.state.correlation_id = correlation_id
        structlog.contextvars.bind_contextvars(correlation_id=correlation_id)
        response = await call_next(request)
        response.headers[CORRELATION_ID_HEADER] = correlation_id
        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        started_at = time.perf_counter()
        response = await call_next(request)
        latency_ms = round((time.perf_counter() - started_at) * 1000, 2)
        structlog.get_logger().info(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            latency_ms=latency_ms,
        )
        return response


class AuthenticationMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: FastAPI, settings: Settings) -> None:
        super().__init__(app)
        self._jwt_service = JWTService(settings)

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith(("/docs", "/openapi.json", "/health", "/metrics")):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(status_code=401, content={"detail": "Missing bearer token.", "error_code": "authentication_failed"})

        token = auth_header.removeprefix("Bearer ").strip()
        try:
            request.state.user = self._jwt_service.decode_token(token)
        except AuthenticationError as exc:
            return JSONResponse(status_code=401, content={"detail": exc.message, "error_code": exc.error_code})
        return await call_next(request)


def register_middlewares(app: FastAPI, settings: Settings) -> None:
    configure_logging(settings.log_level)
    app.add_middleware(CorrelationIdMiddleware)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(AuthenticationMiddleware, settings=settings)
