import sqlite3
from collections.abc import Iterator
from pathlib import Path

from backend.config import get_settings


def connect(path: Path | None = None) -> sqlite3.Connection:
    database_path = path or get_settings().database_path
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_db() -> Iterator[sqlite3.Connection]:
    connection = connect()
    try:
        yield connection
    finally:
        connection.close()
