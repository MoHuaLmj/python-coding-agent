"""Tests for git tool."""
import pytest
import tempfile
import os


class TestGitTool:
    """Test git operations tool."""

    def test_gittool_exists(self):
        """GitTool should be importable."""
        from coding_agent.tools.git_tool import GitTool
        assert GitTool is not None

    def test_gittool_has_status_method(self):
        """GitTool should have a status method."""
        from coding_agent.tools.git_tool import GitTool
        tool = GitTool()
        assert hasattr(tool, 'status')

    def test_gittool_has_log_method(self):
        """GitTool should have a log method."""
        from coding_agent.tools.git_tool import GitTool
        tool = GitTool()
        assert hasattr(tool, 'log')

    def test_gittool_has_diff_method(self):
        """GitTool should have a diff method."""
        from coding_agent.tools.git_tool import GitTool
        tool = GitTool()
        assert hasattr(tool, 'diff')

    def test_gittool_has_commit_method(self):
        """GitTool should have a commit method."""
        from coding_agent.tools.git_tool import GitTool
        tool = GitTool()
        assert hasattr(tool, 'commit')

    def test_status_returns_dict(self):
        """GitTool.status should return a dict."""
        from coding_agent.tools.git_tool import GitTool

        tool = GitTool()
        result = tool.status("/nonexistent")

        # Should return error dict since not a git repo
        assert isinstance(result, dict)

    def test_log_returns_commits_list(self):
        """GitTool.log should return a list of commits."""
        from coding_agent.tools.git_tool import GitTool

        tool = GitTool()
        result = tool.log("/nonexistent", max_count=5)

        assert isinstance(result, dict)
        assert "commits" in result

    def test_diff_returns_chunks(self):
        """GitTool.diff should return diff chunks."""
        from coding_agent.tools.git_tool import GitTool

        tool = GitTool()
        result = tool.diff("/nonexistent", target="HEAD")

        assert isinstance(result, dict)
        assert "chunks" in result

    def test_commit_returns_result(self):
        """GitTool.commit should return result dict."""
        from coding_agent.tools.git_tool import GitTool

        tool = GitTool()
        result = tool.commit("/nonexistent", "test message")

        assert isinstance(result, dict)
        assert "success" in result

    def test_status_detects_non_repo(self):
        """GitTool.status should handle non-git directory."""
        import tempfile
        from coding_agent.tools.git_tool import GitTool

        with tempfile.TemporaryDirectory() as tmpdir:
            tool = GitTool()
            result = tool.status(tmpdir)

            # Non-git directory should return error
            assert "error" in result or result.get("current_branch") is None

    def test_log_with_nonexistent_repo(self):
        """GitTool.log should handle nonexistent repo."""
        from coding_agent.tools.git_tool import GitTool

        tool = GitTool()
        result = tool.log("/nonexistent/path", max_count=5)

        assert isinstance(result, dict)

    def test_diff_with_nonexistent_repo(self):
        """GitTool.diff should handle nonexistent repo."""
        from coding_agent.tools.git_tool import GitTool

        tool = GitTool()
        result = tool.diff("/nonexistent/path", target="HEAD")

        assert isinstance(result, dict)
        assert "chunks" in result