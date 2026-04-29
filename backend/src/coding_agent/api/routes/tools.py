"""API routes for tools."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from coding_agent.tools.file_tool import FileTool
from coding_agent.tools.git_tool import GitTool
from coding_agent.tools.shell_tool import ShellTool

router = APIRouter()

file_tool = FileTool()
git_tool = GitTool()
shell_tool = ShellTool()


class FileReadRequest(BaseModel):
    file_path: str
    start_line: int | None = None
    end_line: int | None = None


class FileWriteRequest(BaseModel):
    file_path: str
    content: str
    create_dirs: bool = False


class FileSearchRequest(BaseModel):
    directory: str
    pattern: str
    case_sensitive: bool = False
    regex: bool = False
    file_types: list[str] | None = None


class ShellExecuteRequest(BaseModel):
    command: str
    working_directory: str | None = None
    timeout_seconds: int = 30


class GitStatusRequest(BaseModel):
    repo_path: str


class GitCommitRequest(BaseModel):
    repo_path: str
    message: str
    amend: bool = False


@router.post("/file/read")
async def file_read(request: FileReadRequest):
    """Read file contents."""
    try:
        content = file_tool.read(
            request.file_path,
            start_line=request.start_line,
            end_line=request.end_line,
        )
        return {"success": True, "content": content}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/file/write")
async def file_write(request: FileWriteRequest):
    """Write file contents."""
    try:
        file_tool.write(request.file_path, request.content, create_dirs=request.create_dirs)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/file/list")
async def file_list(directory: str, recursive: bool = False):
    """List directory contents."""
    try:
        files = file_tool.list(directory, recursive=recursive)
        return {"success": True, "files": files}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/file/search")
async def file_search(request: FileSearchRequest):
    """Search for files."""
    try:
        matches = file_tool.search(
            request.directory,
            request.pattern,
            case_sensitive=request.case_sensitive,
            regex=request.regex,
            file_types=request.file_types,
        )
        return {"success": True, "matches": matches}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/file/tree")
async def file_tree(root_path: str, max_depth: int = 10):
    """Get file tree."""
    try:
        tree = file_tool.tree(root_path, max_depth=max_depth)
        return {"success": True, "tree": tree}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/shell/execute")
async def shell_execute(request: ShellExecuteRequest):
    """Execute shell command."""
    try:
        result = shell_tool.execute(
            request.command,
            request.working_directory,
            request.timeout_seconds,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/git/status")
async def git_status(request: GitStatusRequest):
    """Get git status."""
    try:
        status = git_tool.status(request.repo_path)
        return {"success": True, **status}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/git/log")
async def git_log(request: GitStatusRequest):
    """Get git log."""
    try:
        log = git_tool.log(request.repo_path, max_count=50)
        return {"success": True, "commits": log}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/git/diff")
async def git_diff(request: GitStatusRequest):
    """Get git diff."""
    try:
        diff = git_tool.diff(request.repo_path)
        return {"success": True, "diff": diff}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/git/commit")
async def git_commit(request: GitCommitRequest):
    """Make git commit."""
    try:
        result = git_tool.commit(request.repo_path, request.message, amend=request.amend)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))