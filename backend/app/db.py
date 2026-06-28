import os
import sqlite3
from contextlib import closing
from pathlib import Path

from app.models import BoardData
from app.seed import default_board

DEFAULT_PATH = Path(__file__).parent.parent / "data" / "app.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS boards (
    user_id    INTEGER PRIMARY KEY REFERENCES users(id),
    data       TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def _db_path() -> Path:
    return Path(os.environ.get("DATABASE_PATH", DEFAULT_PATH))


def _connect() -> sqlite3.Connection:
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    with conn:
        conn.executescript(SCHEMA)
    return conn


def _user_id(conn: sqlite3.Connection, username: str) -> int:
    row = conn.execute(
        "SELECT id FROM users WHERE username = ?", (username,)
    ).fetchone()
    if row:
        return row[0]
    cursor = conn.execute("INSERT INTO users (username) VALUES (?)", (username,))
    return cursor.lastrowid


def get_board(username: str) -> BoardData:
    with closing(_connect()) as conn, conn:
        user_id = _user_id(conn, username)
        row = conn.execute(
            "SELECT data FROM boards WHERE user_id = ?", (user_id,)
        ).fetchone()
        if row:
            return BoardData.model_validate_json(row[0])
        board = default_board()
        conn.execute(
            "INSERT INTO boards (user_id, data) VALUES (?, ?)",
            (user_id, board.model_dump_json()),
        )
        return board


def save_board(username: str, board: BoardData) -> None:
    with closing(_connect()) as conn, conn:
        user_id = _user_id(conn, username)
        conn.execute(
            "INSERT INTO boards (user_id, data, updated_at) "
            "VALUES (?, ?, datetime('now')) "
            "ON CONFLICT(user_id) DO UPDATE SET "
            "data = excluded.data, updated_at = excluded.updated_at",
            (user_id, board.model_dump_json()),
        )
