from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect
from typing import List


class WebSocketManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active_connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active_connections:
            self.active_connections.remove(ws)

    async def broadcast(self, data: dict):
        dead_connections = []

        for ws in self.active_connections:
            try:
                await ws.send_json(data)
            except (WebSocketDisconnect,RuntimeError, asyncio.CancelledError):
                dead_connections.append(ws)
        
        for ws in dead_connections:
            self.disconnect(ws)


ws_manager = WebSocketManager()
