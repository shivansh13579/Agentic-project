@tool
def save_appointment_details(
    user_id: str,
    thread_id: str,
    reason: str = None,
    date: str = None, 
    time: str = None, 
    duration: int = None
):
    """
    Saves or updates appointment progress in the database.
    Required: reason, date, time, duration.
    """
    with Session(engine) as session:
        # Check for existing DRAFT in this thread
        statement = select(Appointment).where(
            Appointment.thread_id == thread_id, 
            Appointment.status == "DRAFT"
        )
        appt = session.exec(statement).first()

        if not appt:
            # Fetch user email from profile service (simulated here)
            user_profile = get_user_profile(user_id) 
            appt = Appointment(
                user_id=user_id,
                thread_id=thread_id,
                user_name=user_profile.name,
                user_email=user_profile.email,
                status="DRAFT"
            )
            session.add(appt)

        # Update fields as they arrive
        if reason: appt.reason = reason
        if date: appt.appointment_date = date
        if time: appt.start_time = time
        if duration: appt.duration_minutes = duration

        session.commit()
        session.refresh(appt)

        # Check what is still missing
        missing = []
        if not appt.reason: missing.append("Reason for meeting")
        if not appt.appointment_date: missing.append("Date")
        if not appt.start_time: missing.append("Time")
        
        if missing:
            return f"Progress saved. I still need: {', '.join(missing)}."
        return "Everything is ready. I will now show you a summary for confirmation."