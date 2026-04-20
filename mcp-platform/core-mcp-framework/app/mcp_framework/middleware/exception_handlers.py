from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ..domain.exceptions import MCPError
from ..schemas.base import ErrorResponse


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(MCPError)
    async def handle_mcp_error(request: Request, exc: MCPError):
        payload = ErrorResponse(
            detail=exc.message,
            error_code=exc.error_code,
            correlation_id=getattr(request.state, "correlation_id", None),
        )
        return JSONResponse(status_code=exc.status_code, content=payload.model_dump())

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception):
        payload = ErrorResponse(
            detail="Unexpected server error.",
            error_code="internal_server_error",
            correlation_id=getattr(request.state, "correlation_id", None),
        )
        return JSONResponse(status_code=500, content=payload.model_dump())
