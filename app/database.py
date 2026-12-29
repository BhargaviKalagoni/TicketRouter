import os

import sqlite3
from pathlib import Path

DB_PATH = Path(
    os.getenv(
        "TICKETROUTER_DB_PATH",
        str(Path(__file__).resolve().parents[1] / "data" / "tickets.db")
    )
)


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_number TEXT UNIQUE NOT NULL,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                subject TEXT NOT NULL,
                description TEXT NOT NULL,
                priority TEXT DEFAULT 'Medium',
                predicted_queue TEXT NOT NULL,
                confidence REAL NOT NULL,
                assigned_queue TEXT NOT NULL,
                needs_review INTEGER DEFAULT 0,
                model_version TEXT,
                status TEXT DEFAULT 'Open',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
    finally:
        conn.close()

    print("Database initialized successfully")
