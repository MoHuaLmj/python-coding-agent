"""Session persistence utilities."""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import os


class SessionPersistence:
    """Handle session serialization and deserialization."""

    @staticmethod
    def serialize_message(message: Dict[str, Any]) -> Dict[str, Any]:
        """Serialize a message for storage."""
        return {
            "id": message.get("id", ""),
            "role": message.get("role", ""),
            "content": message.get("content", ""),
            "timestamp": message.get("timestamp", 0),
            "metadata": message.get("metadata", {}),
        }

    @staticmethod
    def deserialize_message(data: Dict[str, Any]) -> Dict[str, Any]:
        """Deserialize a message from storage."""
        return {
            "id": data.get("id", ""),
            "role": data.get("role", ""),
            "content": data.get("content", ""),
            "timestamp": data.get("timestamp", 0),
            "metadata": data.get("metadata", {}),
        }

    @staticmethod
    def serialize_task(task: Dict[str, Any]) -> Dict[str, Any]:
        """Serialize a task for storage."""
        return {
            "id": task.get("id", ""),
            "type": task.get("type", ""),
            "status": task.get("status", ""),
            "description": task.get("description", ""),
            "steps": task.get("steps", []),
            "current_step": task.get("current_step", 0),
            "error": task.get("error", ""),
        }

    @staticmethod
    def deserialize_task(data: Dict[str, Any]) -> Dict[str, Any]:
        """Deserialize a task from storage."""
        return {
            "id": data.get("id", ""),
            "type": data.get("type", ""),
            "status": data.get("status", ""),
            "description": data.get("description", ""),
            "steps": data.get("steps", []),
            "current_step": data.get("current_step", 0),
            "error": data.get("error", ""),
        }

    @staticmethod
    def serialize_session(session: Dict[str, Any]) -> Dict[str, Any]:
        """Serialize a session for storage."""
        return {
            "id": session.get("id", ""),
            "project_path": session.get("project_path", ""),
            "created_at": session.get("created_at", ""),
            "updated_at": session.get("updated_at", ""),
            "state": session.get("state", {}),
            "messages": [
                SessionPersistence.serialize_message(m)
                for m in session.get("messages", [])
            ],
            "tasks": [
                SessionPersistence.serialize_task(t)
                for t in session.get("tasks", [])
            ],
        }

    @staticmethod
    def deserialize_session(data: Dict[str, Any]) -> Dict[str, Any]:
        """Deserialize a session from storage."""
        return {
            "id": data.get("id", ""),
            "project_path": data.get("project_path", ""),
            "created_at": data.get("created_at", ""),
            "updated_at": data.get("updated_at", ""),
            "state": data.get("state", {}),
            "messages": [
                SessionPersistence.deserialize_message(m)
                for m in data.get("messages", [])
            ],
            "tasks": [
                SessionPersistence.deserialize_task(t)
                for t in data.get("tasks", [])
            ],
        }


class SessionBackup:
    """Handle session backups."""

    def __init__(self, base_path: Optional[str] = None):
        if base_path is None:
            base_path = os.path.expanduser("~/.coding-agent")
        self.backup_dir = Path(base_path) / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self, session: Dict[str, Any]) -> Optional[Path]:
        """Create a backup of a session."""
        try:
            session_id = session.get("id", "unknown")
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{session_id}_{timestamp}.json"
            backup_path = self.backup_dir / backup_name

            with open(backup_path, "w", encoding="utf-8") as f:
                json.dump(session, f, indent=2)

            return backup_path
        except Exception:
            return None

    def list_backups(self, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List available backups."""
        try:
            backups = []
            pattern = f"{session_id}_*.json" if session_id else "*.json"

            for backup_file in self.backup_dir.glob(pattern):
                try:
                    stat = backup_file.stat()
                    backups.append({
                        "path": str(backup_file),
                        "name": backup_file.name,
                        "size": stat.st_size,
                        "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    })
                except Exception:
                    continue

            backups.sort(key=lambda b: b["created_at"], reverse=True)
            return backups
        except Exception:
            return []

    def restore_backup(self, backup_path: str) -> Optional[Dict[str, Any]]:
        """Restore a session from backup."""
        try:
            backup_file = Path(backup_path)
            if not backup_file.exists():
                return None

            with open(backup_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def delete_backup(self, backup_path: str) -> bool:
        """Delete a backup file."""
        try:
            Path(backup_path).unlink()
            return True
        except Exception:
            return False

    def cleanup_old_backups(self, keep_count: int = 10) -> int:
        """Remove old backups, keeping only the most recent."""
        backups = self.list_backups()
        if len(backups) <= keep_count:
            return 0

        deleted = 0
        for backup in backups[keep_count:]:
            if self.delete_backup(backup["path"]):
                deleted += 1

        return deleted