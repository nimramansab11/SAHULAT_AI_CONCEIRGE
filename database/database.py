
import sqlite3
from pathlib import Path
from contextlib import contextmanager

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sahulat.db"


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            provider_id TEXT NOT NULL,
            service_id TEXT NOT NULL,
            area TEXT NOT NULL,
            booking_date TEXT NOT NULL,
            booking_time TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Confirmed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS wallet_transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            booking_id INTEGER,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS session_spending (
            session_id TEXT PRIMARY KEY,
            total_spent REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            event TEXT NOT NULL,
            component TEXT,
            status TEXT,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)


def save_message(session_id, role, message):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO conversations
            (session_id, role, message)
            VALUES (?, ?, ?)""",
            (session_id, role, message)
        )


def get_history(session_id, limit=20):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT role, message FROM conversations
            WHERE session_id = ?
            ORDER BY id DESC LIMIT ?""",
            (session_id, limit)
        ).fetchall()

    return [dict(row) for row in reversed(rows)]


def log_event(session_id, event, component,
              status, details=""):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO activity_logs
            (session_id, event, component, status, details)
            VALUES (?, ?, ?, ?, ?)""",
            (session_id, event, component, status, details)
        )


def get_logs(limit=50):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT event, component, status, details, created_at
            FROM activity_logs
            ORDER BY id DESC LIMIT ?""",
            (limit,)
        ).fetchall()

    return [dict(row) for row in rows]


if __name__ == "__main__":
    init_db()
    print("Sahulat database initialized successfully!")
