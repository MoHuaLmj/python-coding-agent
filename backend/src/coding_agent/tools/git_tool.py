"""Git operations tool."""
from __future__ import annotations
import subprocess
from typing import Dict, Any, List


class GitTool:
    """Tool for git operations."""

    def status(self, repo_path: str) -> Dict[str, Any]:
        """Get git status for repository."""
        try:
            result = subprocess.run(
                ["git", "-C", repo_path, "status", "--porcelain"],
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode != 0:
                return {
                    "error": f"Git error: {result.stderr}",
                    "files": [],
                    "current_branch": None,
                }

            # Parse status output
            files = []
            for line in result.stdout.strip().split("\n"):
                if line:
                    staged = line[0] not in (" ", "?")
                    status_char = line[0]
                    path = line[1:].strip()
                    files.append({
                        "path": path,
                        "status": self._status_to_name(status_char),
                        "staged": staged,
                    })

            # Get branch name
            branch_result = subprocess.run(
                ["git", "-C", repo_path, "rev-parse", "--abbrev-ref", "HEAD"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            current_branch = branch_result.stdout.strip() if branch_result.returncode == 0 else None

            return {
                "files": files,
                "current_branch": current_branch,
                "ahead": 0,
                "behind": 0,
            }

        except Exception as e:
            return {
                "error": str(e),
                "files": [],
                "current_branch": None,
            }

    def log(self, repo_path: str, max_count: int = 10, branch: str | None = None) -> Dict[str, Any]:
        """Get git log entries."""
        try:
            cmd = ["git", "-C", repo_path, "log", f"-{max_count}", "--pretty=format:%H|%s|%an|%ae|%ai"]
            if branch:
                cmd.append(branch)

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode != 0:
                return {"error": f"Git error: {result.stderr}", "commits": []}

            commits: List[Dict[str, str]] = []
            for line in result.stdout.strip().split("\n"):
                if line and "|" in line:
                    parts = line.split("|")
                    if len(parts) >= 5:
                        commits.append({
                            "hash": parts[0],
                            "message": parts[1],
                            "author": parts[2],
                            "email": parts[3],
                            "date": parts[4],
                        })

            return {"commits": commits}

        except Exception as e:
            return {"error": str(e), "commits": []}

    def diff(self, repo_path: str, target: str = "HEAD", staged: bool = False) -> Dict[str, Any]:
        """Get git diff for repository."""
        try:
            cmd = ["git", "-C", repo_path, "diff"]
            if staged:
                cmd.append("--staged")
            if target and target != "HEAD":
                cmd.append(target)

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode != 0:
                return {"error": f"Git error: {result.stderr}", "chunks": []}

            # Simple parsing - split by file headers
            chunks = []
            current_chunk = None

            for line in result.stdout.split("\n"):
                if line.startswith("diff --git"):
                    if current_chunk:
                        chunks.append(current_chunk)
                    current_chunk = {"file_path": "", "lines": []}
                elif line.startswith("+++"):
                    if current_chunk:
                        current_chunk["file_path"] = line[4:].replace("b/", "")
                elif current_chunk is not None and line.startswith("@@"):
                    current_chunk["lines"].append({
                        "type": "context",
                        "content": line,
                    })

            if current_chunk:
                chunks.append(current_chunk)

            return {"chunks": chunks}

        except Exception as e:
            return {"error": str(e), "chunks": []}

    def commit(self, repo_path: str, message: str, amend: bool = False) -> Dict[str, Any]:
        """Create a git commit."""
        try:
            cmd = ["git", "-C", repo_path, "commit"]
            if amend:
                cmd.append("--amend")
            cmd.extend(["-m", message])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode != 0:
                return {
                    "success": False,
                    "error": result.stderr,
                    "hash": None,
                }

            # Get commit hash
            hash_result = subprocess.run(
                ["git", "-C", repo_path, "rev-parse", "HEAD"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            commit_hash = hash_result.stdout.strip() if hash_result.returncode == 0 else None

            return {
                "success": True,
                "hash": commit_hash,
                "error": None,
            }

        except Exception as e:
            return {
                "success": False,
                "hash": None,
                "error": str(e),
            }

    def branch(
        self,
        repo_path: str,
        name: str | None = None,
        start_point: str | None = None,
        create: bool = False,
        delete: bool = False,
    ) -> Dict[str, Any]:
        """Manage git branches."""
        try:
            cmd = ["git", "-C", repo_path, "branch"]

            if delete:
                cmd.append("-d")
                cmd.append(name)
            elif create and name:
                cmd.append(name)
                if start_point:
                    cmd.append(start_point)
            else:
                cmd.append("-a")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode != 0:
                return {"success": False, "error": result.stderr, "branches": []}

            branches = [
                b.strip().replace("* ", "")
                for b in result.stdout.strip().split("\n")
                if b.strip()
            ]

            return {
                "success": True,
                "branches": branches,
                "error": None,
            }

        except Exception as e:
            return {"success": False, "branches": [], "error": str(e)}

    def checkout(self, repo_path: str, target: str, create_branch: bool = False) -> Dict[str, Any]:
        """Checkout a branch or commit."""
        try:
            cmd = ["git", "-C", repo_path, "checkout"]

            if create_branch:
                cmd.extend(["-b", target])
            else:
                cmd.append(target)

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )

            return {
                "success": result.returncode == 0,
                "error": result.stderr if result.returncode != 0 else None,
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def merge(self, repo_path: str, branch: str) -> Dict[str, Any]:
        """Merge a branch."""
        try:
            result = subprocess.run(
                ["git", "-C", repo_path, "merge", branch],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode != 0:
                return {
                    "success": False,
                    "conflict": "CONFLICT" in result.stdout,
                    "conflicting_files": [],
                    "error": result.stderr,
                }

            return {
                "success": True,
                "conflict": False,
                "conflicting_files": [],
                "error": None,
            }

        except Exception as e:
            return {"success": False, "conflict": False, "conflicting_files": [], "error": str(e)}

    def _status_to_name(self, status_char: str) -> str:
        """Convert git status character to name."""
        mapping = {
            "M": "modified",
            "A": "added",
            "D": "deleted",
            "R": "renamed",
            "C": "copied",
            "U": "unmerged",
            "?": "untracked",
        }
        return mapping.get(status_char, "unknown")