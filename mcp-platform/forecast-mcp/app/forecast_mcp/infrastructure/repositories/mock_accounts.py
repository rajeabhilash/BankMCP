from copy import deepcopy
from decimal import Decimal

from mcp_framework.domain.exceptions import NotFoundError

from ...domain.entities import Account, Balance

MOCK_ACCOUNTS = [
    {"account_id": "acct-001", "customer_id": "cust-100", "account_type": "savings", "currency": "USD", "branch_code": "NYC01"},
    {"account_id": "acct-002", "customer_id": "cust-200", "account_type": "checking", "currency": "USD", "branch_code": "SFO01"},
]

MOCK_BALANCES = {
    "acct-001": {"account_id": "acct-001", "available_balance": Decimal("15320.45"), "ledger_balance": Decimal("16000.45"), "currency": "USD"},
    "acct-002": {"account_id": "acct-002", "available_balance": Decimal("820.15"), "ledger_balance": Decimal("1020.15"), "currency": "USD"},
}


class MockAccountRepository:
    def __init__(self) -> None:
        self._accounts = [Account(**item) for item in deepcopy(MOCK_ACCOUNTS)]
        self._balances = {key: Balance(**value) for key, value in deepcopy(MOCK_BALANCES).items()}

    async def get_account(self, account_id: str) -> Account:
        for account in self._accounts:
            if account.account_id == account_id:
                return account
        raise NotFoundError(f"Account '{account_id}' was not found.")

    async def get_balance(self, account_id: str) -> Balance:
        balance = self._balances.get(account_id)
        if not balance:
            raise NotFoundError(f"Balance for account '{account_id}' was not found.")
        return balance
