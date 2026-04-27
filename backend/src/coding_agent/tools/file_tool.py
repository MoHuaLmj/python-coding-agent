"""File operations tool."""
from __future__ import annotations
from pathlib import Path
from typing import TypedDict, List


class SearchMatch(TypedDict):
    """Search result entry."""
    file_path: str
    line_number: int
    line_content: str
    column_start: int
    column_end: int


class FileTool:
    """Tool for file operations."""

    def read(self, file_path: str, start_line: int | None = None, end_line: int | None = None) -> str:
        """Read file content."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = path.read_text()

        if start_line is not None and end_line is not None:
            lines = content.splitlines()
            return "\n".join(lines[start_line - 1 : end_line])

        return content

    def write(self, file_path: str, content: str, create_dirs: bool = False) -> bool:
        """Write content to file."""
        path = Path(file_path)

        if create_dirs:
            path.parent.mkdir(parents=True, exist_ok=True)

        path.write_text(content)
        return True

    def list(self, directory: str, recursive: bool = False, exclude_patterns: List[str] | None = None) -> List[dict]:
        """List files in directory."""
        path = Path(directory)
        if not path.is_dir():
            raise NotADirectoryError(f"Not a directory: {directory}")

        exclude_patterns = exclude_patterns or []
        results: List[dict] = []

        if recursive:
            for item in path.rglob("*"):
                if item.is_file() and not self._is_excluded(item, exclude_patterns):
                    results.append(self._file_info(item))
        else:
            for item in path.iterdir():
                if item.is_file() and not self._is_excluded(item, exclude_patterns):
                    results.append(self._file_info(item))

        return results

    def search(self, directory: str, pattern: str, case_sensitive: bool = False, regex: bool = False) -> List[SearchMatch]:
        """Search for pattern in files."""
        import re

        path = Path(directory)
        matches: List[SearchMatch] = []

        if regex:
            compiled_pattern = re.compile(pattern, 0 if case_sensitive else re.IGNORECASE)
        else:
            search_text = pattern if case_sensitive else pattern.lower()

        for file_path in path.rglob("*"):
            if not file_path.is_file():
                continue

            try:
                for line_num, line in enumerate(file_path.read_text().splitlines(), 1):
                    search_line = line if case_sensitive else line.lower()

                    if regex:
                        if compiled_pattern.search(line):
                            matches.append(SearchMatch(
                                file_path=str(file_path),
                                line_number=line_num,
                                line_content=line,
                                column_start=0,
                                column_end=len(line),
                            ))
                    else:
                        if search_text in search_line:
                            matches.append(SearchMatch(
                                file_path=str(file_path),
                                line_number=line_num,
                                line_content=line,
                                column_start=0,
                                column_end=len(line),
                            ))
            except (UnicodeDecodeError, PermissionError):
                continue

        return matches

    def tree(self, root_path: str, max_depth: int = 10, exclude_patterns: List[str] | None = None) -> dict:
        """Get directory tree structure."""
        path = Path(root_path)
        exclude_patterns = exclude_patterns or []

        def build_tree(current_path: Path, depth: int) -> dict:
            if depth > max_depth:
                return {"name": current_path.name, "path": str(current_path), "is_directory": True, "children": []}

            children: List[dict] = []
            try:
                for item in sorted(current_path.iterdir()):
                    if self._is_excluded(item, exclude_patterns):
                        continue

                    if item.is_dir():
                        children.append(build_tree(item, depth + 1))
                    else:
                        children.append({
                            "name": item.name,
                            "path": str(item),
                            "is_directory": False,
                            "children": [],
                        })
            except PermissionError:
                pass

            return {
                "name": current_path.name,
                "path": str(current_path),
                "is_directory": True,
                "children": children,
            }

        return build_tree(path, 0)

    def _file_info(self, path: Path) -> dict:
        """Get file info dict."""
        stat = path.stat()
        return {
            "path": str(path),
            "size": stat.st_size,
            "modified_at": str(stat.st_mtime),
            "created_at": str(stat.st_ctime),
            "mime_type": "text/plain",  # simplified
        }

    def _is_excluded(self, path: Path, patterns: List[str]) -> bool:
        """Check if path matches any exclude pattern."""
        import fnmatch

        name = path.name
        for pattern in patterns:
            if fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(str(path), pattern):
                return True
        return False