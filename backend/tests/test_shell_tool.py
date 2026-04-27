"""Tests for shell tool."""
import pytest
from unittest.mock import AsyncMock, patch


class TestShellTool:
    """Test shell command execution tool."""

    def test_shelltool_exists(self):
        """ShellTool should be importable."""
        from coding_agent.tools.shell_tool import ShellTool
        assert ShellTool is not None

    def test_shelltool_has_execute_method(self):
        """ShellTool should have an execute method."""
        from coding_agent.tools.shell_tool import ShellTool
        tool = ShellTool()
        assert hasattr(tool, 'execute')

    def test_execute_returns_result_dict(self):
        """ShellTool.execute should return a dict with success, stdout, stderr."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = tool.execute("echo hello")

        assert isinstance(result, dict)
        assert "success" in result
        assert "stdout" in result
        assert "stderr" in result
        assert "exit_code" in result

    def test_execute_simple_command(self):
        """ShellTool.execute should execute a simple command."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = tool.execute("echo hello")

        assert result["success"] is True
        assert result["stdout"].strip() == "hello"
        assert result["exit_code"] == 0

    def test_execute_command_with_error(self):
        """ShellTool.execute should handle command errors."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = tool.execute("ls /nonexistent_directory_12345")

        assert result["success"] is False
        assert result["exit_code"] != 0

    def test_execute_with_working_directory(self):
        """ShellTool.execute should respect working_directory param."""
        import tempfile
        from coding_agent.tools.shell_tool import ShellTool

        with tempfile.TemporaryDirectory() as tmpdir:
            tool = ShellTool()
            result = tool.execute("pwd", working_directory=tmpdir)

            assert result["success"] is True
            assert tmpdir in result["stdout"]

    def test_execute_with_timeout(self):
        """ShellTool.execute should respect timeout param."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = tool.execute("sleep 10", timeout_seconds=1)

        assert result["success"] is False
        assert "timeout" in result.get("error", "").lower()

    def test_execute_with_env_vars(self):
        """ShellTool.execute should pass environment variables."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = tool.execute("echo $TEST_VAR", env={"TEST_VAR": "hello"})

        assert result["success"] is True
        assert "hello" in result["stdout"]

    @pytest.mark.asyncio
    async def test_async_execute(self):
        """ShellTool should have async execute method."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = await tool.aexecute("echo async hello")

        assert result["success"] is True
        assert "async hello" in result["stdout"]

    def test_execute_captures_stderr(self):
        """ShellTool.execute should capture stderr separately."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = tool.execute("echo error >&2")

        assert result["success"] is True
        assert "error" in result["stderr"]

    def test_execute_multiple_commands(self):
        """ShellTool.execute should handle multiple commands with semicolon."""
        from coding_agent.tools.shell_tool import ShellTool

        tool = ShellTool()
        result = tool.execute("echo one; echo two")

        assert result["success"] is True
        assert "one" in result["stdout"]
        assert "two" in result["stdout"]