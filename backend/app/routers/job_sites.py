from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Entry, JobSite, Person, SitePerson
from app.schemas import (
    JobSiteCreate,
    JobSiteRead,
    JobSiteStatus,
    JobSiteUpdate,
    JobSiteWithTotals,
    PersonRead,
    SitePersonCreate,
    SitePersonRead,
)

router = APIRouter(prefix="/api/job-sites", tags=["job sites"])

DbSession = Annotated[Session, Depends(get_db)]


def _get_or_404(db: Session, site_id: int) -> JobSite:
    site = db.get(JobSite, site_id)
    if site is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job site not found")
    return site


def _commit_unique_name(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "A job site with that name already exists"
        )


@router.get("", response_model=list[JobSiteWithTotals])
def list_job_sites(
    db: DbSession,
    site_status: Annotated[JobSiteStatus | None, Query(alias="status")] = None,
):
    totals = (
        select(
            Entry.job_site_id,
            func.sum(Entry.amount).label("total_cost"),
            func.count(Entry.id).label("entry_count"),
        )
        .group_by(Entry.job_site_id)
        .subquery()
    )
    stmt = (
        select(JobSite, totals.c.total_cost, totals.c.entry_count)
        .outerjoin(totals, totals.c.job_site_id == JobSite.id)
        .order_by(JobSite.status, JobSite.name)
    )
    if site_status:
        stmt = stmt.where(JobSite.status == site_status)

    return [
        JobSiteWithTotals(
            **JobSiteRead.model_validate(site).model_dump(),
            total_cost=total or Decimal("0.00"),
            entry_count=count or 0,
        )
        for site, total, count in db.execute(stmt)
    ]


@router.get("/{site_id}", response_model=JobSiteRead)
def get_job_site(site_id: int, db: DbSession):
    return _get_or_404(db, site_id)


@router.post("", response_model=JobSiteRead, status_code=status.HTTP_201_CREATED)
def create_job_site(payload: JobSiteCreate, db: DbSession):
    site = JobSite(**payload.model_dump())
    db.add(site)
    _commit_unique_name(db)
    db.refresh(site)
    return site


@router.put("/{site_id}", response_model=JobSiteRead)
def update_job_site(site_id: int, payload: JobSiteUpdate, db: DbSession):
    site = _get_or_404(db, site_id)
    for key, value in payload.model_dump().items():
        setattr(site, key, value)
    _commit_unique_name(db)
    db.refresh(site)
    return site


@router.delete("/{site_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job_site(site_id: int, db: DbSession):
    site = _get_or_404(db, site_id)
    has_entries = db.scalar(
        select(func.count(Entry.id)).where(Entry.job_site_id == site_id)
    )
    if has_entries:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This job site has expenses. Delete them first, or mark the site completed.",
        )
    db.delete(site)
    db.commit()


# ---- People on a job site ----------------------------------------------------


@router.get("/{site_id}/people", response_model=list[SitePersonRead])
def list_site_people(site_id: int, db: DbSession):
    _get_or_404(db, site_id)
    totals = (
        select(
            Entry.person_id,
            func.sum(Entry.amount).label("total_paid"),
            func.count(Entry.id).label("entry_count"),
        )
        .where(Entry.job_site_id == site_id, Entry.person_id.is_not(None))
        .group_by(Entry.person_id)
        .subquery()
    )
    stmt = (
        select(SitePerson, Person, totals.c.total_paid, totals.c.entry_count)
        .join(Person, Person.id == SitePerson.person_id)
        .outerjoin(totals, totals.c.person_id == Person.id)
        .where(SitePerson.job_site_id == site_id)
        .order_by(Person.kind, Person.name)
    )
    return [
        SitePersonRead(
            person=PersonRead.model_validate(person),
            role=link.role,
            total_paid=total or Decimal("0.00"),
            entry_count=count or 0,
        )
        for link, person, total, count in db.execute(stmt)
    ]


@router.put("/{site_id}/people", status_code=status.HTTP_204_NO_CONTENT)
def add_site_person(site_id: int, payload: SitePersonCreate, db: DbSession):
    """Adds a person to a job site, or updates their role if they're already on it."""
    _get_or_404(db, site_id)
    if db.get(Person, payload.person_id) is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"Person {payload.person_id} does not exist"
        )
    link = db.get(SitePerson, (site_id, payload.person_id))
    if link is None:
        db.add(SitePerson(job_site_id=site_id, person_id=payload.person_id, role=payload.role))
    else:
        link.role = payload.role
    db.commit()


@router.delete("/{site_id}/people/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_site_person(site_id: int, person_id: int, db: DbSession):
    link = db.get(SitePerson, (site_id, person_id))
    if link is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "That person isn't on this job site")
    db.delete(link)
    db.commit()
