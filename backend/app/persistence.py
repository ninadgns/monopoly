"""Minimal SQLite persistence for room/game state."""
import sqlite3
import json
import os
from pathlib import Path

DB_PATH = Path(os.environ.get("MONOPOLY_DB", "monopoly.db"))


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_id    TEXT PRIMARY KEY,
            data       TEXT NOT NULL,
            updated_at REAL NOT NULL DEFAULT (unixepoch())
        )
    """)
    return conn


def save_room(room_id: str, data: dict) -> None:
    with _conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO rooms (room_id, data, updated_at) VALUES (?, ?, unixepoch())",
            (room_id, json.dumps(data, default=str)),
        )


def load_all_rooms() -> list[dict]:
    with _conn() as conn:
        rows = conn.execute("SELECT data FROM rooms").fetchall()
    result = []
    for (raw,) in rows:
        try:
            result.append(json.loads(raw))
        except Exception:
            pass
    return result


def delete_room(room_id: str) -> None:
    with _conn() as conn:
        conn.execute("DELETE FROM rooms WHERE room_id = ?", (room_id,))
