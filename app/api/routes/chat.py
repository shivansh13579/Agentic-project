from fastapi import APIRouter
from app.models.schemas import ChatMessage, ChatResponse
from app.services.chat_service import chat_service
from typing import List
import json
from fastapi.responses import StreamingResponse
from app.core.security import get_current_user
from fastapi import Depends

router = APIRouter()


@router.post("/message", response_model=ChatResponse)
async def send_message(message: ChatMessage,user_id: str = Depends(get_current_user)):
    """Send a chat message and get response"""
    response = await chat_service.process_message(message.content, message.thread_id,message.conversation_state,user_id)
    return ChatResponse(**response.dict())


@router.get("/threads/{thread_id}/messages", response_model=List[ChatResponse])
async def get_thread_messages(thread_id: str,user_id: str = Depends(get_current_user)):
    """Get all messages for a thread"""
    messages = chat_service.get_thread_history(thread_id,user_id)
    return [ChatResponse(**msg.dict()) for msg in messages]


@router.post("/stream")
async def stream_message(message: ChatMessage,user_id: str = Depends(get_current_user)):
    """Stream chat response word-by-word (Streamlit style)"""

    async def event_generator():
        """Generate Server-Sent Events for streaming"""
        try:
            # Get the streaming generator
            stream = chat_service.process_message_stream(
                message.content, message.thread_id,user_id
            )

            # Send each word as a separate event
            async for word_chunk in stream:
                yield f"data: {json.dumps(word_chunk)}\n\n"

            # Send completion event
            yield "data: [DONE]\n\n"

        except Exception as e:
            # Send error event
            error_data = {
                "error": str(e),
                "message": "Streaming failed",
                "is_complete": True,
            }
            yield f"data: {json.dumps(error_data)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Important for streaming
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*",
        },
    )


@router.post("/stream/simulated")
async def stream_message_simulated(message: ChatMessage,user_id: str = Depends(get_current_user)):
    """Simulated streaming - gets full response then streams it word by word"""

    async def simulate_streaming():
        # First get the complete response
        response = chat_service.process_message(message.content, message.thread_id,user_id)

        full_text = response["content"]
        message_id = response["message_id"]

        # Split into words and stream them
        words = full_text.split(" ")

        for i, word in enumerate(words):
            chunk_data = {
                "message_id": message_id,
                "content": word + (" " if i < len(words) - 1 else ""),
                "role": "assistant",
                "timestamp": datetime.now().isoformat(),
                "is_complete": i == len(words) - 1,
            }
            yield f"data: {json.dumps(chunk_data)}\n\n"

            # Simulate typing speed (adjust delay here)
            import asyncio

            await asyncio.sleep(0.03)  # 30ms between words

        # Send completion event
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        simulate_streaming(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
