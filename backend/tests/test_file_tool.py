"""Tests for file tool."""
import pytest
from pathlib import Path
import tempfile
import os


class TestFileTool:
    """Test file operations tool."""

    def test_filetool_exists(self):
        """FileTool should be importable."""
        from coding_agent.tools.file_tool import FileTool
        assert FileTool is not None

    def test_filetool_has_read_method(self):
        """FileTool should have a read method."""
        from coding_agent.tools.file_tool import FileTool
        tool = FileTool()
        assert hasattr(tool, 'read')

    def test_filetool_has_write_method(self):
        """FileTool should have a write method."""
        from coding_agent.tools.file_tool import FileTool
        tool = FileTool()
        assert hasattr(tool, 'write')

    def test_filetool_read_returns_content(self, tmp_path):
        """FileTool.read should return file content."""
        from coding_agent.tools.file_tool import FileTool

        test_file = tmp_path / "test.txt"
        test_file.write_text("hello world")

        tool = FileTool()
        content = tool.read(str(test_file))
        assert content == "hello world"

    def test_filetool_read_nonexistent_raises(self, tmp_path):
        """FileTool.read should raise for nonexistent file."""
        from coding_agent.tools.file_tool import FileTool

        tool = FileTool()
        with pytest.raises(FileNotFoundError):
            tool.read(str(tmp_path / "nonexistent.txt"))

    def test_filetool_write_creates_file(self, tmp_path):
        """FileTool.write should create a file."""
        from coding_agent.tools.file_tool import FileTool

        tool = FileTool()
        file_path = tmp_path / "output.txt"

        result = tool.write(str(file_path), "test content")

        assert result is True
        assert file_path.read_text() == "test content"

    def test_filetool_write_overwrites_existing(self, tmp_path):
        """FileTool.write should overwrite existing file."""
        from coding_agent.tools.file_tool import FileTool

        test_file = tmp_path / "existing.txt"
        test_file.write_text("original")

        tool = FileTool()
        result = tool.write(str(test_file), "modified")

        assert result is True
        assert test_file.read_text() == "modified"

    def test_filetool_write_creates_parent_dirs(self, tmp_path):
        """FileTool.write should create parent directories."""
        from coding_agent.tools.file_tool import FileTool

        tool = FileTool()
        file_path = tmp_path / "nested" / "dirs" / "file.txt"

        result = tool.write(str(file_path), "content", create_dirs=True)

        assert result is True
        assert file_path.exists()
        assert file_path.read_text() == "content"

    def test_filetool_list_returns_files(self, tmp_path):
        """FileTool.list should return list of files."""
        from coding_agent.tools.file_tool import FileTool

        (tmp_path / "file1.txt").touch()
        (tmp_path / "file2.txt").touch()

        tool = FileTool()
        files = tool.list(str(tmp_path))

        assert len(files) == 2

    def test_filetool_list_respects_recursive(self, tmp_path):
        """FileTool.list should respect recursive flag."""
        from coding_agent.tools.file_tool import FileTool

        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "nested.txt").touch()

        tool = FileTool()
        files_flat = tool.list(str(tmp_path), recursive=False)
        files_recursive = tool.list(str(tmp_path), recursive=True)

        assert len(files_flat) == 0  # only dirs in top level
        assert len(files_recursive) == 1

    def test_filetool_search_finds_matches(self, tmp_path):
        """FileTool.search should find matching lines."""
        from coding_agent.tools.file_tool import FileTool

        test_file = tmp_path / "sample.txt"
        test_file.write_text("line1\nmatch here\nline3\n")

        tool = FileTool()
        matches = tool.search(str(tmp_path), "match")

        assert len(matches) == 1
        assert matches[0]["line_content"] == "match here"
        assert matches[0]["line_number"] == 2