from datetime import datetime, timedelta
from pytz import timezone
from googleapiclient.discovery import build
from app.services.google_auth_service import get_google_credentials

IST = timezone("Asia/Kolkata")


def create_event(
    summary: str,
    appointment_date: str,
    start_time: str,
    duration_minutes: int,
    description: str = ""
):
    creds = get_google_credentials()
    service = build("calendar", "v3", credentials=creds)

    start_dt = IST.localize(
        datetime.strptime(
            f"{appointment_date}T{start_time}",
            "%Y-%m-%dT%H:%M"
        )
    )

    end_dt = start_dt + timedelta(minutes=duration_minutes)

    event_body = {
        "summary": summary,
        "description": description,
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

    return event["id"], event["htmlLink"]
