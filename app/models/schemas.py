from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ChatMessage(BaseModel):
    content: str
    thread_id: str = "default-thread"
    conversation_state: str


class ChatResponse(BaseModel):
    message_id: str
    content: str
    role: str
    timestamp: datetime


class StreamChunk(BaseModel):
    message_id: str
    content: str
    role: str = "assistant"
    timestamp: str
    is_complete: bool = False
    error: Optional[str] = None


class ThreadCreate(BaseModel):
    thread_name: Optional[str] = Field(None, description="Name for the thread")
    description: Optional[str] = Field(None, description="Thread description")


class ThreadUpdate(BaseModel):
    thread_name: Optional[str] = Field(None, description="New thread name")
    description: Optional[str] = Field(None, description="New description")


class ThreadResponse(BaseModel):
    thread_id: str = Field(..., description="Unique thread ID")
    thread_name: str = Field(..., description="Thread name")
    description: Optional[str] = Field(None, description="Thread description")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    message_count: int = Field(0, description="Number of messages in thread")
    is_active: bool = Field(True, description="Whether thread is active")


class ThreadListResponse(BaseModel):
    count: int = Field(..., description="Total number of threads")
    threads: List[ThreadResponse] = Field(..., description="List of threads")


class SearchThreadsResponse(BaseModel):
    count: int = Field(..., description="Number of results")
    query: str = Field(..., description="Search query")
    results: List[ThreadResponse] = Field(..., description="Search results")
