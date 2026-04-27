"""DeepSeek LLM provider using OpenAI-compatible API."""
from typing import AsyncIterator

from openai import AsyncOpenAI

from .provider import BaseLLMProvider, LLMResponse


class DeepSeekProvider(BaseLLMProvider):
    """DeepSeek LLM provider."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.deepseek.com",
        model: str = "deepseek-chat",
        **kwargs,
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url, **kwargs)

    async def ainvoke(self, messages: list[dict[str, str]]) -> LLMResponse:
        """Invoke DeepSeek LLM."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=False,
        )
        content = response.choices[0].message.content or ""
        return LLMResponse(content=content, usage=dict(response.usage))

    async def astream(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        """Stream DeepSeek LLM response."""
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content