from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

JobSiteStatus = Literal["active", "completed"]
PersonKind = Literal["worker", "client", "vendor"]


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
    person_id: int | None = None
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


# ---- People ------------------------------------------------------------------


class PersonBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    kind: PersonKind
    company: str | None = Field(default=None, max_length=200)
    phone: str | None = Field(default=None, max_length=50)
    email: str | None = Field(default=None, max_length=200)
    notes: str | None = None


class PersonCreate(PersonBase):
    pass


class PersonUpdate(PersonBase):
    pass


class PersonRead(PersonBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class PersonWithTotals(PersonRead):
    total_paid: Decimal
    entry_count: int
    site_ids: list[int]


class SitePersonCreate(BaseModel):
    person_id: int
    role: str | None = Field(default=None, max_length=100)


class SitePersonRead(BaseModel):
    """A person as they appear on one job site: their role and what was paid to them there."""

    person: PersonRead
    role: str | None
    total_paid: Decimal
    entry_count: int
