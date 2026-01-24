# app/services/message_service.py

from sqlmodel import Session, select
from app.db.database import engine
from app.models.db_models import Message
from app.api.websocket_manager import ws_manager
import asyncio


class MessageService:

    async def add_message(self, thread_id,user_id, role, content):
        with Session(engine) as session:
            new_msg = Message(thread_id=thread_id, user_id=user_id, role=role, content=content)
            session.add(new_msg)
            session.commit()
            session.refresh(new_msg)

            # asyncio.create_task(
            #     ws_manager.broadcast(
            #         {
            #             "event": "new_message",
            #             "thread_id": thread_id,
            #             "role": role,
            #             "content": content,
            #             "timestamp": new_msg.timestamp.isoformat(),
            #         }
            #     )
            # )

            await ws_manager.broadcast(
                    {
                        "event": "new_message",
                        "thread_id": thread_id,
                        "role": role,
                        "content": content,
                        "timestamp": new_msg.timestamp.isoformat(),
                    }
            )
          

        return new_msg

    def get_messages(self, thread_id,user_id: str):
        with Session(engine) as session:
            stmt = select(Message).where(Message.thread_id == thread_id,Message.user_id == user_id)
            return session.exec(stmt).all()


message_service = MessageService()
