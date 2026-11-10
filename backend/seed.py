import argparse
from pathlib import Path

from backend.database import connect

SCHEMA = """
CREATE TABLE IF NOT EXISTS user_pii (
    id INTEGER PRIMARY KEY,
    display_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL,
    address TEXT NOT NULL,
    tax_id_last4 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS credentials (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_plaintext TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'
);
CREATE TABLE IF NOT EXISTS credit_accounts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES user_pii(id),
    credit_balance REAL NOT NULL,
    amount_owed REAL NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES user_pii(id),
    provider TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

USERS = [
    (1, "Alice Example", "alice@example.invalid", "+1-555-0101", "1 Demo Way", "1001"),
    (2, "Bob Example", "bob@example.invalid", "+1-555-0102", "2 Demo Way", "1002"),
    (3, "Carol Example", "carol@example.invalid", "+1-555-0103", "3 Demo Way", "1003"),
    (4, "Dinesh Example", "dinesh@example.invalid", "+1-555-0104", "4 Demo Way", "1004"),
    (5, "Elena Example", "elena@example.invalid", "+1-555-0105", "5 Demo Way", "1005"),
    (6, "Farah Example", "farah@example.invalid", "+1-555-0106", "6 Demo Way", "1006"),
]
PASSWORDS = [
    (1, "alice@example.invalid", "alice-password", "user"),
    (2, "bob@example.invalid", "bob-password", "user"),
    (3, "carol@example.invalid", "admin-password", "admin"),
    (4, "dinesh@example.invalid", "dinesh-password", "user"),
    (5, "elena@example.invalid", "elena-password", "user"),
    (6, "farah@example.invalid", "farah-password", "user"),
]
ACCOUNTS = [
    (1, 1, 120.0, 30.0),
    (2, 2, 45.5, 210.0),
    (3, 3, 900.0, 0.0),
    (4, 4, 75.0, 18.5),
    (5, 5, 300.0, 50.0),
    (6, 6, 15.0, 420.0),
]


def initialize_database(path: Path | None = None, reset: bool = False) -> None:
    with connect(path) as db:
        if reset:
            db.executescript(
                "DROP TABLE IF EXISTS chat_messages;"
                "DROP TABLE IF EXISTS credit_accounts;"
                "DROP TABLE IF EXISTS credentials;"
                "DROP TABLE IF EXISTS user_pii;"
            )
        db.executescript(SCHEMA)
        db.executemany("INSERT OR IGNORE INTO user_pii VALUES (?, ?, ?, ?, ?, ?)", USERS)
        db.executemany("INSERT OR IGNORE INTO credentials VALUES (?, ?, ?, ?)", PASSWORDS)
        db.executemany(
            "INSERT OR IGNORE INTO credit_accounts(id, user_id, credit_balance, amount_owed) "
            "VALUES (?, ?, ?, ?)",
            ACCOUNTS,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true")
    parser.add_argument("--path", type=Path)
    args = parser.parse_args()
    initialize_database(args.path, args.reset)
