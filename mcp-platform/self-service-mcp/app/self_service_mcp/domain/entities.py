from pydantic import BaseModel, Field


class Card(BaseModel):
    card_id: str = Field(..., description="Unique card identifier")
    user_id: str
    card_type: str
    last_four: str
    status: str
