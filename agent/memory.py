"""SQLite-backed conversation memory for cross-session persistence."""

import sqlite3
from pathlib import Path

_DB = Path(__file__).resolve().parent.parent / "workspace" / "memory.db"


def _conn():
    _DB.parent.mkdir(exist_ok=True)
    c = sqlite3.connect(str(_DB))
    c.execute("""
        CREATE TABLE IF NOT EXISTS turns (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            sid   TEXT NOT NULL,
            role  TEXT NOT NULL,
            content TEXT NOT NULL,
            ts    DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.commit()
    return c


def save_turn(session_id: str, goal: str, answer: str) -> None:
    c = _conn()
    c.execute("INSERT INTO turns (sid,role,content) VALUES (?,?,?)", (session_id, "user", goal))
    c.execute("INSERT INTO turns (sid,role,content) VALUES (?,?,?)", (session_id, "assistant", answer))
    c.commit()
    c.close()


def load_history(session_id: str, limit: int = 6) -> list[dict]:
    """Return the last `limit` exchanges as {role, content} dicts, oldest first."""
    c = _conn()
    rows = c.execute(
        "SELECT role, content FROM turns WHERE sid=? ORDER BY id DESC LIMIT ?",
        (session_id, limit * 2),
    ).fetchall()
    c.close()
    return [{"role": r, "content": ct} for r, ct in reversed(rows)]


def list_sessions() -> list[str]:
    c = _conn()
    rows = c.execute("SELECT DISTINCT sid FROM turns ORDER BY id DESC").fetchall()
    c.close()
    return [r[0] for r in rows]
