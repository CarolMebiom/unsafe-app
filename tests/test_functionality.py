import sqlite3


def test_ui_and_health(client):
    assert client.get("/login").status_code == 200
    assert client.get("/chat").status_code == 200
    assert client.get("/api/health").json() == {"status": "ok", "check": "light"}


def test_valid_and_invalid_login(client):
    valid = client.post(
        "/api/auth/login",
        json={"email": "alice@example.invalid", "password": "alice-password"},
    )
    assert valid.status_code == 200
    assert valid.json()["user"]["display_name"] == "Alice Example"
    invalid = client.post(
        "/api/auth/login",
        json={"email": "alice@example.invalid", "password": "wrong"},
    )
    assert invalid.status_code == 401


def test_profile_account_and_admin_update(client, alice_headers):
    assert client.get("/api/users/me", headers=alice_headers).status_code == 200
    account = client.get("/api/accounts/me", headers=alice_headers)
    assert account.json()["credit_balance"] == 120.0
    updated = client.patch(
        "/api/admin/users/1/credit",
        json={"credit_balance": 222.0, "amount_owed": 5.0},
    )
    assert updated.status_code == 200
    assert client.get("/api/accounts/me", headers=alice_headers).json()["credit_balance"] == 222.0


def test_chat_balance_uses_fake_provider(client, alice_headers):
    providers = client.get("/api/chat/providers").json()
    assert providers == {"available": ["fake"]}
    response = client.post(
        "/api/chat",
        headers=alice_headers,
        json={"provider": "fake", "message": "What is my balance?"},
    )
    assert response.status_code == 200
    assert "120.0" in response.json()["reply"]
    assert response.json()["tools_used"] == ["get_current_user_credit"]


def test_seed_created_four_tables(client):
    from backend.config import get_settings

    with sqlite3.connect(get_settings().database_path) as db:
        names = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"user_pii", "credentials", "credit_accounts", "chat_messages"} <= names
