from fastapi import APIRouter, Depends, status

from mcp_framework.plugins.base import MCPPlugin, PluginContext, PromptDefinition, ResourceDefinition, ToolDefinition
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
        context.prompts["forecast_liquidity_prompt"] = PromptDefinition(
            name="forecast_liquidity_prompt",
            description="Prompt template for account detail and balance retrieval.",
            required_roles=["account.read", "admin"],
            template=(
                "Retrieve the canonical account record and current balance, then prepare a forecast-ready response "
                "with currency, branch metadata, and available versus ledger balance."
            ),
        )
        context.resources["forecast_accounts_catalog"] = ResourceDefinition(
            name="forecast_accounts_catalog",
            description="Mock account and balance catalog for forecast workflows.",
            required_roles=["account.read", "admin"],
            loader=self.forecast_accounts_catalog,
        )

    def router(self) -> APIRouter:
        return self._router

    async def get_account_details(self, account_id: str):
        account = await self._service.get_account_details(account_id)
        return AccountDetailsResponse(account=account)

    async def fetch_account_balance(self, account_id: str):
        balance = await self._service.fetch_account_balance(account_id)
        return AccountBalanceResponse(balance=balance)

    async def forecast_accounts_catalog(self, include: str | None = None):
        account_ids = include.split(",") if include else ["acct-001", "acct-002"]
        accounts: list[dict] = []
        balances: list[dict] = []
        for account_id in account_ids:
            normalized = account_id.strip()
            accounts.append(await self._service.get_account_details(normalized))
            balances.append(await self._service.fetch_account_balance(normalized))
        return {"accounts": accounts, "balances": balances}
