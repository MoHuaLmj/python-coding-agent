"""Tests for base agent."""
import pytest
from unittest.mock import AsyncMock, MagicMock


class TestBaseAgent:
    """Test base agent interface."""

    def test_base_agent_exists(self):
        """BaseAgent should be importable."""
        from coding_agent.agent.base import BaseAgent
        assert BaseAgent is not None

    def test_base_agent_is_abstract(self):
        """BaseAgent should be abstract class."""
        from coding_agent.agent.base import BaseAgent
        # Should not be able to instantiate directly
        with pytest.raises(TypeError):
            BaseAgent()

    def test_agent_has_think_method(self):
        """Agent should have think method."""
        from coding_agent.agent.base import BaseAgent, AgentType

        class DummyAgent(BaseAgent):
            async def think(self, context):
                return {}
            async def act(self, plan):
                return []

        agent = DummyAgent(
            agent_id="test",
            agent_type=AgentType.CODER,
            llm=MagicMock(),
            tools={},
        )
        assert hasattr(agent, 'think')

    def test_agent_has_act_method(self):
        """Agent should have act method."""
        from coding_agent.agent.base import BaseAgent, AgentType

        class DummyAgent(BaseAgent):
            async def think(self, context):
                return {}
            async def act(self, plan):
                return []

        agent = DummyAgent(
            agent_id="test",
            agent_type=AgentType.CODER,
            llm=MagicMock(),
            tools={},
        )
        assert hasattr(agent, 'act')

    def test_agent_has_execute_method(self):
        """Agent should have execute method."""
        from coding_agent.agent.base import BaseAgent, AgentType

        class DummyAgent(BaseAgent):
            async def think(self, context):
                return {"steps": []}
            async def act(self, plan):
                return []

        agent = DummyAgent(
            agent_id="test",
            agent_type=AgentType.CODER,
            llm=MagicMock(),
            tools={},
        )
        assert hasattr(agent, 'execute')

    @pytest.mark.asyncio
    async def test_agent_execute_returns_result(self):
        """Agent.execute should return result dict."""
        from coding_agent.agent.base import BaseAgent, AgentType, AgentTask

        class DummyAgent(BaseAgent):
            async def think(self, context):
                return {"success": True}
            async def act(self, plan):
                return ["result"]

        agent = DummyAgent(
            agent_id="test",
            agent_type=AgentType.CODER,
            llm=MagicMock(),
            tools={},
        )

        task = AgentTask(id="1", type="test", description="test task")
        result = await agent.execute(task)

        assert "success" in result

    def test_agent_status_enum_exists(self):
        """AgentStatus enum should exist."""
        from coding_agent.agent.base import AgentStatus
        assert AgentStatus.IDLE is not None
        assert AgentStatus.THINKING is not None
        assert AgentStatus.EXECUTING is not None

    def test_agent_type_enum_exists(self):
        """AgentType enum should exist."""
        from coding_agent.agent.base import AgentType
        assert AgentType.COMMANDER is not None
        assert AgentType.CODER is not None
        assert AgentType.REVIEWER is not None