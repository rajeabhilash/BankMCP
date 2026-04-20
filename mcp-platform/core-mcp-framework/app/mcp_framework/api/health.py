from fastapi import APIRouter, Request

from ..schemas.base import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health/live", response_model=HealthResponse)
async def liveness(request: Request) -> HealthResponse:
    return HealthResponse(status="alive", service=request.app.state.settings.mcp_server_name)


@router.get("/health/ready", response_model=HealthResponse)
async def readiness(request: Request) -> HealthResponse:
    return HealthResponse(status="ready", service=request.app.state.settings.mcp_server_name)
