from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

JobSiteStatus = Literal["active", "completed"]


# ---- Job sites ---------------------------------------------------------------


class JobSiteBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    client: str | None = Field(default=None, max_length=200)
    address: str | None = Field(default=None, max_length=300)
    status: JobSiteStatus = "active"


class JobSiteCreate(JobSiteBase):
    pass


class JobSiteUpdate(JobSiteBase):
    pass


class JobSiteRead(JobSiteBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class JobSiteWithTotals(JobSiteRead):
    total_cost: Decimal
    entry_count: int


# ---- Entries -----------------------------------------------------------------


class EntryBase(BaseModel):
    job_site_id: int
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
