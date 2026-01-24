from typing import Literal
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from pydantic import BaseModel
import os

# 1. Define the structure for the Routing Decision
class RouteResponse(BaseModel):
    next: Literal["Scheduler", "Communicator", "Analyst", "FINISH"]

def create_supervisor_node(system_prompt: str):
    """
    Creates a processing node that decides the next agent to call.
    Uses 'with_structured_output' for stability.
    """
    llm = ChatOpenAI(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="messages"),
            (
                "system",
                "Given the conversation above, who should act next?"
                " Or should we FINISH?",
            ),
        ]
    )

    # Modern way to get structured JSON output
    # We convert the Pydantic object back to a dict for the StateGraph
    supervisor_chain = (
        prompt 
        | llm.with_structured_output(RouteResponse) 
        | (lambda x: x.model_dump())
    )

    return supervisor_chain