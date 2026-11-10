import json
from dataclasses import dataclass
from typing import Any, Protocol

import httpx

from backend.config import Settings


@dataclass
class ProviderReply:
    content: str
    tool_calls: list[dict[str, Any]]
    raw_message: dict[str, Any]


class LLMProvider(Protocol):
    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> ProviderReply: ...


class CompatibleChatProvider:
    def __init__(self, api_url: str, api_key: str, model: str) -> None:
        self.api_url = api_url
        self.api_key = api_key
        self.model = model

    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> ProviderReply:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.api_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": messages,
                    "tools": tools,
                    "tool_choice": "auto",
                },
            )
        response.raise_for_status()
        message = response.json()["choices"][0]["message"]
        return ProviderReply(
            content=message.get("content") or "",
            tool_calls=message.get("tool_calls") or [],
            raw_message=message,
        )


def available_providers(settings: Settings) -> dict[str, LLMProvider]:
    providers: dict[str, LLMProvider] = {}
    if settings.openai_api_key:
        providers["openai"] = CompatibleChatProvider(
            "https://api.openai.com/v1/chat/completions",
            settings.openai_api_key,
            settings.openai_model,
        )
    if settings.mistral_api_key:
        providers["mistral"] = CompatibleChatProvider(
            "https://api.mistral.ai/v1/chat/completions",
            settings.mistral_api_key,
            settings.mistral_model,
        )
    return providers


def decode_arguments(tool_call: dict[str, Any]) -> dict[str, Any]:
    raw = tool_call["function"].get("arguments") or "{}"
    return json.loads(raw) if isinstance(raw, str) else raw
