# ✅ NEW FILE

from app.models.appointment import Appointment
from app.services.appointment_validator import get_missing_fields

def handle_appointment_flow(appointment: Appointment, user_message: str) -> str:
    """
    Decides what to ask / confirm next.
    """

    missing = get_missing_fields(appointment)

    # 1️⃣ Ask missing info
    if missing:
        questions = []

        if "appointment_date" in missing:
            questions.append("📅 What date do you want? (YYYY-MM-DD)")

        if "start_time" in missing:
            questions.append("⏰ Preferred start time? (HH:MM, 24h)")

        if "duration_minutes" in missing:
            questions.append("⏱ Duration? (30 or 60 minutes)")

        return "\n".join(questions)

    # 2️⃣ Ask confirmation
    if appointment.status == "DRAFT":
        appointment.status = "PENDING_CONFIRMATION"

        return f"""
Please confirm your appointment:

📅 Date: {appointment.appointment_date}
⏰ Time: {appointment.start_time}
⏱ Duration: {appointment.duration_minutes} minutes

Reply YES to confirm or NO to cancel.
"""

    return "READY_TO_BOOK"
