"""API routes for sessions."""

from typing import Optional
from fastapi import APIRouter, HTTPException

from coding_agent.storage import MemoryStore, FileStore
from coding_agent.api.schemas import (
    CreateSessionRequest,
    CreateSessionResponse,
    GetSessionResponse,
    ListSessionsResponse,
    SendMessageRequest,
    SendMessageResponse,
)

router = APIRouter()
memory_store = MemoryStore()
file_store = FileStore()


@router.post("/", response_model=CreateSessionResponse)
async def create_session(request: CreateSessionRequest):
    """Create a new session."""
    session = memory_store.create_session(request.project_path)

    # Also save to file for persistence
    file_store.save_session(session)

    return CreateSessionResponse(
        session_id=session["id"],
        project_path=session["project_path"],
        created_at=session["created_at"],
    )


@router.get("/{session_id}", response_model=GetSessionResponse)
async def get_session(session_id: str):
    """Get session by ID."""
    session = memory_store.get_session(session_id)
    if not session:
        # Try file store
        session = file_store.load_session(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return GetSessionResponse(**session)


@router.get("/", response_model=ListSessionsResponse)
async def list_sessions(project_path: Optional[str] = None):
    """List all sessions."""
    sessions = memory_store.list_sessions()

    if not sessions and project_path:
        # Try file store
        sessions = file_store.list_sessions(project_path)

    return ListSessionsResponse(
        sessions=sessions,
        total=len(sessions),
    )


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    """Delete a session."""
    memory_store.delete_session(session_id)
    file_store.delete_session(session_id)
    return {"success": True}


@router.post("/message", response_model=SendMessageResponse)
async def send_message(request: SendMessageRequest):
    """Send a message to a session."""
    session = memory_store.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    message = memory_store.create_message(
        request.session_id,
        role="user",
        content=request.content,
    )

    return SendMessageResponse(
        message_id=message["id"],
        timestamp=message["timestamp"],
    )