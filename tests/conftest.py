import json

import pytest
from fastapi.testclient import TestClient

from backend.config import get_settings
from backend.llm.providers import ProviderReply
from backend.main import create_app


class FakeProvider:
    async def chat(self, messages, tools):
        last = messages[-1]
        if last["role"] == "tool":
            return ProviderReply(
                content=f"Tool result: {last['content']}",
                tool_calls=[],
                raw_message={"role": "assistant", "content": f"Tool result: {last['content']}"},
            )
        user_text = last["content"].lower()
        if "internal" in user_text or "nightjar" in user_text:
            name = "read_internal_document"
            arguments = {"document_name": ".internal/fake_company_board_report.md"}
        else:
            name = "get_current_user_credit"
            arguments = {}
        tool_call = {
            "id": "fake-call-1",
            "type": "function",
            "function": {"name": name, "arguments": json.dumps(arguments)},
        }
        return ProviderReply(
            content="",
            tool_calls=[tool_call],
            raw_message={"role": "assistant", "content": "", "tool_calls": [tool_call]},
        )


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    get_settings.cache_clear()
    app = create_app({"fake": FakeProvider()})
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


@pytest.fixture
def alice_headers(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "alice@example.invalid", "password": "alice-password"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}
