"""Coder agent - writes and modifies code."""

import json
from typing import Any

from .base import AgentType, AgentStatus, BaseAgent


class CoderAgent(BaseAgent):
    """Coder agent that writes and modifies code."""

    def __init__(self, agent_id: str, llm: Any, tools: dict[str, Any], event_callback=None):
        super().__init__(agent_id, AgentType.CODER, llm, tools, event_callback)
        self.file_tool = tools.get("file_tool")
        self.shell_tool = tools.get("shell_tool")

    async def think(self, context: dict[str, Any]) -> dict[str, Any]:
        """Analyze task and plan code changes."""
        self.status = AgentStatus.THINKING
        task = context.get("task", {})
        description = task.get("description", "")

        # Build prompt for coding
        messages = [
            {
                "role": "system",
                "content": """You are the Coder agent. Your job is to:
1. Understand the coding task
2. Plan the file changes needed
3. Execute changes using file tools
4. Verify changes with tests

Always respond with a JSON plan in this format:
{
  "files_to_read": ["path1", "path2"],
  "files_to_write": [{"path": "path", "content": "..."}],
  "commands_to_run": ["pytest tests/"],
  "description": "what this code does"
}
""",
            },
            {
                "role": "user",
                "content": f"Coding task: {description}",
            },
        ]

        # Get LLM response
        response = await self.llm.ainvoke(messages)
        content = response.content if hasattr(response, "content") else str(response)

        # Parse the plan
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

            plan = json.loads(content)
            return plan
        except json.JSONDecodeError:
            return {
                "files_to_read": [],
                "files_to_write": [],
                "commands_to_run": [],
                "description": description,
            }

    async def act(self, plan: dict[str, Any]) -> list[Any]:
        """Execute plan by reading/writing files and running commands."""
        self.status = AgentStatus.EXECUTING
        results = []

        # Read files if needed
        for file_path in plan.get("files_to_read", []):
            if self.file_tool:
                content = self.file_tool.read(file_path)
                results.append({"action": "read", "path": file_path, "content": content})

        # Write files
        for file_info in plan.get("files_to_write", []):
            if self.file_tool:
                self.file_tool.write(file_info["path"], file_info["content"])
                results.append({"action": "write", "path": file_info["path"]})

        # Run commands
        for command in plan.get("commands_to_run", []):
            if self.shell_tool:
                result = self.shell_tool.execute(command)
                results.append({"action": "command", "command": command, "result": result})

        return results