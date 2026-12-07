from collections import defaultdict
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Entry, Person, SitePerson
from app.schemas import (
    PersonCreate,
    PersonKind,
    PersonRead,
    PersonUpdate,
    PersonWithTotals,
)

router = APIRouter(prefix="/api/people", tags=["people"])

DbSession = Annotated[Session, Depends(get_db)]


def _get_or_404(db: Session, person_id: int) -> Person:
    person = db.get(Person, person_id)
    if person is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Person not found")
    return person


@router.get("", response_model=list[PersonWithTotals])
def list_people(
    db: DbSession,
    kind: PersonKind | None = None,
    job_site_id: Annotated[int | None, Query(description="Only people on this site")] = None,
):
    totals = (
        select(
            Entry.person_id,
            func.sum(Entry.amount).label("total_paid"),
            func.count(Entry.id).label("entry_count"),
        )
        .where(Entry.person_id.is_not(None))
        .group_by(Entry.person_id)
        .subquery()
    )
    stmt = (
        select(Person, totals.c.total_paid, totals.c.entry_count)
        .outerjoin(totals, totals.c.person_id == Person.id)
        .order_by(Person.kind, Person.name)
    )
    if kind:
        stmt = stmt.where(Person.kind == kind)
    if job_site_id is not None:
        stmt = stmt.where(
            Person.id.in_(
                select(SitePerson.person_id).where(SitePerson.job_site_id == job_site_id)
            )
        )

    site_ids: dict[int, list[int]] = defaultdict(list)
    for person_id, site_id in db.execute(
        select(SitePerson.person_id, SitePerson.job_site_id).order_by(SitePerson.job_site_id)
    ):
        site_ids[person_id].append(site_id)

    return [
        PersonWithTotals(
            **PersonRead.model_validate(person).model_dump(),
            total_paid=total or Decimal("0.00"),
            entry_count=count or 0,
            site_ids=site_ids[person.id],
        )
        for person, total, count in db.execute(stmt)
    ]


@router.get("/{person_id}", response_model=PersonRead)
def get_person(person_id: int, db: DbSession):
    return _get_or_404(db, person_id)


@router.post("", response_model=PersonRead, status_code=status.HTTP_201_CREATED)
def create_person(payload: PersonCreate, db: DbSession):
    person = Person(**payload.model_dump())
    db.add(person)
    db.commit()
    db.refresh(person)
    return person


@router.put("/{person_id}", response_model=PersonRead)
def update_person(person_id: int, payload: PersonUpdate, db: DbSession):
    person = _get_or_404(db, person_id)
    for key, value in payload.model_dump().items():
        setattr(person, key, value)
    db.commit()
    db.refresh(person)
    return person


@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(person_id: int, db: DbSession):
    person = _get_or_404(db, person_id)
    has_entries = db.scalar(
        select(func.count(Entry.id)).where(Entry.person_id == person_id)
    )
    if has_entries:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This person has expenses linked to them. Reassign or delete those first.",
        )
    db.delete(person)  # also removes their job site assignments
    db.commit()
