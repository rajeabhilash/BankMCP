from fastapi import APIRouter, Depends, Request, status

from mcp_framework.plugins.base import MCPPlugin, PluginContext, PromptDefinition, ResourceDefinition, ToolDefinition
from mcp_framework.security.dependencies import require_agent_binding, require_roles
from mcp_framework.security.models import AuthenticatedUser

from ..schemas.cards import CardMutationRequest, CardMutationResponse, ListCardsResponse
from ..services.cards import CardService


class CardsPlugin(MCPPlugin):
    def __init__(self, service: CardService) -> None:
        self._service = service
        self._router = APIRouter(prefix="/self-service", tags=["self-service"])

        self._router.get(
            "/cards/{user_id}",
            response_model=ListCardsResponse,
            status_code=status.HTTP_200_OK,
            dependencies=[Depends(require_agent_binding), Depends(require_roles("card.read", "admin"))],
        )(self.list_cards)

        self._router.put(
            "/cards/activate",
            response_model=CardMutationResponse,
            status_code=status.HTTP_200_OK,
            dependencies=[Depends(require_agent_binding), Depends(require_roles("card.write", "admin"))],
        )(self.activate_card)

        self._router.put(
            "/cards/deactivate",
            response_model=CardMutationResponse,
            status_code=status.HTTP_200_OK,
            dependencies=[Depends(require_agent_binding), Depends(require_roles("card.write", "admin"))],
        )(self.deactivate_card)

    def register(self, context: PluginContext) -> None:
        context.tools["list_cards"] = ToolDefinition(
            name="list_cards",
            description="List cards for a given user.",
            required_roles=["card.read", "admin"],
            handler=self._service.list_cards,
        )
        context.tools["activate_card"] = ToolDefinition(
            name="activate_card",
            description="Activate a user card.",
            required_roles=["card.write", "admin"],
            handler=self._service.activate_card,
        )
        context.tools["deactivate_card"] = ToolDefinition(
            name="deactivate_card",
            description="Deactivate a user card.",
            required_roles=["card.write", "admin"],
            handler=self._service.deactivate_card,
        )
        context.prompts["self_service_resolution_prompt"] = PromptDefinition(
            name="self_service_resolution_prompt",
            description="Operational prompt for resolving card service requests.",
            required_roles=["card.read", "card.write", "admin"],
            template=(
                "Validate caller identity, inspect card inventory, determine whether activation or deactivation "
                "is required, then execute the minimal idempotent action and return the resulting card status."
            ),
        )
        context.resources["user_cards_catalog"] = ResourceDefinition(
            name="user_cards_catalog",
            description="Mock user card catalog for self-service workflows.",
            required_roles=["card.read", "admin"],
            loader=self.user_cards_catalog,
        )

    def router(self) -> APIRouter:
        return self._router

    async def list_cards(self, user_id: str, request: Request, _: AuthenticatedUser = Depends(require_roles("card.read", "admin"))):
        cards = await self._service.list_cards(user_id)
        return ListCardsResponse(cards=cards)

    async def activate_card(self, payload: CardMutationRequest):
        card = await self._service.activate_card(payload.user_id, payload.card_id)
        return CardMutationResponse(card_id=card.card_id, user_id=card.user_id, status=card.status, message="Card activated.")

    async def deactivate_card(self, payload: CardMutationRequest):
        card = await self._service.deactivate_card(payload.user_id, payload.card_id)
        return CardMutationResponse(card_id=card.card_id, user_id=card.user_id, status=card.status, message="Card deactivated.")

    async def user_cards_catalog(self, include: str | None = None):
        user_ids = include.split(",") if include else ["user-123", "user-456"]
        cards: list[dict] = []
        for user_id in user_ids:
            cards.extend(await self._service.list_cards(user_id.strip()))
        return {"cards": cards}
