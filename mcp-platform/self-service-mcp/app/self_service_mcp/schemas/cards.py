from pydantic import BaseModel, Field

from ..domain.entities import Card


class ListCardsResponse(BaseModel):
    cards: list[Card]


class CardMutationRequest(BaseModel):
    user_id: str = Field(..., min_length=3)
    card_id: str = Field(..., min_length=3)


class CardMutationResponse(BaseModel):
    card_id: str
    user_id: str
    status: str
    message: str
