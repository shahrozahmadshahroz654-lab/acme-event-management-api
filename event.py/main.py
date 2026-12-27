"""FastAPI entry point and API route definitions for Acme Corp Event Management API."""

from datetime import date
from typing import List, Optional
from fastapi import Depends, FastAPI, Query, status
from sqlalchemy.orm import Session
import models
import schemas
import services
from db import engine, get_db

# Create database tables automatically on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Acme Corp Corporate Event Management API",
    description=(
        "REST API for managing corporate events and employee registrations "
        "using FastAPI, PostgreSQL, SQLAlchemy 2.0, and Pydantic."
    ),
    version="1.0.0",
)


@app.get("/", tags=["Health"])
def root() -> dict:
    """Basic health check endpoint."""
    return {"message": "Acme Corp Event Management API is running."}


# -------------------- Event CRUD Endpoints --------------------

@app.post(
    "/events",
    response_model=schemas.EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
    summary="Create a new event",
)
def create_event(
    payload: schemas.EventCreate,
    db: Session = Depends(get_db),
) -> models.Event:
    """Create a new corporate event."""
    return services.create_event(db, payload)


@app.get(
    "/events",
    response_model=List[schemas.EventResponse],
    status_code=status.HTTP_200_OK,
    tags=["Events"],
    summary="List all events",
)
def list_events(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    title: Optional[str] = Query(None, description="Filter events by partial title"),
    event_date: Optional[date] = Query(None, alias="date", description="Filter by date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> List[models.Event]:
    """Retrieve all events with optional pagination, title search, and date filter."""
    return services.get_events(db, skip=skip, limit=limit, title=title, event_date=event_date)


@app.get(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    status_code=status.HTTP_200_OK,
    tags=["Events"],
    summary="Get a specific event",
)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
) -> models.Event:
    """Retrieve details for a single event by its ID."""
    return services.get_event_by_id(db, event_id)


@app.put(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    status_code=status.HTTP_200_OK,
    tags=["Events"],
    summary="Update an existing event",
)
def update_event(
    event_id: int,
    payload: schemas.EventUpdate,
    db: Session = Depends(get_db),
) -> models.Event:
    """Update fields of an existing event."""
    return services.update_event(db, event_id, payload)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Events"],
    summary="Delete an event",
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
) -> None:
    """Delete an event by its ID."""
    services.delete_event(db, event_id)
    return None


# -------------------- Registration Endpoints --------------------

@app.post(
    "/events/{event_id}/registrations",
    response_model=schemas.RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"],
    summary="Register an employee for an event",
)
def register_employee(
    event_id: int,
    payload: schemas.RegistrationCreate,
    db: Session = Depends(get_db),
) -> models.Registration:
    """Register an attendee while blocking duplicates and over-capacity signups."""
    return services.register_for_event(db, event_id, payload)


@app.get(
    "/events/{event_id}/registrations",
    response_model=List[schemas.RegistrationResponse],
    status_code=status.HTTP_200_OK,
    tags=["Registrations"],
    summary="View all registrations for an event",
)
def list_registrations(
    event_id: int,
    db: Session = Depends(get_db),
) -> List[models.Registration]:
    """Retrieve all registrations for a specific event."""
    return services.get_event_registrations(db, event_id)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Registrations"],
    summary="Cancel a registration",
)
def delete_registration(
    registration_id: int,
    db: Session = Depends(get_db),
) -> None:
    """Cancel an existing event registration by its ID."""
    services.cancel_registration(db, registration_id)
    return None