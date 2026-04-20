from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class APIModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)


class ErrorResponse(APIModel):
    detail: str
    error_code: str
    correlation_id: str | None = None


class HealthResponse(APIModel):
    status: str
    service: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ToolDescriptor(APIModel):
    name: str
    description: str
    required_roles: list[str]


class PromptDescriptor(APIModel):
    name: str
    description: str
    required_roles: list[str]
    template: str


class ResourceDescriptor(APIModel):
    name: str
    description: str
    required_roles: list[str]


class ToolExecutionRequest(APIModel):
    input: dict[str, Any] = Field(default_factory=dict)


class ToolExecutionResponse(APIModel):
    tool: str
    result: dict[str, Any]
    correlation_id: str | None = None


class ResourceExecutionResponse(APIModel):
    resource: str
    result: dict[str, Any]
    correlation_id: str | None = None
