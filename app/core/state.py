from typing import Annotated,TypedDict,List,Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from app.models.appointment import Appointment

class AgentState(TypedDict):
    # 'messages' holds the entire conversation history
    messages: Annotated[List[BaseMessage], add_messages]
    # 'next' tells the graph which node to visit next (e.g., "Scheduler", "FINISH")
    next: str
    user_id: str
    thread_id: str
    
    appointment: Optional[Appointment]