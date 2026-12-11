"""SQLite storage for Contact Form enquiries (new in Milestone 3).

Uses Python's built-in sqlite3 module, so no extra database software is needed.
Enquiries are now kept in a file and survive a server restart.
"""
import os
import sqlite3
from datetime import datetime

from .models import Enquiry

SCHEMA = """
CREATE TABLE IF NOT EXISTS enquiries (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL,
    email   TEXT NOT NULL,
    phone   TEXT,
    suburb  TEXT,
    service TEXT NOT NULL,
    message TEXT NOT NULL,
    created TEXT NOT NULL,
    status  TEXT NOT NULL DEFAULT 'New'
)
"""


class EnquiryStore:
    """Saves and reads Enquiry objects from an SQLite database file."""

    def __init__(self, db_path):
        self.db_path = db_path
        folder = os.path.dirname(db_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with self._connect() as conn:
            conn.execute(SCHEMA)

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def add(self, enquiry: Enquiry) -> Enquiry:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO enquiries (name, email, phone, suburb, service, message, created, status) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (enquiry.name, enquiry.email, enquiry.phone, enquiry.suburb, enquiry.service,
                 enquiry.message, enquiry.created.isoformat(timespec="seconds"), enquiry.status),
            )
        return enquiry

    def recent(self, limit=10) -> list[Enquiry]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM enquiries ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._to_enquiry(r) for r in rows]

    def count(self) -> int:
        with self._connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM enquiries").fetchone()[0]

    @staticmethod
    def _to_enquiry(row) -> Enquiry:
        return Enquiry(
            name=row["name"], email=row["email"], phone=row["phone"] or "",
            suburb=row["suburb"] or "", service=row["service"], message=row["message"],
            created=datetime.fromisoformat(row["created"]), status=row["status"],
        )
