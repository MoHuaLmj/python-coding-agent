"""gRPC Tool service implementation."""

import grpc

from coding_agent.grpc.generated import (
    tool_pb2,
    tool_pb2_grpc,
)
from coding_agent.tools.file_tool import FileTool
from coding_agent.tools.git_tool import GitTool
from coding_agent.tools.shell_tool import ShellTool


class ToolService(tool_pb2_grpc.ToolServiceServicer):
    """gRPC service for tool operations."""

    def __init__(self):
        self.file_tool = FileTool()
        self.git_tool = GitTool()
        self.shell_tool = ShellTool()

    def FileRead(
        self, request: tool_pb2.FileReadRequest, context: grpc.ServicerContext
    ) -> tool_pb2.FileReadResponse:
        """Read file contents."""
        try:
            content = self.file_tool.read(
                request.file_path,
                start_line=request.start_line or None,
                end_line=request.end_line or None,
            )
            return tool_pb2.FileReadResponse(
                success=True,
                content=content,
                file_info=tool_pb2.FileInfo(
                    path=request.file_path,
                    size=len(content),
                ),
            )
        except Exception as e:
            return tool_pb2.FileReadResponse(
                success=False,
                error=str(e),
            )

    def FileWrite(
        self, request: tool_pb2.FileWriteRequest, context: grpc.ServicerContext
    ) -> tool_pb2.FileWriteResponse:
        """Write file contents."""
        try:
            self.file_tool.write(
                request.file_path,
                request.content,
                create_dirs=request.create_dirs,
            )
            return tool_pb2.FileWriteResponse(success=True)
        except Exception as e:
            return tool_pb2.FileWriteResponse(success=False, error=str(e))

    def FileList(
        self, request: tool_pb2.FileListRequest, context: grpc.ServicerContext
    ) -> tool_pb2.FileListResponse:
        """List directory contents."""
        try:
            files = self.file_tool.list(
                request.directory,
                recursive=request.recursive,
                exclude_patterns=list(request.exclude_patterns) if request.exclude_patterns else None,
            )
            return tool_pb2.FileListResponse(
                files=[
                    tool_pb2.FileInfo(
                        path=f["path"],
                        size=f.get("size", 0),
                        modified_at=f.get("modified_at", ""),
                        created_at=f.get("created_at", ""),
                    )
                    for f in files
                ],
            )
        except Exception as e:
            return tool_pb2.FileListResponse(files=[])

    def FileSearch(
        self, request: tool_pb2.FileSearchRequest, context: grpc.ServicerContext
    ) -> tool_pb2.FileSearchResponse:
        """Search for files."""
        try:
            matches = self.file_tool.search(
                request.directory,
                request.pattern,
                case_sensitive=request.case_sensitive,
                regex=request.regex,
                file_types=list(request.file_types) if request.file_types else None,
            )
            return tool_pb2.FileSearchResponse(
                matches=[
                    tool_pb2.SearchMatch(
                        file_path=m["file_path"],
                        line_number=m["line_number"],
                        line_content=m["line_content"],
                    )
                    for m in matches
                ],
            )
        except Exception:
            return tool_pb2.FileSearchResponse(matches=[])

    def FileTree(
        self, request: tool_pb2.FileTreeRequest, context: grpc.ServicerContext
    ) -> tool_pb2.FileTreeResponse:
        """Get file tree."""
        try:
            tree = self.file_tool.tree(
                request.root_path,
                max_depth=request.max_depth or 10,
                exclude_patterns=list(request.exclude_patterns) if request.exclude_patterns else None,
            )
            return tool_pb2.FileTreeResponse(
                root=self._build_tree_node(tree),
            )
        except Exception as e:
            return tool_pb2.FileTreeResponse(
                root=tool_pb2.FileTreeNode(name="error", path=request.root_path, is_directory=False),
            )

    def _build_tree_node(self, node: dict) -> tool_pb2.FileTreeNode:
        """Build FileTreeNode from dict."""
        children = []
        if "children" in node:
            for child in node["children"]:
                children.append(self._build_tree_node(child))

        return tool_pb2.FileTreeNode(
            name=node.get("name", ""),
            path=node.get("path", ""),
            is_directory=node.get("is_directory", False),
            children=children,
        )

    def ShellExecute(
        self, request: tool_pb2.ShellExecuteRequest, context: grpc.ServicerContext
    ) -> tool_pb2.ShellExecuteResponse:
        """Execute shell command."""
        import asyncio
        try:
            # Run sync execution in thread pool
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(
                    self.shell_tool.execute,
                    request.command,
                    request.working_directory or None,
                    request.timeout_seconds or 30,
                )
                result = future.result()

            return tool_pb2.ShellExecuteResponse(
                success=result["exit_code"] == 0,
                exit_code=result["exit_code"],
                stdout=result["stdout"],
                stderr=result["stderr"],
                duration_ms=result.get("duration_ms", 0),
            )
        except Exception as e:
            return tool_pb2.ShellExecuteResponse(
                success=False,
                exit_code=-1,
                stderr=str(e),
                duration_ms=0,
            )

    def GitStatus(
        self, request: tool_pb2.GitStatusRequest, context: grpc.ServicerContext
    ) -> tool_pb2.GitStatusResponse:
        """Get git status."""
        try:
            status = self.git_tool.status(request.repo_path)
            return tool_pb2.GitStatusResponse(
                files=[
                    tool_pb2.GitFileStatus(
                        path=f["path"],
                        status=f["status"],
                        staged=f.get("staged", False),
                    )
                    for f in status.get("files", [])
                ],
                current_branch=status.get("branch", ""),
            )
        except Exception:
            return tool_pb2.GitStatusResponse(files=[], current_branch="")

    def GitLog(
        self, request: tool_pb2.GitLogRequest, context: grpc.ServicerContext
    ) -> tool_pb2.GitLogResponse:
        """Get git log."""
        try:
            log = self.git_tool.log(request.repo_path, request.max_count or 10)
            return tool_pb2.GitLogResponse(
                commits=[
                    tool_pb2.GitCommit(
                        hash=c["hash"],
                        message=c["message"],
                        author=c.get("author", ""),
                        email=c.get("email", ""),
                        date=c.get("date", ""),
                    )
                    for c in log
                ],
            )
        except Exception:
            return tool_pb2.GitLogResponse(commits=[])

    def GitDiff(
        self, request: tool_pb2.GitDiffRequest, context: grpc.ServicerContext
    ) -> tool_pb2.GitDiffResponse:
        """Get git diff."""
        try:
            diff = self.git_tool.diff(request.repo_path, request.target or "HEAD")
            return tool_pb2.GitDiffResponse(
                chunks=[
                    tool_pb2.DiffChunk(
                        file_path=d["file_path"],
                        lines=[
                            tool_pb2.DiffLine(
                                type=line["type"],
                                old_line=line.get("old_line", 0),
                                new_line=line.get("new_line", 0),
                                content=line["content"],
                            )
                            for line in d["lines"]
                        ],
                    )
                    for d in diff
                ],
            )
        except Exception:
            return tool_pb2.GitDiffResponse(chunks=[])

    def GitCommit(
        self, request: tool_pb2.GitCommitRequest, context: grpc.ServicerContext
    ) -> tool_pb2.GitCommitResponse:
        """Make git commit."""
        try:
            result = self.git_tool.commit(request.repo_path, request.message, amend=request.amend)
            return tool_pb2.GitCommitResponse(
                success=result.get("success", False),
                hash=result.get("hash", ""),
            )
        except Exception as e:
            return tool_pb2.GitCommitResponse(success=False, error=str(e))

    def TestRun(
        self, request: tool_pb2.TestRunRequest, context: grpc.ServicerContext
    ) -> tool_pb2.TestRunResponse:
        """Run tests."""
        # TODO: Implement test runner
        return tool_pb2.TestRunResponse(
            success=False,
            summary="Test runner not implemented",
        )