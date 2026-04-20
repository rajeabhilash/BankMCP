from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, status

from ..schemas.base import ToolDescriptor, ToolExecutionRequest, ToolExecutionResponse
from ..security.dependencies import require_agent_binding, require_roles
from ..security.models import AuthenticatedUser
from .base import MCPPlugin, PluginContext, ToolDefinition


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

    def attach(self, app: FastAPI) -> None:
        @self._router.get("/tools", response_model=list[ToolDescriptor], tags=["tools"])
        async def list_registered_tools():
            return self.list_tools()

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

        app.include_router(self._router)
