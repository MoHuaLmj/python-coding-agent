"""Pydantic schemas for API requests and responses."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class CreateSessionRequest(BaseModel):
    project_path: str
    options: Optional[Dict[str, str]] = None


class CreateSessionResponse(BaseModel):
    session_id: str
    project_path: str
    created_at: str


class GetSessionResponse(BaseModel):
    id: str
    project_path: str
    created_at: str
    updated_at: str
    messages: List[Dict[str, Any]] = []
    tasks: List[Dict[str, Any]] = []
    state: Dict[str, Any] = {}


class ListSessionsResponse(BaseModel):
    sessions: List[Dict[str, Any]]
    total: int


class SendMessageRequest(BaseModel):
    session_id: str
    content: str
    type: str = "user"


class SendMessageResponse(BaseModel):
    message_id: str
    timestamp: int


class TaskResponse(BaseModel):
    id: str
    type: str
    status: str
    description: str
    current_step: int
    error: Optional[str] = None


class AgentStatusResponse(BaseModel):
    agent_type: str
    status: str
    session_id: str = ""
    current_task_id: str = ""