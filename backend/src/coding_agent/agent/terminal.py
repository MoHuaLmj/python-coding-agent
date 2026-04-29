"""Terminal agent - executes shell commands."""

import json
from typing import Any

from .base import AgentType, AgentStatus, BaseAgent


class TerminalAgent(BaseAgent):
    """Terminal agent that executes shell commands."""

    def __init__(self, agent_id: str, llm: Any, tools: dict[str, Any], event_callback=None):
        super().__init__(agent_id, AgentType.TERMINAL, llm, tools, event_callback)
        self.shell_tool = tools.get("shell_tool")
        self.git_tool = tools.get("git_tool")

    async def think(self, context: dict[str, Any]) -> dict[str, Any]:
        """Analyze task and plan command execution."""
        self.status = AgentStatus.THINKING
        task = context.get("task", {})
        description = task.get("description", "")

        messages = [
            {
                "role": "system",
                "content": """You are the Terminal agent. Your job is to:
1. Execute shell commands safely
2. Handle command output
3. Report results

Respond with a JSON plan:
{
  "commands": ["ls -la", "git status"],
  "working_directory": "/path/to/project",
  "description": "what to execute"
}
""",
            },
            {
                "role": "user",
                "content": f"Terminal task: {description}",
            },
        ]

        response = await self.llm.ainvoke(messages)
        content = response.content if hasattr(response, "content") else str(response)

        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            plan = json.loads(content)
            return plan
        except json.JSONDecodeError:
            return {
                "commands": [],
                "working_directory": None,
                "description": description,
            }

    async def act(self, plan: dict[str, Any]) -> list[Any]:
        """Execute commands and return results."""
        self.status = AgentStatus.EXECUTING
        results = []

        for command in plan.get("commands", []):
            if self.shell_tool:
                result = self.shell_tool.execute(
                    command,
                    working_directory=plan.get("working_directory"),
                )
                results.append({
                    "action": "execute",
                    "command": command,
                    "exit_code": result.get("exit_code", -1),
                    "stdout": result.get("stdout", ""),
                    "stderr": result.get("stderr", ""),
                })

        return results