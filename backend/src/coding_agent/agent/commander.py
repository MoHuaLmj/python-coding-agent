"""Commander agent - coordinates sub-agents."""

import json
from typing import Any, Dict, List, Optional

from .base import AgentType, AgentStatus, BaseAgent
from .coder import CoderAgent
from .reviewer import ReviewerAgent
from .terminal import TerminalAgent


class CommanderAgent(BaseAgent):
    """Commander agent that delegates tasks to sub-agents."""

    def __init__(self, agent_id: str, llm: Any, tools: dict[str, Any], event_callback=None):
        super().__init__(agent_id, AgentType.COMMANDER, llm, tools, event_callback)
        self._sub_agents: Dict[str, BaseAgent] = {}
        self._initialize_sub_agents(llm, tools)

    def _initialize_sub_agents(self, llm: Any, tools: dict[str, Any]):
        """Initialize sub-agents with shared tools."""
        self._sub_agents = {
            "coder": CoderAgent("coder", llm, tools, self._emit_sub_agent_event("coder")),
            "reviewer": ReviewerAgent("reviewer", llm, tools, self._emit_sub_agent_event("reviewer")),
            "terminal": TerminalAgent("terminal", llm, tools, self._emit_sub_agent_event("terminal")),
        }

    def _emit_sub_agent_event(self, agent_type: str):
        """Create event callback for sub-agent events."""
        def callback(event_type: str, data: Any):
            self.emit_event(f"{agent_type}:{event_type}", data)
        return callback

    async def think(self, context: dict[str, Any]) -> dict[str, Any]:
        """Analyze task and create execution plan."""
        self.status = AgentStatus.THINKING
        task = context.get("task", {})
        history = context.get("history", [])

        # Build prompt for planning
        messages = [
            {
                "role": "system",
                "content": """You are the Commander agent. Your job is to:
1. Understand the user's request
2. Break it down into subtasks
3. Decide which sub-agents to use (coder, reviewer, terminal)
4. Create a plan for execution

Always respond with a JSON plan in this format:
{
  "action": "delegate" | "confirm" | "complete",
  "agents": ["coder", "reviewer", "terminal"],
  "task_type": "code" | "review" | "shell",
  "description": "what to do",
  "needs_confirmation": true/false
}
""",
            },
            {
                "role": "user",
                "content": f"Task: {task.get('description', 'No description')}\nHistory: {history[-5:] if history else 'No history'}",
            },
        ]

        # Get LLM response
        response = await self.llm.ainvoke(messages)
        content = response.content if hasattr(response, "content") else str(response)

        # Parse the plan
        plan = self._parse_json_response(content)
        if plan:
            plan["description"] = task.get("description", plan.get("description", ""))
            return plan

        # Fallback to simple delegation
        return {
            "action": "delegate",
            "agents": ["coder"],
            "task_type": "code",
            "description": task.get("description", ""),
            "needs_confirmation": False,
        }

    def _parse_json_response(self, content: str) -> Optional[dict[str, Any]]:
        """Parse JSON from LLM response."""
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            else:
                start = content.find("{")
                end = content.rfind("}") + 1
                if start >= 0 and end > start:
                    content = content[start:end]
            return json.loads(content)
        except json.JSONDecodeError:
            return None

    async def act(self, plan: dict[str, Any]) -> list[Any]:
        """Execute plan by delegating to sub-agents."""
        self.status = AgentStatus.EXECUTING
        results = []
        agents = plan.get("agents", ["coder"])

        for agent_type in agents:
            if agent_type in self._sub_agents:
                # Emit event for sub-agent execution
                self.emit_event("delegate", {
                    "to": agent_type,
                    "description": plan.get("description", ""),
                })

                # Execute sub-agent
                agent = self._sub_agents[agent_type]
                task_context = {
                    "task": {
                        "description": plan.get("description", ""),
                        "type": plan.get("task_type", agent_type),
                    },
                    "tools": self.tools,
                    "history": [],
                }

                try:
                    sub_result = await agent.execute(task_context)
                    results.append({
                        "agent": agent_type,
                        "status": "completed",
                        "result": sub_result,
                    })
                except Exception as e:
                    results.append({
                        "agent": agent_type,
                        "status": "failed",
                        "error": str(e),
                    })
            else:
                results.append({
                    "agent": agent_type,
                    "status": "skipped",
                    "reason": "Agent not available",
                })

        return results

    async def delegate(self, agent_type: str, task: dict[str, Any]) -> dict[str, Any]:
        """Delegate a task to a specific sub-agent."""
        if agent_type not in self._sub_agents:
            return {
                "agent": agent_type,
                "task_id": task.get("id", ""),
                "status": "error",
                "error": f"Unknown agent type: {agent_type}",
            }

        agent = self._sub_agents[agent_type]
        task_context = {
            "task": task,
            "tools": self.tools,
            "history": [],
        }

        try:
            result = await agent.execute(task_context)
            return {
                "agent": agent_type,
                "task_id": task.get("id", ""),
                "status": "completed",
                "result": result,
            }
        except Exception as e:
            return {
                "agent": agent_type,
                "task_id": task.get("id", ""),
                "status": "failed",
                "error": str(e),
            }

    async def aggregate_results(self, results: List[dict[str, Any]]) -> dict[str, Any]:
        """Aggregate results from multiple sub-agents."""
        success_count = sum(1 for r in results if r.get("status") == "completed")
        failed_count = sum(1 for r in results if r.get("status") == "failed")

        # Build summary based on agent outputs
        summaries = []
        for result in results:
            agent = result.get("agent", "unknown")
            status = result.get("status", "unknown")
            summaries.append(f"{agent}: {status}")

        return {
            "success": failed_count == 0,
            "summary": f"Aggregated {len(results)} results: {success_count} succeeded, {failed_count} failed",
            "details": {
                "total": len(results),
                "succeeded": success_count,
                "failed": failed_count,
                "results": results,
            },
            "summaries": summaries,
        }

    def get_sub_agent(self, agent_type: str) -> Optional[BaseAgent]:
        """Get a sub-agent by type."""
        return self._sub_agents.get(agent_type)

    def list_sub_agents(self) -> List[str]:
        """List all available sub-agents."""
        return list(self._sub_agents.keys())