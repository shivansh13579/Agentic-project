from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.api.websocket_manager import ws_manager
import asyncio

router = APIRouter()


@router.websocket("/ws/chat")
async def chat_ws(ws: WebSocket):
    await ws_manager.connect(ws)

    try:
        while True:
            # await asyncio.sleep(1)
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)
