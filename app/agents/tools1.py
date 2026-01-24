from langchain_core.tools import tool
import requests
from datetime import datetime,timedelta
from googleapiclient.discovery import build
from app.services.google_auth_service import get_google_credentials


# --- 1. SCHEDULER TOOLS (Calendar) ---

@tool
def check_calendar_availability(date_str: str):
    """
    Checks the calendar for events on a specific date to find free time.
    Format date_str as 'YYYY-MM-DD'.
    """
    try:
        print(f"📅 Connecting to Google Calendar for {date_str}...")
        creds = get_google_credentials()
        print("creds",creds)
        service = build('calendar', 'v3', credentials=creds)
        print("service",service)

        # Parse date and set time range (Start of day to End of day)
        # Using UTC for simplicity, but in production use user's timezone
        target_date = datetime.strptime(date_str, "%Y-%m-%d")
        
        # Start: 00:00:00 on that day
        time_min = target_date.isoformat() + 'Z' 
        # End: 23:59:59 on that day
        time_max = (target_date + timedelta(days=1)).isoformat() + 'Z'

        print(f"   Querying events from {time_min} to {time_max}")

        events_result = service.events().list(
            calendarId='primary', 
            timeMin=time_min, 
            timeMax=time_max,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])

        if not events:
            return f"No events found on {date_str}. You are fully free!"

        result = f"Busy slots on {date_str}:\n"
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            summary = event.get('summary', 'Busy')
            # Extract just the time part for readability
            time_part = start.split('T')[1].split('+')[0] if 'T' in start else "All Day"
            result += f"- {time_part}: {summary}\n"
            
        return result + "\nAny time not listed above is available."

    except Exception as e:
        return f"Failed to check calendar: {str(e)}"

@tool
def book_appointment(start_datetime: str, duration_minutes: int, summary: str):
    """
    Books a meeting on Google Calendar.
    start_datetime format: 'YYYY-MM-DDTHH:MM:SS' (e.g., 2024-06-20T14:00:00)
    """
    try:
        print(f"✅ Booking '{summary}' at {start_datetime}")
        creds = get_google_credentials()
        service = build('calendar', 'v3', credentials=creds)

        # Calculate End Time
        start_dt = datetime.strptime(start_datetime, "%Y-%m-%dT%H:%M:%S")
        end_dt = start_dt + timedelta(minutes=duration_minutes)

        event_body = {
            'summary': summary,
            'start': {
                'dateTime': start_dt.isoformat(),
                'timeZone': 'UTC', # Change this to 'Asia/Kolkata' if needed
            },
            'end': {
                'dateTime': end_dt.isoformat(),
                'timeZone': 'UTC',
            },
        }

        event = service.events().insert(calendarId='primary', body=event_body).execute()
        
        return f"Success! Event created: {event.get('htmlLink')}"

    except Exception as e:
        return f"Failed to book appointment: {str(e)}"


@tool
def send_email(recipient:str, subject: str, body: str):
    """Sends an email to the specified recipient."""
    print(f"📧 Sending email to {recipient} | Subject: {subject}")
    # TODO: Replace with Gmail API or SMTP
    return "Email sent successfully."

@tool
def send_whatsapp(number:str, message: str):
    """Sends a WhatsApp message to a phone number."""
    print(f"💬 WhatsApp to {number}: {message}")
    # TODO: Replace with Twilio/Meta API
    return "WhatsApp message delivered."

# --- 3. ANALYST TOOLS (RAG + Expenses) ---
@tool
def expense_analyzer(query: str) -> dict:
    """
    Analyze expenses and provide insights. Use this when the user asks about 
    spending, budget, or financial analysis.
    """
    print(f"🧾 Analyzing expense: {query}")
    try:
        # Assuming you have a separate expense service running
        response = requests.post(
            "http://localhost:9001/analyze",
            json={"query": query},
            timeout=10
        )
        return response.json()
    except Exception as e:
        return {"error": "Expense service unavailable. " + str(e)}
    
# --- 4. TOOL LISTS EXPORT ---
scheduler_tools = [check_calendar_availability, book_appointment]
comms_tools = [send_email,send_whatsapp]
analyst_tools = [expense_analyzer] # RAG is handled via context injection in chat_service