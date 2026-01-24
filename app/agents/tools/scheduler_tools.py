from langchain_core.tools import tool
import logging
from datetime import datetime, timedelta
from pytz import timezone
from googleapiclient.discovery import build
from app.services.google_auth_service import get_google_credentials
from app.models.appointment import Appointment

# ✅ Setup Logger
logger = logging.getLogger(__name__)

IST = timezone("Asia/Kolkata")

APPOINTMENT_STORE = {}

@tool
def save_appointment_details(thread_id: str,date: str = None, time: str = None, duration: int = None):
    """
    Saves the appointment details to the system. 
    Call this when the user provides a date, time, or duration.
    """
    logger.info(f"🛠 Tool Call: save_appointment_details | Thread: {thread_id} | Date: {date} | Time: {time}")

    if thread_id not in APPOINTMENT_STORE:
        APPOINTMENT_STORE[thread_id] = Appointment(thread_id=thread_id,user_id="unknow")
    
    appt = APPOINTMENT_STORE[thread_id]

    if date: appt.appointment_date = date
    if time: appt.start_time = time
    if duration: appt.duration_minutes = duration

    missing = []
    if not appt.appointment_date: missing.append("Date")
    if not appt.start_time: missing.append("Time")
    if not appt.duration_minutes: missing.append("Duration")

    if missing:
        return f"Details saved. Still missing: {', '.join(missing)}."
    else:
        return "All details captured. Ready to confirm."
    
@tool
def get_appointment_state(thread_id: str):
    """Retrieves the current state of the appointment for this thread."""
    logger.info(f"🛠 Tool Call: get_appointment_state | Thread: {thread_id}")
    if thread_id not in APPOINTMENT_STORE:
        return "No active appointment found."
    appt = APPOINTMENT_STORE[thread_id]
    return f"Date: {appt.appointment_date}, Time: {appt.start_time}, Duration: {appt.duration_minutes}"


# app/agents/tools/scheduler_tools.py

# ... imports ...
# import logging

# logger = logging.getLogger(__name__)

@tool
def finalize_google_appointment(
    appointment_date: str,
    start_time: str,
    duration_minutes: int,
    summary: str
):
    """
    FINAL STEP ONLY.
    This tool MUST be called only after user confirmation.
    """
    logger.info(f"🛠 Tool Call: finalize_google_appointment | Date: {appointment_date} | Time: {start_time}")
    # --- LOG 1: Check Inputs ---
    print(f"\n🛑 DEBUG: Attempting to book -> Date: {appointment_date}, Time: {start_time}")
    
    try:
        creds = get_google_credentials()
        service = build("calendar", "v3", credentials=creds)

        start_dt = IST.localize(
            datetime.strptime(
                f"{appointment_date}T{start_time}",
                "%Y-%m-%dT%H:%M"
            )
        )
        
        current_now = datetime.now(IST)
        
        # --- LOG 2: Check Time Comparison ---
        print(f"🛑 DEBUG: Booking Time: {start_dt}")
        print(f"🛑 DEBUG: Current Time: {current_now}")

        if start_dt < current_now:
            print("🛑 DEBUG: ERROR - Date is in the past!")
            # Return a clear error message that the LLM will read
            return f"FAILED: The requested time {appointment_date} {start_time} is in the past. Today is {current_now.strftime('%Y-%m-%d %H:%M')}. Please ask the user for a new date."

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

        event = service.events().insert(
            calendarId="primary",
            body=event_body
        ).execute()
        
        logger.info(f"✅ Booking Success: {event['htmlLink']}")
        print(f"🛑 DEBUG: SUCCESS - Event ID: {event['id']}")

        return {
            "status": "success",
            "event_id": event["id"],
            "event_link": event["htmlLink"]
        }
        
    except Exception as e:
        print(f"🛑 DEBUG: EXCEPTION OCCURRED: {str(e)}")
        return f"Technical Error: {str(e)}"
    

scheduler_tools = [save_appointment_details, get_appointment_state, finalize_google_appointment]

