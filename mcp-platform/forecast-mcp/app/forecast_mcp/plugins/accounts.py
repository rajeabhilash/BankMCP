from fastapi import APIRouter, Depends, status

from mcp_framework.plugins.base import MCPPlugin, PluginContext, ToolDefinition
from mcp_framework.security.dependencies import require_agent_binding, require_roles

from ..schemas.accounts import AccountBalanceResponse, AccountDetailsResponse
from ..services.accounts import AccountService


class AccountsPlugin(MCPPlugin):
    def __init__(self, service: AccountService) -> None:
        self._service = service
        self._router = APIRouter(prefix="/forecast", tags=["forecast"])

        self._router.get(
            "/accounts/{account_id}",
            response_model=AccountDetailsResponse,
            status_code=status.HTTP_200_OK,
            dependencies=[Depends(require_agent_binding), Depends(require_roles("account.read", "admin"))],
        )(self.get_account_details)

        self._router.get(
            "/accounts/{account_id}/balance",
            response_model=AccountBalanceResponse,
            status_code=status.HTTP_200_OK,
            dependencies=[Depends(require_agent_binding), Depends(require_roles("account.read", "admin"))],
        )(self.fetch_account_balance)

    def register(self, context: PluginContext) -> None:
        context.tools["get_account_details"] = ToolDefinition(
            name="get_account_details",
            description="Retrieve mock account metadata.",
            required_roles=["account.read", "admin"],
            handler=self._service.get_account_details,
        )
        context.tools["fetch_account_balance"] = ToolDefinition(
            name="fetch_account_balance",
            description="Retrieve mock account balance.",
            required_roles=["account.read", "admin"],
            handler=self._service.fetch_account_balance,
        )

    def router(self) -> APIRouter:
        return self._router

    async def get_account_details(self, account_id: str):
        account = await self._service.get_account_details(account_id)
        return AccountDetailsResponse(account=account)

    async def fetch_account_balance(self, account_id: str):
        balance = await self._service.fetch_account_balance(account_id)
        return AccountBalanceResponse(balance=balance)
