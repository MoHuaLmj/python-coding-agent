"""Tests for LLM provider interface."""
import pytest
from unittest.mock import AsyncMock, patch
from typing import AsyncIterator


class MockResponse:
    """Mock LLM response."""
    def __init__(self, content: str):
        self.content = content


class MockLLMProvider:
    """Minimal mock for testing."""

    async def ainvoke(self, messages: list[dict]) -> MockResponse:
        return MockResponse("mocked response")

    async def astream(self, messages: list[dict]) -> AsyncIterator[str]:
        for word in ["mocked", "streamed", "response"]:
            yield word


class TestLLMProvider:
    """Test LLM provider interface."""

    def test_provider_has_ainvoke_method(self):
        """Provider must have ainvoke method for async invocation."""
        provider = MockLLMProvider()
        assert hasattr(provider, 'ainvoke')

    @pytest.mark.asyncio
    async def test_ainvoke_returns_response(self):
        """ainvoke should return a response object."""
        provider = MockLLMProvider()
        messages = [{"role": "user", "content": "hello"}]
        response = await provider.ainvoke(messages)
        assert response.content == "mocked response"

    @pytest.mark.asyncio
    async def test_astream_yields_chunks(self):
        """astream should yield response chunks."""
        provider = MockLLMProvider()
        messages = [{"role": "user", "content": "hello"}]
        chunks = [chunk async for chunk in provider.astream(messages)]
        assert chunks == ["mocked", "streamed", "response"]


class TestDeepSeekProvider:
    """Test DeepSeek provider implementation."""

    def test_deepseek_provider_exists(self):
        """DeepSeek provider should be importable."""
        # This will fail until we implement it
        from coding_agent.llm.deepseek import DeepSeekProvider
        assert DeepSeekProvider is not None

    def test_deepseek_accepts_api_key(self):
        """DeepSeek provider should accept api_key in constructor."""
        from coding_agent.llm.deepseek import DeepSeekProvider
        provider = DeepSeekProvider(api_key="test-key")
        assert provider.api_key == "test-key"

    def test_deepseek_accepts_base_url(self):
        """DeepSeek provider should accept base_url in constructor."""
        from coding_agent.llm.deepseek import DeepSeekProvider
        provider = DeepSeekProvider(
            api_key="test-key",
            base_url="https://api.deepseek.com"
        )
        assert provider.base_url == "https://api.deepseek.com"

    @pytest.mark.asyncio
    async def test_deepseek_ainvoke_returns_response(self):
        """DeepSeek ainvoke should return a response."""
        from coding_agent.llm.deepseek import DeepSeekProvider

        provider = DeepSeekProvider(api_key="test-key")
        messages = [{"role": "user", "content": "hello"}]

        mock_choice = AsyncMock()
        mock_choice.message = AsyncMock(content="test response")

        mock_response = AsyncMock()
        mock_response.choices = [mock_choice]
        mock_response.usage = {"prompt_tokens": 10, "completion_tokens": 5}

        with patch.object(provider.client.chat.completions, 'create', new_callable=AsyncMock, return_value=mock_response):
            response = await provider.ainvoke(messages)
            assert response.content == "test response"

    @pytest.mark.asyncio
    async def test_deepseek_astream_yields_chunks(self):
        """DeepSeek astream should yield response chunks."""
        from coding_agent.llm.deepseek import DeepSeekProvider

        provider = DeepSeekProvider(api_key="test-key")
        messages = [{"role": "user", "content": "hello"}]

        async def mock_async_stream():
            chunk1 = AsyncMock()
            chunk1.choices = [AsyncMock(delta=AsyncMock(content="chunk1"))]
            chunk2 = AsyncMock()
            chunk2.choices = [AsyncMock(delta=AsyncMock(content="chunk2"))]
            yield chunk1
            yield chunk2

        with patch.object(provider.client.chat.completions, 'create', new_callable=AsyncMock, return_value=mock_async_stream()):
            chunks = [c async for c in provider.astream(messages)]
            assert chunks == ["chunk1", "chunk2"]