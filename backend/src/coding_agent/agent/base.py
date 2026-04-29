"""Base agent class for all agents."""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, AsyncIterator


class AgentStatus(Enum):
    """Agent status enum."""
    IDLE = "idle"
    THINKING = "thinking"
    EXECUTING = "executing"
    WAITING = "waiting"
    ERROR = "error"


class AgentType(Enum):
    """Agent type enum."""
    COMMANDER = "commander"
    CODER = "coder"
    REVIEWER = "reviewer"
    TERMINAL = "terminal"
    SEARCHER = "searcher"
    TESTER = "tester"


@dataclass
class AgentMessage:
    """Agent message."""
    id: str
    role: str
    content: str
    timestamp: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentTask:
    """Agent task."""
    id: str
    type: str
    description: str
    status: str = "pending"
    steps: list[dict[str, Any]] = field(default_factory=list)
    current_step: int = 0
    result: Any = None
    error: str | None = None


class BaseAgent(ABC):
    """Base class for all agents."""

    def __init__(
        self,
        agent_id: str,
        agent_type: AgentType,
        llm: Any,
        tools: dict[str, Any],
        event_callback: Callable[[str, Any], None] | None = None,
    ):
        self.id = agent_id
        self.type = agent_type
        self.llm = llm
        self.tools = tools
        self.status = AgentStatus.IDLE
        self.event_callback = event_callback
        self._message_history: list[AgentMessage] = []
        self._current_task: AgentTask | None = None

    @abstractmethod
    async def think(self, context: dict[str, Any]) -> dict[str, Any]:
        """Process input and decide on actions."""
        pass

    @abstractmethod
    async def act(self, plan: dict[str, Any]) -> list[Any]:
        """Execute the plan using tools."""
        pass

    async def execute(self, context: dict[str, Any]) -> dict[str, Any]:
        """Execute a task end-to-end.

        Args:
            context: Dict containing:
                - task: AgentTask or dict with task description
                - tools: Tools dict
                - history: Message history

        Returns:
            Result dict with success status, results, and plan
        """
        self.status = AgentStatus.THINKING
        task_data = context.get("task", {})
        tools = context.get("tools", {})
        history = context.get("history", [])

        # Convert dict to AgentTask if needed
        if isinstance(task_data, dict):
            task = AgentTask(
                id=task_data.get("id", ""),
                type=task_data.get("type", ""),
                description=task_data.get("description", ""),
                status=task_data.get("status", "pending"),
                steps=task_data.get("steps", []),
                current_step=task_data.get("current_step", 0),
                result=task_data.get("result"),
                error=task_data.get("error"),
            )
        else:
            task = task_data

        self._current_task = task

        try:
            # Think phase
            plan = await self.think({
                "task": task,
                "tools": tools,
                "history": history,
            })

            # Act phase
            self.status = AgentStatus.EXECUTING
            results = await self.act(plan)

            self.status = AgentStatus.IDLE
            return {"success": True, "results": results, "plan": plan}

        except Exception as e:
            self.status = AgentStatus.ERROR
            return {"success": False, "error": str(e)}
        finally:
            self._current_task = None

    def emit_event(self, event_type: str, data: Any) -> None:
        """Emit an event to the callback."""
        if self.event_callback:
            self.event_callback(event_type, data)