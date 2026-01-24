REQUIRED_FIELDS = [
    "appointment_date",
    "start_time",
    "duration_minutes"
]

def get_missing_fields(appointment):
    missing = []
    for field in REQUIRED_FIELDS:
        if getattr(appointment, field) is None:
            missing.append(field)
    return missing
