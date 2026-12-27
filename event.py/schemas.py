"""Pydantic schemas for request validation and API response serialization."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class EventBase(BaseModel):
    """Shared fields for event creation and representation."""

    title: str = Field(..., min_length=1, max_length=200, examples=["Python Workshop"])
    description: Optional[str] = Field(None, examples=["Hands-on FastAPI training session."])
    event_date: datetime = Field(..., examples=["2026-11-20T10:00:00"])
    location: str = Field(..., min_length=1, max_length=200, examples=["Conference Hall A"])
    max_capacity: int = Field(..., gt=0, examples=[50])

    @field_validator("title", "location")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        """Reject strings that contain only whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty or whitespace only.")
        return cleaned


class EventCreate(EventBase):
    """Schema for creating a new event."""
    pass


class EventUpdate(BaseModel):
    """Schema for updating an existing event (partial updates supported)."""

    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    event_date: Optional[datetime] = None
    location: Optional[str] = Field(None, min_length=1, max_length=200)
    max_capacity: Optional[int] = Field(None, gt=0)

    @field_validator("title", "location")
    @classmethod
    def must_not_be_blank(cls, value: Optional[str]) -> Optional[str]:
        """Reject whitespace-only values when provided."""
        if value is not None:
            cleaned = value.strip()
            if not cleaned:
                raise ValueError("Field cannot be empty or whitespace only.")
            return cleaned
        return value


class EventResponse(EventBase):
    """Schema returned when reading event details."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RegistrationCreate(BaseModel):
    """Schema for registering an employee for an event."""

    employee_name: str = Field(..., min_length=1, max_length=150, examples=["Ali Khan"])
    employee_email: EmailStr = Field(..., examples=["ali.khan@acmecorp.com"])

    @field_validator("employee_name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        """Ensure employee name is not just spaces."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Employee name cannot be empty.")
        return cleaned


class RegistrationResponse(BaseModel):
    """Schema returned when reading registration records."""

    id: int
    event_id: int
    employee_name: str
    employee_email: EmailStr
    registered_at: datetime

    model_config = ConfigDict(from_attributes=True)