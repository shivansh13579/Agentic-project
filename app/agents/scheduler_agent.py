from app.models.appointment import Appointment
from app.services.appointment_validator import get_missing_fields
from app.agents.tools.scheduler_tools import book_google_appointment


def handle_appointment_flow(appointment: Appointment, user_message: str):
    """
    Main logic used by Scheduler agent
    """

    missing = get_missing_fields(appointment)

    # STEP 1: ASK QUESTIONS
    if missing:
        questions = []

        if "appointment_date" in missing:
            questions.append("📅 Please tell me the appointment date (YYYY-MM-DD).")

        if "start_time" in missing:
            questions.append("⏰ What start time do you prefer? (10:00 – 17:00)")

        if "duration_minutes" in missing:
            questions.append("⏱ Duration? (30 or 60 minutes)")

        return "\n".join(questions)

    # STEP 2: ASK CONFIRMATION
    if appointment.status == "DRAFT":
        appointment.status = "PENDING_CONFIRMATION"

        return f"""
Please confirm your appointment:

📅 Date: {appointment.appointment_date}
⏰ Time: {appointment.start_time}
⏱ Duration: {appointment.duration_minutes} minutes

Reply YES to confirm or NO to cancel.
"""

    # STEP 3: CONFIRM & BOOK
    if appointment.status == "CONFIRMED":
        result = book_google_appointment(
            appointment.appointment_date,
            appointment.start_time,
            appointment.duration_minutes,
            "Appointment"
        )

        if isinstance(result, str):
            return result

        appointment.google_event_id = result["event_id"]
        appointment.google_event_link = result["event_link"]
        appointment.status = "BOOKED"

        return f"""
✅ Appointment booked successfully!

📅 {appointment.appointment_date}
⏰ {appointment.start_time}
🔗 {appointment.google_event_link}
"""

    return "⚠️ Unable to process appointment."
