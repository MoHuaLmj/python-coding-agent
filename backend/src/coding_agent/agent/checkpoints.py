"""LangGraph checkpoint integration for state persistence."""

from typing import Any, Optional
from langgraph.checkpoint.base import BaseCheckpointEncoder, BaseCheckpointSaver

from coding_agent.storage.memory_store import MemoryStore


class AgentCheckpointSaver(BaseCheckpointSaver):
    """Checkpointer that stores agent state in MemoryStore."""

    def __init__(self, store: Optional[MemoryStore] = None):
        self.store = store or MemoryStore()

    async def asave(
        self,
        config: dict[str, Any],
        state: dict[str, Any],
        metadata: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Save checkpoint to memory store."""
        thread_id = config.get("configurable", {}).get("thread_id", "default")
        checkpoint_key = f"checkpoint_{thread_id}"

        self.store._sessions[checkpoint_key] = {
            "state": state,
            "metadata": metadata or {},
        }

        return config

    async def aload(
        self, config: dict[str, Any]
    ) -> Optional[dict[str, Any]]:
        """Load checkpoint from memory store."""
        thread_id = config.get("configurable", {}).get("thread_id", "default")
        checkpoint_key = f"checkpoint_{thread_id}"

        checkpoint = self.store._sessions.get(checkpoint_key)
        if checkpoint:
            return checkpoint.get("state")
        return None

    async def alist(
        self, config: Optional[dict[str, Any]] = None
    ) -> list[dict[str, Any]]:
        """List available checkpoints."""
        return []


class FileCheckpointSaver(BaseCheckpointSaver):
    """Checkpointer that stores agent state on disk."""

    def __init__(self, checkpoint_dir: str = "~/.coding-agent/checkpoints"):
        import os
        from pathlib import Path
        self.checkpoint_dir = Path(os.path.expanduser(checkpoint_dir))
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    async def asave(
        self,
        config: dict[str, Any],
        state: dict[str, Any],
        metadata: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Save checkpoint to disk."""
        import json

        thread_id = config.get("configurable", {}).get("thread_id", "default")
        checkpoint_file = self.checkpoint_dir / f"{thread_id}.json"

        checkpoint_data = {
            "state": state,
            "metadata": metadata or {},
        }

        with open(checkpoint_file, "w") as f:
            json.dump(checkpoint_data, f)

        return config

    async def aload(
        self, config: dict[str, Any]
    ) -> Optional[dict[str, Any]]:
        """Load checkpoint from disk."""
        import json

        thread_id = config.get("configurable", {}).get("thread_id", "default")
        checkpoint_file = self.checkpoint_dir / f"{thread_id}.json"

        if not checkpoint_file.exists():
            return None

        with open(checkpoint_file, "r") as f:
            checkpoint_data = json.load(f)
            return checkpoint_data.get("state")

    async def alist(
        self, config: Optional[dict[str, Any]] = None
    ) -> list[dict[str, Any]]:
        """List available checkpoints."""
        import os
        checkpoints = []

        for f in self.checkpoint_dir.glob("*.json"):
            checkpoints.append({
                "file": str(f),
                "thread_id": f.stem,
            })

        return checkpoints