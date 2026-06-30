from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator

from anthropic import AsyncAnthropic
from openai import AsyncOpenAI
import httpx

from app.config import settings


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class TokenUsage:
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class LLMResponse:
    text: str | None = None
    tool_calls: list[ToolCall] | None = None
    thought: str | None = None
    usage: TokenUsage = field(default_factory=TokenUsage)

    def has_tool_calls(self) -> bool:
        return bool(self.tool_calls)


class LLMProvider(ABC):
    @abstractmethod
    async def chat(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        stream: bool = False,
    ) -> LLMResponse: ...

    @abstractmethod
    async def chat_stream(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
    ) -> AsyncIterator[str]: ...


class ClaudeProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6"):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model

    async def chat(self, messages, tools=None, stream=False):
        system = self._extract_system(messages)
        api_messages = self._convert_messages(messages)

        kwargs = {"model": self.model, "messages": api_messages, "max_tokens": 4096}
        if system:
            kwargs["system"] = system
        if tools:
            kwargs["tools"] = self._convert_tools(tools)

        response = await self.client.messages.create(**kwargs)

        tool_calls = []
        text_parts = []
        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append(ToolCall(
                    id=block.id,
                    name=block.name,
                    args=block.input,
                ))

        return LLMResponse(
            text="\n".join(text_parts) if text_parts else None,
            tool_calls=tool_calls if tool_calls else None,
            usage=TokenUsage(
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
            ),
        )

    async def chat_stream(self, messages, tools=None):
        system = self._extract_system(messages)
        api_messages = self._convert_messages(messages)

        kwargs = {"model": self.model, "messages": api_messages, "max_tokens": 4096}
        if system:
            kwargs["system"] = system
        if tools:
            kwargs["tools"] = self._convert_tools(tools)

        async with self.client.messages.stream(**kwargs) as stream:
            async for text in stream.text_stream:
                yield text

    def _extract_system(self, messages: list[dict]) -> str:
        for m in messages:
            if m.get("role") == "system":
                return m["content"]
        return ""

    def _convert_messages(self, messages: list[dict]) -> list[dict]:
        return [
            {"role": m["role"], "content": m["content"]}
            for m in messages
            if m["role"] != "system"
        ]

    def _convert_tools(self, tools: list[dict]) -> list[dict]:
        return [
            {
                "name": t["function"]["name"],
                "description": t["function"]["description"],
                "input_schema": {
                    "type": "object",
                    "properties": t["function"]["parameters"].get("properties", {}),
                    "required": t["function"]["parameters"].get("required", []),
                },
            }
            for t in tools
        ]


class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o", base_url: str | None = None):
        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        self.client = AsyncOpenAI(**kwargs)
        self.model = model

    async def chat(self, messages, tools=None, stream=False):
        kwargs = {"model": self.model, "messages": messages}
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        response = await self.client.chat.completions.create(**kwargs)
        choice = response.choices[0]

        tool_calls = None
        text = None
        if choice.message.tool_calls:
            import json
            tool_calls = [
                ToolCall(id=tc.id, name=tc.function.name, args=json.loads(tc.function.arguments))
                for tc in choice.message.tool_calls
            ]
        if choice.message.content:
            text = choice.message.content

        return LLMResponse(
            text=text,
            tool_calls=tool_calls,
            usage=TokenUsage(
                input_tokens=response.usage.prompt_tokens,
                output_tokens=response.usage.completion_tokens,
            ),
        )

    async def chat_stream(self, messages, tools=None):
        kwargs = {"model": self.model, "messages": messages, "stream": True}
        if tools:
            kwargs["tools"] = tools

        stream = await self.client.chat.completions.create(**kwargs)
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class OllamaProvider(LLMProvider):
    def __init__(self, base_url: str, model: str = "llama3"):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._client = httpx.AsyncClient(timeout=120)

    async def chat(self, messages, tools=None, stream=False):
        body = {"model": self.model, "messages": messages, "stream": False}
        if tools:
            body["tools"] = tools

        resp = await self._client.post(f"{self.base_url}/api/chat", json=body)
        data = resp.json()
        msg = data["message"]

        tool_calls = None
        text = msg.get("content")
        if msg.get("tool_calls"):
            tool_calls = [
                ToolCall(
                    id=tc.get("id", ""),
                    name=tc["function"]["name"],
                    args=tc["function"]["arguments"],
                )
                for tc in msg["tool_calls"]
            ]

        return LLMResponse(text=text, tool_calls=tool_calls)

    async def chat_stream(self, messages, tools=None):
        import json
        body = {"model": self.model, "messages": messages, "stream": True}
        if tools:
            body["tools"] = tools

        async with self._client.stream("POST", f"{self.base_url}/api/chat", json=body) as resp:
            async for line in resp.aiter_lines():
                if line:
                    data = json.loads(line)
                    if data.get("message", {}).get("content"):
                        yield data["message"]["content"]


class LLMGateway:
    """Factory that creates the right provider based on config."""

    @staticmethod
    def create(provider: str, model: str) -> LLMProvider:
        match provider:
            case "claude":
                return ClaudeProvider(api_key=settings.anthropic_api_key, model=model)
            case "openai":
                return OpenAIProvider(api_key=settings.openai_api_key, model=model)
            case "deepseek":
                return OpenAIProvider(
                    api_key=settings.deepseek_api_key,
                    model=model,
                    base_url=settings.deepseek_base_url,
                )
            case "ollama":
                return OllamaProvider(base_url=settings.ollama_base_url, model=model)
            case _:
                raise ValueError(f"Unknown LLM provider: {provider}")
