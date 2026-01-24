# app/models/appointment.py
from sqlmodel import SQLModel, Field
from datetime import datetime
import uuid
from typing import Optional


class Appointment(SQLModel, table=True):
    appointment_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True
    )

    user_id: str = Field(index=True)
    thread_id: str = Field(index=True)

    # Core booking fields
    appointment_date: Optional[str] = None          # YYYY-MM-DD
    start_time: Optional[str] = None                # HH:MM (24h)
    duration_minutes: Optional[int] = None          # 30 / 60
    timezone: str = Field(default="Asia/Kolkata")

    # Google Calendar
    google_event_id: Optional[str] = None
    google_event_link: Optional[str] = None

    # State
    status: str = Field(default="DRAFT")  
    # DRAFT | PENDING_CONFIRMATION | CONFIRMED | BOOKED | CANCELLED

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
