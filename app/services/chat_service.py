import os
import logging 

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# --- EXISTING SERVICES ---
from app.services.thread_service import thread_service
from app.services.message_service import message_service
from app.services.rag_service import rag_service

from app.services.appointment.booking_engine import booking_engine
from app.services.appointment.booking_parser import extract_booking_fields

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

    async def process_message(self, message: str, thread_id: str,conversation_state: str, user_id: str):
        logger.info(f"MODE={conversation_state}")

        await message_service.add_message(
            thread_id,user_id,"user",message
        )
        thread_service.increment_message_count(thread_id)

        if conversation_state == "BOOKING":
            return await self._handle_booking(message,thread_id,user_id)
        
        if conversation_state == "DOCUMENT":
            return await self._handle_document(message,thread_id,user_id)
        
        return await self._handle_general_chat(message,thread_id,user_id)
    
    async def _handle_booking(self,message,thread_id,user_id):
        appt = booking_engine.load_or_create(user_id, thread_id)
        data = extract_booking_fields(message)
        appt = booking_engine.update_fields(appt,data)

        missing = booking_engine.missing_fields(appt)

        if missing:
            reply = booking_engine.ask_next_question(missing)

        elif message.lower() in ["yes", "confirm"]:
            reply = booking_engine.finalize(appt)

        else:
            reply = booking_engine.summary(appt) 
        
        saved = await message_service.add_message(
            thread_id,user_id,"assistant",reply
        )
        thread_service.increment_message_count(thread_id)

        return saved
    
    async def _handle_document(self,message,thread_id,user_id):
        answer = rag_service.query_document(
            user_id=user_id,
            thread_id=thread_id,
            question=message
        )

        saved = await message_service.add_message(
            thread_id,user_id,"assistant",answer
        )
        thread_service.increment_message_count(thread_id)
        return saved
    
    async def _handle_general_chat(self,message,thread_id,user_id):
        context = rag_service.get_context(
            user_id=user_id,
            thread_id=thread_id,
            query=message
        )
        final_prompt = rag_service.format_prompt(
            query=message,
            context=context
        )


        response = await self.llm.ainvoke(
           [HumanMessage(content=final_prompt)]
        )
        
        ai_text = response.content

        saved = await message_service.add_message(
            thread_id,user_id,"assistant",ai_text
        )
        thread_service.increment_message_count(thread_id)
        return saved
    
    def get_thread_history(self, thread_id: str, user_id: str):
        return message_service.get_messages(thread_id, user_id)

chat_service = ChatService()