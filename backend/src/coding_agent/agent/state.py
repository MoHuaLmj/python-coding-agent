"""LangGraph Agent state definitions."""

from dataclasses import dataclass, field
import time
from typing import Any, Literal

from .base import AgentStatus, AgentType


@dataclass
class AgentState:
    """State for the LangGraph agent workflow."""

    # Messages in the conversation
    messages: list[dict[str, Any]] = field(default_factory=list)

    # Current task being processed
    task: dict[str, Any] | None = None

    # Current agent handling the task
    current_agent: AgentType = AgentType.COMMANDER

    # Result of agent execution
    result: dict[str, Any] | None = None

    # Error if any occurred
    error: str | None = None

    # Whether task is complete
    is_complete: bool = False

    # Active sub-agents and their results
    agent_results: dict[str, Any] = field(default_factory=dict)

    # Plan from thinking phase
    plan: dict[str, Any] | None = None

    # Confirmation needed
    needs_confirmation: bool = False
    confirmations: list[dict[str, Any]] = field(default_factory=list)


def create_initial_state(task: dict[str, Any]) -> AgentState:
    """Create initial state for a new task."""
    return AgentState(
        messages=[],
        task=task,
        current_agent=AgentType.COMMANDER,
        result=None,
        error=None,
        is_complete=False,
        agent_results={},
        plan=None,
        needs_confirmation=False,
        confirmations=[],
    )


def add_message(state: AgentState, role: str, content: str) -> AgentState:
    """Add a message to the state."""
    state.messages.append({
        "role": role,
        "content": content,
        "timestamp": time.time(),
    })
    return state


def update_task_status(state: AgentState, status: str) -> AgentState:
    """Update the current task status."""
    if state.task:
        state.task["status"] = status
    return state


def set_result(state: AgentState, agent_type: AgentType, result: Any) -> AgentState:
    """Set result from a sub-agent."""
    state.agent_results[agent_type.value] = result
    return state


def mark_complete(state: AgentState, final_result: dict[str, Any]) -> AgentState:
    """Mark the task as complete."""
    state.is_complete = True
    state.result = final_result
    return state


def mark_error(state: AgentState, error: str) -> AgentState:
    """Mark the state as error."""
    state.error = error
    state.is_complete = True
    return state