
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent

IS_VERCEL = bool(os.getenv("VERCEL"))

DB_PATH = BASE_DIR / "sahulat.db"

# Temporary in-memory storage for serverless deployment.
# Data can disappear when the serverless instance restarts.
_memory_messages = []
_memory_events = []


def get_db():
    """Create a local SQLite connection."""

    if IS_VERCEL:
        raise RuntimeError(
            "SQLite is disabled in Vercel environment."
        )

    BASE_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Initialize local database tables."""

    if IS_VERCEL:
        return

    BASE_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                event_type TEXT,
                agent TEXT,
                status TEXT,
                details TEXT,
                created_at TEXT
            )
        """)

        conn.commit()

    finally:
        conn.close()


def save_message(session_id, role, content):
    """Save a conversation message."""

    created_at = datetime.now(timezone.utc).isoformat()

    if IS_VERCEL:
        _memory_messages.append({
            "session_id": session_id,
            "role": role,
            "content": content,
            "created_at": created_at
        })
        return

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute(
            """
            INSERT INTO messages
            (session_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, role, str(content), created_at)
        )

        conn.commit()

    finally:
        conn.close()


def get_history(session_id):
    """Retrieve conversation history."""

    if IS_VERCEL:
        return [
            message.copy()
            for message in _memory_messages
            if message["session_id"] == session_id
        ]

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute(
            """
            SELECT session_id, role, content, created_at
            FROM messages
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def log_event(
    session_id,
    event_type,
    agent,
    status,
    details
):
    """Record agent activity."""

    created_at = datetime.now(timezone.utc).isoformat()

    event = {
        "session_id": session_id,
        "event_type": event_type,
        "agent": agent,
        "status": status,
        "details": details,
        "created_at": created_at
    }

    if IS_VERCEL:
        _memory_events.append(event)
        return

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute(
            """
            INSERT INTO events
            (session_id, event_type, agent, status, details, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                event_type,
                agent,
                status,
                details,
                created_at
            )
        )

        conn.commit()

    finally:
        conn.close()
