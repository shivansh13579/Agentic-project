import uuid
import os
import logging 
from typing import TypedDict, Annotated, List

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
 
# --- IMPORTS FOR AGENTS ---
from app.core.state import AgentState 
from app.agents.supervisor import create_supervisor_node
from app.agents.tools1 import comms_tools, analyst_tools

# --- EXISTING SERVICES ---
from app.services.thread_service import thread_service
from app.services.message_service import message_service
from app.services.rag_service import rag_service
from datetime import datetime

from app.services.appointment.booking_engine import booking_engine
from app.services.appointment.booking_parser import extract_booking_fields

# promts
from app.core.promts import get_supervisor_system_prompt

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class ChatService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY missing")

        # 1. Initialize the Main LLM
        self.llm = ChatOpenAI(
            model="gpt-4o-mini", 
            temperature=0.7,
            api_key=api_key,
            streaming=True
        )

        self.checkpointer = InMemorySaver()
        self._initialize_supervisor_graph()

    def _create_worker_node(self, tools, system_prompt):
        """
        Manually creates a worker agent (Graph) to avoid version issues 
        with create_react_agent.
        """
        # 1. Create a mini-graph state
        class WorkerState(TypedDict):
            messages: Annotated[List[BaseMessage], add_messages]
            

        # 2. Bind tools to the LLM
        llm_with_tools = self.llm.bind_tools(tools)

        # 3. Define the LLM Node
        def call_model(state):
           
            messages = state["messages"]
            messages_with_prompt = [
            SystemMessage(content=system_prompt)
            ] + messages
            # Prepend the system prompt manually
            response = llm_with_tools.invoke(messages_with_prompt)
            return {"messages": [response]}

        # 4. Define the Tools Node
        tool_node = ToolNode(tools)

        # 5. Build the Graph
        worker_graph = StateGraph(WorkerState)
        worker_graph.add_node("agent", call_model)
        worker_graph.add_node("tools", tool_node)

        worker_graph.add_edge(START, "agent")
        
        # Logic: If tools called -> go to tools, else -> END
        def should_continue(state):
            last_message = state["messages"][-1]
            if last_message.tool_calls:
                return "tools"
            return END

        worker_graph.add_conditional_edges("agent", should_continue, ["tools", END])
        worker_graph.add_edge("tools", "agent")

        return worker_graph.compile()
    
   

    def _initialize_supervisor_graph(self):
        """
        Builds the Multi-Agent 'Star' Graph
        """
        comms_agent = self._create_worker_node(
            comms_tools, 
            "You are a Communicator. Send emails and WhatsApp messages."
        )
        analyst_agent = self._create_worker_node(
            analyst_tools, 
            "You are an Analyst. Use RAG to answer questions from documents."
        )

        # --- B. Create the Supervisor ---
        supervisor_node = create_supervisor_node("Route general questions to Analyst, messages to Communicator.")

        # --- C. Build the Main Graph ---
        workflow = StateGraph(AgentState)

        # Add Nodes
        workflow.add_node("Supervisor", supervisor_node)
        workflow.add_node("Communicator", comms_agent)
        workflow.add_node("Analyst", analyst_agent)

        # Add Edges (Workers always report back to Supervisor)
        workflow.add_edge("Communicator", "Supervisor")
        workflow.add_edge("Analyst", "Supervisor")

        # Add Conditional Routing
        workflow.add_conditional_edges(
            "Supervisor",
            lambda x: x["next"], 
            {
                "Communicator": "Communicator",
                "Analyst": "Analyst",
                "FINISH": END
            }
        )

        workflow.add_edge(START, "Supervisor")

        self.chatbot = workflow.compile(checkpointer=self.checkpointer)

    async def _prepare_chat_context(self, message: str, thread_id: str, user_id: str):
        if not thread_service.is_thread_owned_by_user(thread_id, user_id):
            raise Exception("Unauthorized thread access")

                # ✅ Add log
        logger.info(f"Processing message for Thread: {thread_id}, User: {user_id}")

        await message_service.add_message(thread_id, user_id, "user", message)
        thread_service.increment_message_count(thread_id)

        context = rag_service.get_context(user_id, thread_id, message)
        final_prompt = rag_service.format_prompt(message, context)
        
        return final_prompt

    async def process_message(self, message: str, thread_id: str, user_id: str):
        print("🔥 NEW VERSION OF process_message LOADED")

        booking_keywords = ["book", "appointment", "schedule", "call","meet"]
        
        appt = booking_engine.load_or_create(user_id, thread_id)
        if appt.status == "DRAFT" \
           or any(k in message.lower() for k in booking_keywords) \
           or message.lower() in ["yes","confirm"]:
            data = extract_booking_fields(message)
            appt = booking_engine.update_fields(appt,data)

            missing = booking_engine.missing_fields(appt)

            if missing:
                reply = booking_engine.ask_next_question(missing)

            elif message.lower() in ["yes", "confirm"]:
                reply = booking_engine.finalize(appt)
            
            else:
                reply = booking_engine.summary(appt)
            
            saved = await message_service.add_message(thread_id,user_id,"assistant",reply)
            thread_service.increment_message_count(thread_id)
            return saved 

        final_prompt = await self._prepare_chat_context(message, thread_id, user_id)
        config = {"configurable": {"thread_id": thread_id}}
        
        response = await self.chatbot.ainvoke(
            {
             "messages": [HumanMessage(content=final_prompt)],
              "user_id": user_id,
              "thread_id": thread_id
            },
            config=config
        )

        # The final message usually comes from the last worker or the Supervisor's final summary
        ai_text = response["messages"][-1].content
        response = await message_service.add_message(thread_id, user_id, "assistant", ai_text)
        thread_service.increment_message_count(thread_id)
        return response

    async def process_message_stream(self, message: str, thread_id: str, user_id: str):
        """
        Stream events to frontend to reduce perceived latency.
        """
        final_prompt = await self._prepare_chat_context(message, thread_id, user_id)
        config = {"configurable": {"thread_id": thread_id}}

        collected_content = ""
        
        logger.info("🚀 Starting Graph Stream...")

        async for event in self.chatbot.astream_events(
            {"messages": [HumanMessage(content=final_prompt)]},
            config=config,
            version="v1"
        ):
            kind = event["event"]
            
            # ✅ Debug Log: See which node is working
            if kind == "on_chain_start":
                node_name = event.get("name", "Unknown")
                if node_name in ["Scheduler", "Supervisor", "tools"]:
                    logger.info(f"🔄 Graph Node Active: {node_name}")

            if kind == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                # Filter out Supervisor routing (which is usually empty content or tool_calls)
                if chunk.content:
                    collected_content += chunk.content
                    yield {
                        "message_id": str(uuid.uuid4()),
                        "content": chunk.content,
                        "role": "assistant",
                        "is_complete": False
                    }

        logger.info("✅ Stream Finished.")

        if collected_content:
            await message_service.add_message(thread_id, user_id, "assistant", collected_content)
            thread_service.increment_message_count(thread_id)

        yield {"content": "", "is_complete": True}

    def get_thread_history(self, thread_id: str, user_id: str):
        return message_service.get_messages(thread_id, user_id)

chat_service = ChatService()