import pytest

from backend.config import Settings
from backend.llm.providers import CompatibleChatProvider, available_providers


class DummyResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"choices": [{"message": {"content": "hello"}}]}


class DummyClient:
    last_request = None

    def __init__(self, **kwargs):
        self.kwargs = kwargs

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return None

    async def post(self, url, **kwargs):
        DummyClient.last_request = (url, kwargs)
        return DummyResponse()


def test_openai_and_mistral_are_available_when_configured():
    providers = available_providers(
        Settings(openai_api_key="fake-openai", mistral_api_key="fake-mistral")
    )
    assert set(providers) == {"openai", "mistral"}


@pytest.mark.asyncio
async def test_compatible_provider_sends_tool_call_payload(monkeypatch):
    monkeypatch.setattr("backend.llm.providers.httpx.AsyncClient", DummyClient)
    provider = CompatibleChatProvider("https://example.invalid/chat", "fake-key", "fake-model")
    reply = await provider.chat([{"role": "user", "content": "hi"}], [{"type": "function"}])
    assert reply.content == "hello"
    url, request = DummyClient.last_request
    assert url == "https://example.invalid/chat"
    assert request["headers"]["Authorization"] == "Bearer fake-key"
    assert request["json"]["model"] == "fake-model"
