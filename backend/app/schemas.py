from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class EntryBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    amount: Decimal = Field(max_digits=12, decimal_places=2)
    category: str = Field(min_length=1, max_length=100)
    occurred_on: date
    notes: str | None = None


class EntryCreate(EntryBase):
    pass


class EntryUpdate(EntryBase):
    pass


class EntryRead(EntryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class CategorySummary(BaseModel):
    category: str
    total: Decimal
    count: int
