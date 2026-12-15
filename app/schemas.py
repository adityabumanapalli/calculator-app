"""Shapes of the JSON that the API accepts and returns."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CalculationRequest(BaseModel):
    expression: str = Field(min_length=1, max_length=200, examples=["(2 + 3) * 4"])


class CalculationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    expression: str
    result: str
    created_at: datetime
