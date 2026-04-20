from decimal import Decimal

from pydantic import BaseModel


class Account(BaseModel):
    account_id: str
    customer_id: str
    account_type: str
    currency: str
    branch_code: str


class Balance(BaseModel):
    account_id: str
    available_balance: Decimal
    ledger_balance: Decimal
    currency: str
