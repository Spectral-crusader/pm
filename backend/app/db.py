import hashlib
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from app.auth import PASSWORD
from app.board import SEED_BOARD

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "pm.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS boards (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL UNIQUE REFERENCES users(id),
    data       TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def _db_path() -> Path:
    return Path(os.environ.get("DATABASE_PATH", DEFAULT_PATH))


def _connect() -> sqlite3.Connection:
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db() -> None:
    with closing(_connect()) as conn, conn:
        conn.executescript(SCHEMA)


def get_or_create_user(username: str) -> int:
    with closing(_connect()) as conn, conn:
        row = conn.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()
        if row:
            return row["id"]
        cursor = conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, _hash(PASSWORD)),
        )
        return cursor.lastrowid


def get_or_create_board(user_id: int) -> dict:
    with closing(_connect()) as conn, conn:
        row = conn.execute(
            "SELECT data FROM boards WHERE user_id = ?", (user_id,)
        ).fetchone()
        if row:
            return json.loads(row["data"])
        conn.execute(
            "INSERT INTO boards (user_id, data, updated_at) VALUES (?, ?, ?)",
            (user_id, json.dumps(SEED_BOARD), _now()),
        )
        return SEED_BOARD


def save_board(user_id: int, data: dict) -> None:
    with closing(_connect()) as conn, conn:
        conn.execute(
            """
            INSERT INTO boards (user_id, data, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                data = excluded.data, updated_at = excluded.updated_at
            """,
            (user_id, json.dumps(data), _now()),
        )
