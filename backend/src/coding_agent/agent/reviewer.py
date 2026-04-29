"""Reviewer agent - reviews code and provides feedback."""

import json
from typing import Any

from .base import AgentType, AgentStatus, BaseAgent


class ReviewerAgent(BaseAgent):
    """Reviewer agent that reviews code and provides feedback."""

    def __init__(self, agent_id: str, llm: Any, tools: dict[str, Any], event_callback=None):
        super().__init__(agent_id, AgentType.REVIEWER, llm, tools, event_callback)
        self.file_tool = tools.get("file_tool")
        self.git_tool = tools.get("git_tool")

    async def think(self, context: dict[str, Any]) -> dict[str, Any]:
        """Analyze code and plan review."""
        self.status = AgentStatus.THINKING
        task = context.get("task", {})
        description = task.get("description", "")

        messages = [
            {
                "role": "system",
                "content": """You are the Reviewer agent. Your job is to:
1. Review code for bugs, style, and best practices
2. Check test coverage
3. Verify code quality
4. Provide actionable feedback

Respond with a JSON plan:
{
  "files_to_review": ["path1", "path2"],
  "focus_areas": ["correctness", "style", "performance"],
  "description": "what to review"
}
""",
            },
            {
                "role": "user",
                "content": f"Review task: {description}",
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
                "files_to_review": [],
                "focus_areas": ["correctness", "style"],
                "description": description,
            }

    async def act(self, plan: dict[str, Any]) -> list[Any]:
        """Execute review by reading files and analyzing."""
        self.status = AgentStatus.EXECUTING
        results = []

        for file_path in plan.get("files_to_review", []):
            if self.file_tool:
                content = self.file_tool.read(file_path)
                results.append({
                    "action": "review",
                    "path": file_path,
                    "content_length": len(content),
                })

        return results