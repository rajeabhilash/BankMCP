from copy import deepcopy

from ...domain.entities import Card
from mcp_framework.domain.exceptions import NotFoundError

USER_CARDS = [
    {"card_id": "card-001", "user_id": "user-123", "card_type": "credit", "last_four": "1234", "status": "active"},
    {"card_id": "card-002", "user_id": "user-123", "card_type": "debit", "last_four": "4567", "status": "inactive"},
    {"card_id": "card-003", "user_id": "user-456", "card_type": "credit", "last_four": "8910", "status": "active"},
]


class MockCardRepository:
    def __init__(self) -> None:
        self._cards = [Card(**item) for item in deepcopy(USER_CARDS)]

    async def list_by_user(self, user_id: str) -> list[Card]:
        return [card for card in self._cards if card.user_id == user_id]

    async def update_status(self, user_id: str, card_id: str, status: str) -> Card:
        for card in self._cards:
            if card.user_id == user_id and card.card_id == card_id:
                card.status = status
                return card
        raise NotFoundError(f"Card '{card_id}' was not found for user '{user_id}'.")
