from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Entry, JobSite, Person
from app.schemas import CategorySummary, EntryCreate, EntryRead, EntryUpdate

router = APIRouter(prefix="/api/entries", tags=["entries"])

DbSession = Annotated[Session, Depends(get_db)]


def _get_or_404(db: Session, entry_id: int) -> Entry:
    entry = db.get(Entry, entry_id)
    if entry is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    return entry


def _require_job_site(db: Session, job_site_id: int) -> None:
    if db.get(JobSite, job_site_id) is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"Job site {job_site_id} does not exist"
        )


def _require_person(db: Session, person_id: int | None) -> None:
    if person_id is not None and db.get(Person, person_id) is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"Person {person_id} does not exist"
        )


@router.get("", response_model=list[EntryRead])
def list_entries(
    db: DbSession,
    job_site_id: int | None = None,
    person_id: int | None = None,
    category: str | None = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    stmt = select(Entry).order_by(Entry.occurred_on.desc(), Entry.id.desc())
    if job_site_id is not None:
        stmt = stmt.where(Entry.job_site_id == job_site_id)
    if person_id is not None:
        stmt = stmt.where(Entry.person_id == person_id)
    if category:
        stmt = stmt.where(Entry.category == category)
    return db.scalars(stmt.offset(offset).limit(limit)).all()


@router.get("/summary", response_model=list[CategorySummary])
def summary(db: DbSession, job_site_id: int | None = None):
    stmt = (
        select(Entry.category, func.sum(Entry.amount), func.count(Entry.id))
        .group_by(Entry.category)
        .order_by(Entry.category)
    )
    if job_site_id is not None:
        stmt = stmt.where(Entry.job_site_id == job_site_id)
    return [
        CategorySummary(category=c, total=t, count=n) for c, t, n in db.execute(stmt)
    ]


@router.get("/{entry_id}", response_model=EntryRead)
def get_entry(entry_id: int, db: DbSession):
    return _get_or_404(db, entry_id)


@router.post("", response_model=EntryRead, status_code=status.HTTP_201_CREATED)
def create_entry(payload: EntryCreate, db: DbSession):
    _require_job_site(db, payload.job_site_id)
    _require_person(db, payload.person_id)
    entry = Entry(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.put("/{entry_id}", response_model=EntryRead)
def update_entry(entry_id: int, payload: EntryUpdate, db: DbSession):
    entry = _get_or_404(db, entry_id)
    _require_job_site(db, payload.job_site_id)
    _require_person(db, payload.person_id)
    for key, value in payload.model_dump().items():
        setattr(entry, key, value)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(entry_id: int, db: DbSession):
    entry = _get_or_404(db, entry_id)
    db.delete(entry)
    db.commit()
