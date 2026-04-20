from mcp_framework.cache.interfaces import CachePort

from ..infrastructure.repositories.mock_accounts import MockAccountRepository


class AccountService:
    def __init__(self, repository: MockAccountRepository, cache: CachePort, ttl_seconds: int) -> None:
        self._repository = repository
        self._cache = cache
        self._ttl_seconds = ttl_seconds

    async def get_account_details(self, account_id: str):
        cache_key = f"account:{account_id}"
        cached = await self._cache.get(cache_key)
        if cached:
            return cached

        account = (await self._repository.get_account(account_id)).model_dump()
        await self._cache.set(cache_key, account, self._ttl_seconds)
        return account

    async def fetch_account_balance(self, account_id: str):
        cache_key = f"balance:{account_id}"
        cached = await self._cache.get(cache_key)
        if cached:
            return cached

        balance = (await self._repository.get_balance(account_id)).model_dump(mode="json")
        await self._cache.set(cache_key, balance, self._ttl_seconds)
        return balance
