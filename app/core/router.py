from langchain_openai import ChatOpenAI
import os

def rule_router(message: str) -> str | None:
    text = message.lower()
    
    schedule_keywords = ["book", "appointment", "meeting", "schedule", "time", "date"]
    rag_keywords = ["explain", "what is", "how to", "document", "pdf"]
    comms_keywords = ["email", "mail", "whatsapp", "message", "send"]

    if any(k in text for k in schedule_keywords):
        return "Scheduler"
    
    if any(k in text for k in rag_keywords):
        return "Analyst"
    

    if any (k in text for k in comms_keywords):
        return "Communicator"
    
    return None

router_llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    max_tokens=10,
    api_key=os.getenv("OPENAI_API_KEY")
)

def llm_router(message: str) -> str:
    prompt = f"""
Choose ONE agent:
Scheduler
Analyst
Communicator
FINISH

Message: {message}
Return only one word.
"""
    return router_llm.invoke(prompt).content.strip()
