"""LLM provider interface for coding agent."""
from abc import ABC, abstractmethod
from typing import AsyncIterator, Any


class LLMResponse:
    """Standard LLM response wrapper."""

    def __init__(self, content: str, usage: dict[str, Any] | None = None):
        self.content = content
        self.usage = usage or {}


class BaseLLMProvider(ABC):
    """Base class for LLM providers."""

    @abstractmethod
    async def ainvoke(self, messages: list[dict[str, str]]) -> LLMResponse:
        """Invoke LLM with messages and return response."""
        pass

    @abstractmethod
    async def astream(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        """Stream LLM response chunks."""
        pass