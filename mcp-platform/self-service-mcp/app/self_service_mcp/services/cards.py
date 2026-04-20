from mcp_framework.cache.interfaces import CachePort

from ..infrastructure.repositories.mock_cards import MockCardRepository


class CardService:
    def __init__(self, repository: MockCardRepository, cache: CachePort, ttl_seconds: int) -> None:
        self._repository = repository
        self._cache = cache
        self._ttl_seconds = ttl_seconds

    async def list_cards(self, user_id: str):
        cache_key = f"cards:{user_id}"
        cached = await self._cache.get(cache_key)
        if cached:
            return cached

        cards = [card.model_dump() for card in await self._repository.list_by_user(user_id)]
        await self._cache.set(cache_key, cards, self._ttl_seconds)
        return cards

    async def activate_card(self, user_id: str, card_id: str):
        card = await self._repository.update_status(user_id, card_id, "active")
        await self._cache.delete(f"cards:{user_id}")
        return card

    async def deactivate_card(self, user_id: str, card_id: str):
        card = await self._repository.update_status(user_id, card_id, "inactive")
        await self._cache.delete(f"cards:{user_id}")
        return card
