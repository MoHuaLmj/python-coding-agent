"""LangGraph workflow edges definitions."""

from typing import Literal

from .base import AgentType
from .state import AgentState


def route_after_think(state: AgentState) -> Literal["delegate", "confirm", "complete"]:
    """Route after commander thinks about the task."""
    if state.needs_confirmation:
        return "confirm"

    if state.is_complete or state.error:
        return "complete"

    # Need to delegate to sub-agents
    return "delegate"


def route_after_delegate(state: AgentState) -> Literal["coder", "reviewer", "terminal", "aggregate"]:
    """Route to appropriate sub-agent based on task type."""
    task_type = state.task.get("type", "") if state.task else ""

    if task_type in ("code", "implement", "write"):
        return "coder"
    elif task_type in ("review", "check", "validate"):
        return "reviewer"
    elif task_type in ("shell", "terminal", "exec"):
        return "terminal"
    else:
        # Default to coder for unknown types
        return "coder"


def should_continue_loop(state: AgentState) -> Literal["think", "end"]:
    """Check if we should continue the agent loop."""
    # Check if we've delegated to sub-agents and need to aggregate
    if state.agent_results:
        return "end"

    # Check if task is complete
    if state.is_complete or state.error:
        return "end"

    return "end"


def aggregate_results_condition(state: AgentState) -> Literal["aggregate", "complete"]:
    """Check if we should aggregate results or complete."""
    # If we have results from all expected agents, aggregate
    if len(state.agent_results) >= len(state.plan.get("agents", [])) if state.plan else False:
        return "aggregate"

    return "complete"