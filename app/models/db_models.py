# app/models/db_models.py

from sqlmodel import SQLModel, Field
from sqlalchemy import Column, Text
from datetime import datetime
import uuid


class Thread(SQLModel, table=True):
    thread_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    thread_name: str
    description: str | None = None
    user_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    message_count: int = Field(default=0)
    is_active: bool = Field(default=True)



class Message(SQLModel, table=True):
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    thread_id: str = Field(index=True)
    user_id: str = Field(index=True)
    role: str
    content: str = Field(sa_column=Column(Text))
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class User(SQLModel, table=True):
    user_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    fullName:str = Field(index=True,nullable=False)
    email: str = Field(index=True, unique=True, nullable=False)
    password: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
