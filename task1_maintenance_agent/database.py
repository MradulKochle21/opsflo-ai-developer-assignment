"""SQLite storage for classified complaints."""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from task1_maintenance_agent.models import Classification, ComplaintRecord

DEFAULT_PATH = "database/maintenance.db"

# The CHECK constraints repeat the Pydantic rules, so bad data cannot get in
# through any other program that writes to this file.
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS maintenance_complaints (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint     TEXT NOT NULL,
    category      TEXT NOT NULL CHECK (category IN ('Electrical', 'Mechanical', 'Sensor', 'Unknown')),
    priority      TEXT NOT NULL CHECK (priority IN ('Low', 'Medium', 'High')),
    reason        TEXT NOT NULL,
    classified_by TEXT NOT NULL,
    created_at    TEXT NOT NULL
)
"""


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    path = Path(os.getenv("DATABASE_PATH") or DEFAULT_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute(CREATE_TABLE)
        # Commits if the block succeeds and rolls back if it raises.
        with connection:
            yield connection
    finally:
        connection.close()


def save_complaint(complaint: str, result: Classification, classified_by: str) -> ComplaintRecord:
    """Insert one row and return it as read back from the database."""
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect() as connection:
        # The ? placeholders keep complaint text from being run as SQL.
        cursor = connection.execute(
            "INSERT INTO maintenance_complaints"
            " (complaint, category, priority, reason, classified_by, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (complaint, result.category, result.priority, result.reason, classified_by, created_at),
        )
        row = connection.execute(
            "SELECT * FROM maintenance_complaints WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return ComplaintRecord(**row)


def list_complaints(limit: int = 20) -> list[ComplaintRecord]:
    """Return the newest records first."""
    with _connect() as connection:
        rows = connection.execute(
            "SELECT * FROM maintenance_complaints ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [ComplaintRecord(**row) for row in rows]
