"""File-based storage for session persistence."""

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class FileStore:
    """File-based storage for sessions and projects."""

    def __init__(self, base_path: Optional[str] = None):
        if base_path is None:
            base_path = os.path.expanduser("~/.coding-agent")
        self.base_path = Path(base_path)
        self.sessions_dir = self.base_path / "sessions"
        self.projects_dir = self.base_path / "projects"

    def _ensure_dirs(self) -> None:
        """Ensure storage directories exist."""
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def _get_session_path(self, session_id: str) -> Path:
        """Get path for session file."""
        return self.sessions_dir / f"{session_id}.json"

    def save_session(self, session: Dict[str, Any]) -> bool:
        """Save session to disk."""
        try:
            self._ensure_dirs()
            session_path = self._get_session_path(session["id"])

            # Add metadata
            session["saved_at"] = datetime.utcnow().isoformat()

            with open(session_path, "w", encoding="utf-8") as f:
                json.dump(session, f, indent=2, ensure_ascii=False)

            return True
        except Exception as e:
            print(f"Failed to save session: {e}")
            return False

    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load session from disk."""
        try:
            session_path = self._get_session_path(session_id)
            if not session_path.exists():
                return None

            with open(session_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Failed to load session: {e}")
            return None

    def list_sessions(self, project_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all sessions on disk."""
        try:
            self._ensure_dirs()
            sessions = []

            for session_file in self.sessions_dir.glob("*.json"):
                try:
                    with open(session_file, "r", encoding="utf-8") as f:
                        session = json.load(f)
                        if project_path is None or session.get("project_path") == project_path:
                            sessions.append(session)
                except Exception:
                    continue

            # Sort by updated_at descending
            sessions.sort(key=lambda s: s.get("updated_at", ""), reverse=True)
            return sessions
        except Exception:
            return []

    def delete_session(self, session_id: str) -> bool:
        """Delete session from disk."""
        try:
            session_path = self._get_session_path(session_id)
            if session_path.exists():
                session_path.unlink()
            return True
        except Exception:
            return False

    def save_project(self, project_path: str, metadata: Dict[str, Any]) -> bool:
        """Save project metadata."""
        try:
            self._ensure_dirs()
            project_id = Path(project_path).name
            project_file = self.projects_dir / f"{project_id}.json"

            metadata["path"] = project_path
            metadata["saved_at"] = datetime.utcnow().isoformat()

            with open(project_file, "w", encoding="utf-8") as f:
                json.dump(metadata, f, indent=2)

            return True
        except Exception:
            return False

    def load_project(self, project_path: str) -> Optional[Dict[str, Any]]:
        """Load project metadata."""
        try:
            project_id = Path(project_path).name
            project_file = self.projects_dir / f"{project_id}.json"

            if not project_file.exists():
                return None

            with open(project_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def list_projects(self) -> List[Dict[str, Any]]:
        """List all projects."""
        try:
            self._ensure_dirs()
            projects = []

            for project_file in self.projects_dir.glob("*.json"):
                try:
                    with open(project_file, "r", encoding="utf-8") as f:
                        projects.append(json.load(f))
                except Exception:
                    continue

            return projects
        except Exception:
            return []

    def cleanup_old_sessions(self, keep_count: int = 50) -> int:
        """Remove old sessions, keeping only the most recent."""
        sessions = self.list_sessions()
        if len(sessions) <= keep_count:
            return 0

        deleted = 0
        for session in sessions[keep_count:]:
            if self.delete_session(session["id"]):
                deleted += 1

        return deleted

    def get_storage_size(self) -> Dict[str, int]:
        """Get storage size information."""
        total_size = 0
        file_count = 0

        for path in [self.sessions_dir, self.projects_dir]:
            if path.exists():
                for file in path.rglob("*"):
                    if file.is_file():
                        total_size += file.stat().st_size
                        file_count += 1

        return {
            "total_bytes": total_size,
            "file_count": file_count,
        }