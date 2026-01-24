from fastapi import APIRouter, HTTPException
from typing import List, Optional
from app.models.schemas import (
    ThreadCreate,
    ThreadUpdate,
    ThreadResponse,
    ThreadListResponse,
    SearchThreadsResponse,
)
from app.services.thread_service import thread_service
from app.core.security import get_current_user
from fastapi import Depends

router = APIRouter()


@router.post("/", response_model=ThreadResponse)
async def create_thread(thread_data: ThreadCreate,user_id: str = Depends(get_current_user)):
    print("thread_data", thread_data)
    """
    Create a new chat thread
    
    - **thread_name**: Optional name for the thread
    - **description**: Optional description
    - Returns: Thread details
    """
    thread = thread_service.create_thread(
        thread_name=thread_data.thread_name, user_id=user_id, description=thread_data.description
    )

    return thread


@router.get("/", response_model=ThreadListResponse)
async def list_threads():
    threads = thread_service.get_all_threads()

    # Convert SQLModel → dict
    thread_dicts = [t.dict() for t in threads]

    # Sort by updated_at OR created_at
    sorted_threads = sorted(
        thread_dicts,
        key=lambda x: x.get("updated_at") or x.get("created_at"),
        reverse=True,
    )

    return ThreadListResponse(count=len(sorted_threads), threads=sorted_threads)


@router.get("/{thread_id}", response_model=dict)
async def get_thread(thread_id: str):
    """
    Get details of a specific thread

    - **thread_id**: ID of the thread to retrieve
    - Returns: Thread details
    """
    thread = thread_service.get_thread(thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")

    return thread.dict()


@router.put("/{thread_id}", response_model=dict)
async def update_thread(
    thread_id: str, thread_name: Optional[str] = None, description: Optional[str] = None
):
    """
    Update a thread's name or description

    - **thread_id**: ID of the thread to update
    - **thread_name**: New thread name (optional)
    - **description**: New description (optional)
    - Returns: Updated thread details
    """
    updates = {}
    if thread_name is not None:
        updates["thread_name"] = thread_name
    if description is not None:
        updates["description"] = description

    thread = thread_service.update_thread(thread_id, **updates)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")

    return thread.dict()


@router.delete("/{thread_id}")
async def delete_thread(thread_id: str):
    """
    Delete a thread

    - **thread_id**: ID of the thread to delete
    - Returns: Success message
    """
    success = thread_service.delete_thread(thread_id)
    if not success:
        raise HTTPException(status_code=404, detail="Thread not found")

    return {"message": f"Thread {thread_id} deleted successfully"}


@router.get("/search/{query}", response_model=dict)
async def search_threads(query: str):
    """
    Search threads by name or description

    - **query**: Search query
    - Returns: Matching threads
    """
    results = thread_service.search_threads(query)
    return {"count": len(results), "query": query, "results": results}
