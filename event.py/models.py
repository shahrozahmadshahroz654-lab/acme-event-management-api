"""SQLAlchemy ORM models for Events and Event Registrations."""

from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from db import Base


class Event(Base):
    """Represents a corporate event organized by Acme Corp."""

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    event_date = Column(DateTime, nullable=False, index=True)
    location = Column(String(200), nullable=False)
    max_capacity = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    registrations = relationship(
        "Registration",
        back_populates="event",
        cascade="all, delete-orphan"
    )


class Registration(Base):
    """Represents an employee registration for a specific event."""

    __tablename__ = "registrations"
    __table_args__ = (
        UniqueConstraint("event_id", "employee_email", name="uq_event_employee_email"),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    employee_name = Column(String(150), nullable=False)
    employee_email = Column(String(255), nullable=False, index=True)
    registered_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    event = relationship("Event", back_populates="registrations")