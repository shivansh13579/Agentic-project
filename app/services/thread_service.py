# app/services/thread_service.py

from sqlmodel import Session, select
from app.db.database import engine
from app.models.db_models import Thread
from datetime import datetime


class ThreadService:

    def is_thread_owned_by_user(self, thread_id: str, user_id: str) -> bool:
        with Session(engine) as session:
            stmt = select(Thread).where(
                Thread.thread_id == thread_id,
                Thread.user_id == user_id  
            )
            return session.exec(stmt).first() is not None

    def create_thread(self, user_id: str, thread_name=None, description=None):
        with Session(engine) as session:
            thread = Thread(
                thread_name=thread_name or "New Chat", description=description or "",
                user_id=user_id
            )
            session.add(thread)
            session.commit()
            session.refresh(thread)
            return thread

    def get_thread(self, thread_id: str):
        with Session(engine) as session:
            return session.get(Thread, thread_id)

    def get_all_threads(self):
        with Session(engine) as session:
            return session.exec(select(Thread)).all()

    def update_thread(self, thread_id: str, **kwargs):
        with Session(engine) as session:
            thread = session.get(Thread, thread_id)
            if not thread:
                return None

            for key, value in kwargs.items():
                if hasattr(thread, key):
                    setattr(thread, key, value)

            thread.updated_at = datetime.utcnow()

            session.add(thread)
            session.commit()
            session.refresh(thread)
            return thread

    def delete_thread(self, thread_id: str):
        with Session(engine) as session:
            thread = session.get(Thread, thread_id)
            if not thread:
                return False

            session.delete(thread)
            session.commit()
            return True

    def increment_message_count(self, thread_id: str):
        with Session(engine) as session:
            thread = session.get(Thread, thread_id)
            if not thread:
                return None

            thread.message_count += 1
            thread.updated_at = datetime.utcnow()

            session.add(thread)
            session.commit()
            session.refresh(thread)
            return thread

    def search_threads(self, query: str):
        with Session(engine) as session:
            statement = select(Thread).where(
                Thread.thread_name.ilike(f"%{query}%")
                | Thread.description.ilike(f"%{query}%")
            )
            return session.exec(statement).all()


thread_service = ThreadService()
