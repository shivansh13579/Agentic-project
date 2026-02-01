import re
import json
import os
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY")
)

PROMPT = """
Extract booking info from user message.
Return JSON only.

{
 "reason": string or null,
 "appointment_date": YYYY-MM-DD or null,
 "start_time": HH:MM or null,
 "duration_minutes": number or null
}

Message: {text}
"""


# ---------- FAST REGEX PARSER ----------
def fast_extract(text: str):
    data = {
        "reason": None,
        "appointment_date": None,
        "start_time": None,
        "duration_minutes": None
    }

    date = re.search(r"\d{4}-\d{2}-\d{2}", text)
    time = re.search(r"\b\d{1,2}:\d{2}\b", text)
    duration = re.search(r"\b(\d+)\s*(minutes|min)\b", text)

    if date:
        data["appointment_date"] = date.group()

    if time:
        data["start_time"] = time.group()

    if duration:
        data["duration_minutes"] = int(duration.group(1))

    if len(text.split()) > 4:
        data["reason"] = text

    return data


# ---------- SMART PARSER ----------
def extract_booking_fields(text: str):

    data = fast_extract(text)

    # If regex found anything → skip LLM
    if any(data.values()):
        return data

    # fallback to LLM
    res = llm.invoke(PROMPT.replace("{text}", text))
    try:
        return json.loads(res.content)
    except:
        return {}
