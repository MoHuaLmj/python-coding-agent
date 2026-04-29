"""In-memory storage for sessions and data."""

import uuid
from datetime import datetime
from typing import Any, Dict, Optional


class MemoryStore:
    """Simple in-memory store for sessions and agents."""

    def __init__(self):
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._agents: Dict[str, Dict[str, Any]] = {}
        self._tasks: Dict[str, Dict[str, Any]] = {}
        self._messages: Dict[str, list] = {}

    def create_session(self, project_path: str) -> Dict[str, Any]:
        """Create a new session."""
        session_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        session = {
            "id": session_id,
            "project_path": project_path,
            "created_at": now,
            "updated_at": now,
            "state": {
                "variables": {},
                "active_agents": [],
            },
            "messages": [],
            "tasks": [],
        }

        self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID."""
        return self._sessions.get(session_id)

    def list_sessions(self) -> list:
        """List all sessions."""
        return list(self._sessions.values())

    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    def update_session(self, session_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Update session fields."""
        session = self._sessions.get(session_id)
        if session:
            session.update(kwargs)
            session["updated_at"] = datetime.utcnow().isoformat()
        return session

    def create_task(self, session_id: str, task_type: str, description: str) -> Dict[str, Any]:
        """Create a new task."""
        task_id = str(uuid.uuid4())
        task = {
            "id": task_id,
            "session_id": session_id,
            "type": task_type,
            "status": "pending",
            "description": description,
            "steps": [],
            "current_step": 0,
            "created_at": datetime.utcnow().isoformat(),
        }
        self._tasks[task_id] = task
        return task

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task by ID."""
        return self._tasks.get(task_id)

    def update_task(self, task_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Update task fields."""
        task = self._tasks.get(task_id)
        if task:
            task.update(kwargs)
        return task

    def create_message(
        self, session_id: str, role: str, content: str, metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Create a new message."""
        msg_id = str(uuid.uuid4())
        message = {
            "id": msg_id,
            "role": role,
            "content": content,
            "timestamp": int(datetime.utcnow().timestamp() * 1000),
            "metadata": metadata or {},
        }

        if session_id not in self._messages:
            self._messages[session_id] = []
        self._messages[session_id].append(message)

        return message

    def get_messages(self, session_id: str) -> list:
        """Get messages for a session."""
        return self._messages.get(session_id, [])

    def set_agent_status(
        self, agent_type: str, status: str, session_id: str = "", task_id: str = ""
    ) -> None:
        """Set agent status."""
        self._agents[agent_type] = {
            "type": agent_type,
            "status": status,
            "session_id": session_id,
            "current_task_id": task_id,
        }

    def get_agent_status(self, agent_type: str) -> Dict[str, Any]:
        """Get agent status."""
        return self._agents.get(agent_type, {
            "type": agent_type,
            "status": "idle",
            "session_id": "",
            "current_task_id": "",
        })

    def list_agents(self) -> list:
        """List all agents."""
        return list(self._agents.values())