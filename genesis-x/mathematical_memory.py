"""Local research memory prototype — Adrien D. Thomas / ProCityHub."""
import json
import sqlite3
from dataclasses import asdict
from datetime import datetime, timezone
from cognition import Candidate


class MathematicalMemory:
    """Candidate-only storage; no authority to verify or update live RSI."""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        with self.db:
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS candidates "
                "(id INTEGER PRIMARY KEY, created TEXT NOT NULL, "
                "source TEXT NOT NULL, payload TEXT NOT NULL)"
            )

    def remember(self, candidate: Candidate, source: str) -> int:
        if not isinstance(source, str) or not source.strip():
            raise ValueError("Source required")
        payload = json.dumps(asdict(candidate), allow_nan=False, sort_keys=True)
        with self.db:
            cursor = self.db.execute(
                "INSERT INTO candidates(created, source, payload) VALUES (?, ?, ?)",
                (datetime.now(timezone.utc).isoformat(), source, payload),
            )
        return cursor.lastrowid

    def remember_many(self, records):
        rows = []
        for candidate, source in records:
            if not isinstance(source, str) or not source.strip():
                raise ValueError("Source required")
            rows.append((datetime.now(timezone.utc).isoformat(), source,
                         json.dumps(asdict(candidate), allow_nan=False, sort_keys=True)))
        with self.db:
            return tuple(self.db.execute(
                "INSERT INTO candidates(created,source,payload) VALUES (?,?,?)",
                row).lastrowid for row in rows)

    def recall(self, record_id: int) -> Candidate:
        row = self.db.execute(
            "SELECT payload FROM candidates WHERE id = ?", (record_id,)
        ).fetchone()
        if row is None:
            raise KeyError(record_id)
        return Candidate(**json.loads(row[0]))

    def close(self):
        self.db.close()
