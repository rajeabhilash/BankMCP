from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable

from fastapi import APIRouter


@dataclass(slots=True)
class ToolDefinition:
    name: str
    description: str
    required_roles: list[str]
    handler: Callable[..., Awaitable[Any]]


@dataclass(slots=True)
class PromptDefinition:
    name: str
    description: str
    required_roles: list[str]
    template: str


@dataclass(slots=True)
class ResourceDefinition:
    name: str
    description: str
    required_roles: list[str]
    loader: Callable[..., Awaitable[Any]]


@dataclass(slots=True)
class PluginContext:
    tools: dict[str, ToolDefinition] = field(default_factory=dict)
    prompts: dict[str, PromptDefinition] = field(default_factory=dict)
    resources: dict[str, ResourceDefinition] = field(default_factory=dict)


class MCPPlugin(ABC):
    @abstractmethod
    def register(self, context: PluginContext) -> None: ...

    @abstractmethod
    def router(self) -> APIRouter: ...
