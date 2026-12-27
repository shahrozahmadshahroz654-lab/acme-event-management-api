"""Business logic and database operations for events and registrations."""

from datetime import date, datetime, time
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
import models
import schemas


def create_event(db: Session, payload: schemas.EventCreate) -> models.Event:
    """Create and persist a new event in the database."""
    event = models.Event(**payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def get_events(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    title: Optional[str] = None,
    event_date: Optional[date] = None,
) -> List[models.Event]:
    """Retrieve events with optional pagination, title search, and date filtering."""
    query = db.query(models.Event)

    if title:
        query = query.filter(models.Event.title.ilike(f"%{title.strip()}%"))

    if event_date:
        start_dt = datetime.combine(event_date, time.min)
        end_dt = datetime.combine(event_date, time.max)
        query = query.filter(
            models.Event.event_date >= start_dt,
            models.Event.event_date <= end_dt,
        )

    return query.order_by(models.Event.event_date.asc()).offset(skip).limit(limit).all()


def get_event_by_id(db: Session, event_id: int) -> models.Event:
    """Fetch a single event by ID or raise 404 if not found."""
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with id {event_id} not found."
        )
    return event


def update_event(
    db: Session, event_id: int, payload: schemas.EventUpdate
) -> models.Event:
    """Update an existing event with the provided fields."""
    event = get_event_by_id(db, event_id)
    update_data = payload.model_dump(exclude_unset=True)

    # Agar max_capacity kam ki ja rahi hai to check karein ke pehle se zyada registrations na hon
    if "max_capacity" in update_data:
        current_count = (
            db.query(func.count(models.Registration.id))
            .filter(models.Registration.event_id == event_id)
            .scalar()
        )
        if update_data["max_capacity"] < current_count:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"Cannot reduce capacity below current registration count ({current_count})."
                ),
            )

    for key, value in update_data.items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    """Delete an event and its associated registrations."""
    event = get_event_by_id(db, event_id)
    db.delete(event)
    db.commit()


def register_for_event(
    db: Session, event_id: int, payload: schemas.RegistrationCreate
) -> models.Registration:
    """Register an employee for an event while enforcing all business rules."""
    # Rule 1: Event exist karna chahiye (404)
    event = get_event_by_id(db, event_id)

    normalized_email = payload.employee_email.lower()

    # Rule 2: Duplicate registration allowed nahi hai (409)
    existing = (
        db.query(models.Registration)
        .filter(
            models.Registration.event_id == event_id,
            func.lower(models.Registration.employee_email) == normalized_email,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee is already registered for this event."
        )

    # Rule 3: Event ki maximum capacity cross nahi ho sakti (409)
    current_count = (
        db.query(func.count(models.Registration.id))
        .filter(models.Registration.event_id == event_id)
        .scalar()
    )
    if current_count >= event.max_capacity:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has reached its maximum capacity."
        )

    registration = models.Registration(
        event_id=event_id,
        employee_name=payload.employee_name,
        employee_email=normalized_email,
    )
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return registration


def get_event_registrations(
    db: Session, event_id: int
) -> List[models.Registration]:
    """Retrieve all registrations for a specific event."""
    # Pehle check karein ke event exist karta hai ya nahi
    get_event_by_id(db, event_id)
    return (
        db.query(models.Registration)
        .filter(models.Registration.event_id == event_id)
        .order_by(models.Registration.registered_at.asc())
        .all()
    )


def cancel_registration(db: Session, registration_id: int) -> None:
    """Cancel (delete) an existing registration by its ID."""
    registration = (
        db.query(models.Registration)
        .filter(models.Registration.id == registration_id)
        .first()
    )
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registration with id {registration_id} not found."
        )
    db.delete(registration)
    db.commit()