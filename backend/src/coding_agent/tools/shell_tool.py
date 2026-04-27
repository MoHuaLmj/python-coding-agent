"""Shell command execution tool."""
from __future__ import annotations
import subprocess
import asyncio
import os
from pathlib import Path
from typing import Dict, Any, Optional


class ShellTool:
    """Tool for executing shell commands."""

    def __init__(self, allowed_directory: Optional[str] = None):
        """Initialize ShellTool with optional directory restriction.

        Args:
            allowed_directory: If set, commands can only run within this directory.
                             This prevents path traversal attacks.
        """
        self.allowed_directory = allowed_directory

    def _validate_directory(self, directory: Optional[str]) -> Optional[str]:
        """Validate that command stays within allowed directory."""
        if self.allowed_directory is None:
            return directory

        if directory is None:
            return self.allowed_directory

        # Resolve both paths
        allowed = Path(self.allowed_directory).resolve()
        target = Path(directory).resolve()

        # Check if target is within allowed directory
        try:
            target.relative_to(allowed)
            return directory
        except ValueError:
            # Path traversal attempt detected
            return self.allowed_directory

    def execute(
        self,
        command: str,
        working_directory: Optional[str] = None,
        timeout_seconds: int = 30,
        env: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Execute a shell command synchronously."""
        try:
            # Validate working directory
            cwd = self._validate_directory(working_directory)

            kwargs: Dict[str, Any] = {
                "shell": True,
                "capture_output": True,
                "text": True,
                "timeout": timeout_seconds,
                "cwd": cwd,
            }

            if env:
                full_env = {**os.environ, **env}
                kwargs["env"] = full_env

            result = subprocess.run(command, **kwargs)

            return {
                "success": result.returncode == 0,
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "duration_ms": 0,
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": f"Command timed out after {timeout_seconds} seconds",
                "duration_ms": timeout_seconds * 1000,
                "error": "timeout",
            }
        except Exception as e:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "duration_ms": 0,
                "error": str(e),
            }

    async def aexecute(
        self,
        command: str,
        working_directory: Optional[str] = None,
        timeout_seconds: int = 30,
        env: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Execute a shell command asynchronously."""
        try:
            # Validate working directory
            cwd = self._validate_directory(working_directory)

            kwargs: Dict[str, Any] = {
                "shell": True,
                "cwd": cwd,
            }

            if env:
                full_env = {**os.environ, **env}
                kwargs["env"] = full_env

            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                **kwargs,
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=timeout_seconds,
                )
            except asyncio.TimeoutError:
                proc.kill()
                await proc.wait()
                return {
                    "success": False,
                    "exit_code": -1,
                    "stdout": "",
                    "stderr": f"Command timed out after {timeout_seconds} seconds",
                    "duration_ms": timeout_seconds * 1000,
                    "error": "timeout",
                }

            return {
                "success": proc.returncode == 0,
                "exit_code": proc.returncode or 0,
                "stdout": stdout.decode() if stdout else "",
                "stderr": stderr.decode() if stderr else "",
                "duration_ms": 0,
            }

        except Exception as e:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "duration_ms": 0,
                "error": str(e),
            }