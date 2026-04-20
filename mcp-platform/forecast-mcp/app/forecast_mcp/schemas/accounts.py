from pydantic import BaseModel, Field

from ..domain.entities import Account, Balance


class AccountDetailsResponse(BaseModel):
    account: Account


class AccountBalanceResponse(BaseModel):
    balance: Balance


class AccountLookupRequest(BaseModel):
    account_id: str = Field(..., min_length=3)
