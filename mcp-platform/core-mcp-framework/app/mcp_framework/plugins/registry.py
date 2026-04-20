from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Request, status

from ..schemas.base import (
    PromptDescriptor,
    ResourceDescriptor,
    ResourceExecutionResponse,
    ToolDescriptor,
    ToolExecutionRequest,
    ToolExecutionResponse,
)
from ..security.dependencies import require_agent_binding
from ..security.models import AuthenticatedUser
from .base import MCPPlugin, PluginContext, ResourceDefinition, ToolDefinition


class PluginRegistry:
    def __init__(self) -> None:
        self.context = PluginContext()
        self._plugins: list[MCPPlugin] = []
        self._router = APIRouter(prefix="/v1")

    def register_plugin(self, plugin: MCPPlugin) -> None:
        plugin.register(self.context)
        self._plugins.append(plugin)
        self._router.include_router(plugin.router())

    def list_tools(self) -> list[ToolDescriptor]:
        return [
            ToolDescriptor(name=tool.name, description=tool.description, required_roles=tool.required_roles)
            for tool in self.context.tools.values()
        ]

    def get_tool(self, name: str) -> ToolDefinition:
        return self.context.tools[name]

    def list_prompts(self) -> list[PromptDescriptor]:
        return [
            PromptDescriptor(
                name=prompt.name,
                description=prompt.description,
                required_roles=prompt.required_roles,
                template=prompt.template,
            )
            for prompt in self.context.prompts.values()
        ]

    def get_resource(self, name: str) -> ResourceDefinition:
        return self.context.resources[name]

    def list_resources(self) -> list[ResourceDescriptor]:
        return [
            ResourceDescriptor(
                name=resource.name,
                description=resource.description,
                required_roles=resource.required_roles,
            )
            for resource in self.context.resources.values()
        ]

    def attach(self, app: FastAPI) -> None:
        @self._router.get("/tools", response_model=list[ToolDescriptor], tags=["tools"])
        async def list_registered_tools():
            return self.list_tools()

        @self._router.get("/prompts", response_model=list[PromptDescriptor], tags=["prompts"])
        async def list_registered_prompts():
            return self.list_prompts()

        @self._router.get("/resources", response_model=list[ResourceDescriptor], tags=["resources"])
        async def list_registered_resources():
            return self.list_resources()

        @self._router.post("/tools/{tool_name}/execute", response_model=ToolExecutionResponse, tags=["tools"])
        async def execute_tool(
            tool_name: str,
            payload: ToolExecutionRequest,
            request: Request,
            _: AuthenticatedUser = Depends(require_agent_binding),
        ):
            tool = self.context.tools.get(tool_name)
            if not tool:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tool not registered.")

            user = request.state.user
            if tool.required_roles and not set(tool.required_roles).intersection(user.roles):
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="The caller does not have the required role.")

            result = await tool.handler(**payload.input)
            return ToolExecutionResponse(
                tool=tool_name,
                result=result,
                correlation_id=getattr(request.state, "correlation_id", None),
            )

        @self._router.get("/resources/{resource_name}", response_model=ResourceExecutionResponse, tags=["resources"])
        async def fetch_resource(
            resource_name: str,
            request: Request,
            include: str | None = Query(default=None),
            _: AuthenticatedUser = Depends(require_agent_binding),
        ):
            resource = self.context.resources.get(resource_name)
            if not resource:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not registered.")

            user = request.state.user
            if resource.required_roles and not set(resource.required_roles).intersection(user.roles):
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="The caller does not have the required role.")

            result = await resource.loader(include=include)
            return ResourceExecutionResponse(
                resource=resource_name,
                result=result,
                correlation_id=getattr(request.state, "correlation_id", None),
            )

        app.include_router(self._router)
