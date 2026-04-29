"""API routes for agents."""

from typing import Dict
from fastapi import APIRouter

from coding_agent.agent.base import AgentStatus, AgentType
from coding_agent.storage import MemoryStore

router = APIRouter()
memory_store = MemoryStore()

# In-memory agent states
_agent_states: Dict[str, Dict] = {}


@router.get("/status")
async def get_agent_status(agent_type: str = "commander"):
    """Get agent status."""
    status = memory_store.get_agent_status(agent_type)
    return {
        "agent_type": status.get("type", agent_type),
        "status": status.get("status", "idle"),
        "session_id": status.get("session_id", ""),
        "current_task_id": status.get("current_task_id", ""),
    }


@router.get("/status/all")
async def list_agents():
    """List all agent statuses."""
    agents = memory_store.list_agents()

    # If no agents, return defaults
    if not agents:
        default_agents = [
            {"type": "commander", "status": "idle", "session_id": "", "current_task_id": ""},
            {"type": "coder", "status": "idle", "session_id": "", "current_task_id": ""},
            {"type": "reviewer", "status": "idle", "session_id": "", "current_task_id": ""},
            {"type": "terminal", "status": "idle", "session_id": "", "current_task_id": ""},
        ]
        return {"agents": default_agents}

    return {"agents": agents}


@router.post("/status")
async def set_agent_status(
    agent_type: str,
    status: str,
    session_id: str = "",
    task_id: str = "",
):
    """Set agent status."""
    memory_store.set_agent_status(agent_type, status, session_id, task_id)
    return {"success": True}


@router.get("/types")
async def list_agent_types():
    """List available agent types."""
    return {
        "types": [
            {"type": t.value, "description": t.name}
            for t in AgentType
        ]
    }