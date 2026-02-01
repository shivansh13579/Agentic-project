from sqlmodel import Session, select
from datetime import datetime, timedelta
from pytz import timezone
from googleapiclient.discovery import build

from app.db.database import engine
from app.models.appointment import Appointment
from app.utils.users import get_user_profile
from app.models.appointment import Appointment
from app.db.database import SessionLocal
from app.services.appointment.google_calendar_service import create_event

IST = timezone("Asia/Kolkata")


class BookingEngine:

    REQUIRED_FIELDS = ["reason", "appointment_date", "start_time", "duration_minutes"]

    # -----------------------
    def load_or_create(self, user_id: str, thread_id: str):
        with Session(engine) as session:
            stmt = select(Appointment).where(
                Appointment.thread_id == thread_id,
                Appointment.status == "DRAFT"
            )

            appt = session.exec(stmt).first()
            print("appt",appt)

            if not appt:
                profile = get_user_profile(user_id)
                print("name",profile)
                appt = Appointment(
                    user_id=user_id,
                    thread_id=thread_id,
                    user_name=profile.fullName if profile else None,
                    user_email=profile.email if profile else None,
                    user_phone=None,
                    status="DRAFT"
                )
                session.add(appt)
                session.commit()
                session.refresh(appt)

            return appt

    # -----------------------
    def update_fields(self, appt: Appointment, data: dict):
        with Session(engine) as session:
            appt = session.get(Appointment, appt.appointment_id)

            for k, v in data.items():
                if v:
                    setattr(appt, k, v)

            session.commit()
            session.refresh(appt)
            return appt

    # -----------------------
    def missing_fields(self, appt: Appointment):
        return [f for f in self.REQUIRED_FIELDS if getattr(appt, f) is None]

    # -----------------------
    def ask_next_question(self, missing):

        if "reason" in missing:
            return "Briefly tell me what you want to discuss."

        if "appointment_date" in missing:
            return "📅 Which date? (YYYY-MM-DD)"

        if "start_time" in missing:
            return "⏰ Start time? (HH:MM)"

        if "duration_minutes" in missing:
            return "⏱ Duration? (30 or 60 minutes)"

    # -----------------------
    def summary(self, appt: Appointment):
        return f"""
Please confirm your appointment:

📅 Date: {appt.appointment_date}
⏰ Time: {appt.start_time}
⏱ Duration: {appt.duration_minutes} minutes
📝 Reason: {appt.reason}

Reply YES to confirm or NO to cancel.
"""

    # -----------------------
    def finalize(self, appt: Appointment):
        with Session(engine) as session:
         appt = session.get(Appointment, appt.appointment_id)

         event_id, event_link = create_event(
            summary="Appointment",
            appointment_date=appt.appointment_date,
            start_time=appt.start_time,
            duration_minutes=appt.duration_minutes,
            description=appt.reason
        )

        appt.google_event_id = event_id
        appt.google_event_link = event_link
        appt.status = "BOOKED"

        session.commit()

        return f"""
✅ Appointment booked successfully!

📅 Date: {appt.appointment_date}
⏰ Time: {appt.start_time}
⏱ Duration: {appt.duration_minutes} minutes
📝 Reason: {appt.reason}

🔗 Google Calendar:
{appt.google_event_link}
"""

booking_engine = BookingEngine()
