from langchain_core.tools import tool
import logging
from datetime import datetime, timedelta
from pytz import timezone
from googleapiclient.discovery import build

from sqlmodel import Session,select
from app.db.database import engine

from app.services.google_auth_service import get_google_credentials
from app.utils.users import get_user_profile
from app.models.appointment import Appointment

logger = logging.getLogger(__name__)

IST = timezone("Asia/Kolkata")


@tool
def save_appointment_details(user_id: str, thread_id: str,reason: str = None,date: str = None, time: str = None, duration: int = None):
    """
    Saves the appointment details to the system. 
    Call this when the user provides a date, time, or duration.
    """
    logger.info(f"🛠 Tool Call: save_appointment_details | Thread: {thread_id} | user_id: {user_id} | Date: {date} | Time: {time}")

    if not any([reason, date, time, duration]):
       return "Waiting for appointment details."

    with Session(engine) as session:

        statement = select(Appointment).where(
            Appointment.thread_id == thread_id,
            Appointment.status == "DRAFT"
        )
        print("statement",statement)
        appt = session.exec(statement).first()

        print("appt",appt)

        if not appt:
            user_profile = get_user_profile(user_id)
            if not user_profile:
             return f"Error: I could not find a user profile for ID: {user_id}. Are you logged in?"
            print("appt",appt)
            appt = Appointment(
                user_id=user_id,
                thread_id=thread_id,
                user_name=user_profile.fullName,
                user_email=user_profile.email,
                status="DRAFT"
            )
            print("appt1",appt)
            session.add(appt)
            session.flush() 
        
        # Update fields as they arrive
        if reason: appt.reason = reason
        if date: appt.appointment_date = date
        if time: appt.start_time = time
        if duration: appt.duration_minutes = duration

        session.commit()
        session.refresh(appt)

        missing = []
        if not appt.reason: missing.append("Reason for meeting")
        if not appt.appointment_date: missing.append("Date")
        if not appt.start_time: missing.append("Time")
        if not appt.duration_minutes: missing.append("Duration")

        if missing:
            return f"Progress saved. I still need: {', '.join(missing)}."
        return f"""
        Here is your appointment summary:

        📅 Date: {appt.appointment_date}
        ⏰ Time: {appt.start_time}
        ⏱ Duration: {appt.duration_minutes} minutes
        📝 Reason: {appt.reason}
        👤 Booking for: {appt.user_name}
        Confirm? (YES/NO)
        """


    
@tool
def get_appointment_state(thread_id: str):
    """Retrieves the current state of the appointment for this thread."""

    logger.info(f"🛠 Tool Call: get_appointment_state | Thread: {thread_id}")

    with Session(engine) as session:
        statement = select(Appointment).where(
            Appointment.thread_id == thread_id,
            Appointment.status == "DRAFT"
        )

        appt = session.exec(statement).first()

        if not appt:
            return "No active appointment found."
        return {
          "reason": appt.reason,
          "date": appt.appointment_date,
          "time": appt.start_time,
          "duration": appt.duration_minutes
        }

@tool
def finalize_google_appointment(
    thread_id: str,
    appointment_date: str,
    start_time: str,
    duration_minutes: int,
    summary: str
):
    """
    FINAL STEP ONLY.
    This tool MUST be called only after user confirmation.
    """
    logger.info(
        f"🛠 Tool Call: finalize_google_appointment | "
        f"Date: {appointment_date} | Time: {start_time}"
    )

    print(f"\n🛑 DEBUG: Attempting to book -> Date: {appointment_date}, Time: {start_time}")

    try:
        # -----------------------
        # Google Calendar Setup
        # -----------------------
        creds = get_google_credentials()
        service = build("calendar", "v3", credentials=creds)

        start_dt = IST.localize(
            datetime.strptime(
                f"{appointment_date}T{start_time}",
                "%Y-%m-%dT%H:%M"
            )
        )

        current_now = datetime.now(IST)

        print(f"🛑 DEBUG: Booking Time: {start_dt}")
        print(f"🛑 DEBUG: Current Time: {current_now}")

        if start_dt < current_now:
            return (
                f"FAILED: The requested time {appointment_date} {start_time} "
                f"is in the past. Today is {current_now.strftime('%Y-%m-%d %H:%M')}."
            )

        end_dt = start_dt + timedelta(minutes=duration_minutes)

        event_body = {
            "summary": summary,
            "start": {
                "dateTime": start_dt.isoformat(),
                "timeZone": "Asia/Kolkata",
            },
            "end": {
                "dateTime": end_dt.isoformat(),
                "timeZone": "Asia/Kolkata",
            }
        }

        # -----------------------
        # Create Google Event
        # -----------------------
        event = service.events().insert(
            calendarId="primary",
            body=event_body
        ).execute()

        # -----------------------
        # Update Database
        # -----------------------
        with Session(engine) as session:
            statement = select(Appointment).where(
                Appointment.thread_id == thread_id,
                Appointment.status == "DRAFT"
            )

            appt = session.exec(statement).first()

            if appt:
                appt.status = "BOOKED"
                appt.google_event_id = event["id"]
                appt.google_event_link = event["htmlLink"]
                session.commit()

        logger.info(f"✅ Booking Success: {event['htmlLink']}")
        print(f"🛑 DEBUG: SUCCESS - Event ID: {event['id']}")

        # -----------------------
        # User Friendly Message
        # -----------------------
        return f"""
✅ Your appointment has been booked successfully!

📅 Date: {appointment_date}
⏰ Time: {start_time}
⏱ Duration: {duration_minutes} minutes

🔗 Google Calendar Link:
{event["htmlLink"]}
"""

    except Exception as e:
        print(f"🛑 DEBUG: EXCEPTION OCCURRED: {str(e)}")
        return f"Technical Error: {str(e)}"
    

scheduler_tools = [save_appointment_details, get_appointment_state, finalize_google_appointment]

