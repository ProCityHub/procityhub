"""Persistent exact mathematical findings — Adrien D. Thomas / ProCityHub."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from mathematical_reasoning import derive


def remember_finding(path, conjecture, inputs, source):
    if not isinstance(source, str) or not source.strip():
        raise ValueError("Source required")
    finding = derive(conjecture, inputs)
    kind = ("identity" if finding.identically_zero else
            "counterexample" if finding.counterexamples else "unresolved")
    payload = {"name": conjecture.name, "coefficients": conjecture.coefficients,
               "derivation": "Exact rational polynomial evaluation by Horner's method",
               "samples": [[str(x), str(y)] for x, y in finding.samples],
               "counterexamples": [str(x) for x in finding.counterexamples],
               "kind": kind, "source": source}
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS findings "
                   "(id INTEGER PRIMARY KEY, created TEXT NOT NULL, payload TEXT NOT NULL)")
        cursor = db.execute("INSERT INTO findings(created, payload) VALUES (?, ?)",
                            (datetime.now(timezone.utc).isoformat(), json.dumps(payload)))
        return cursor.lastrowid


def recall_finding(path, key):
    with closing(sqlite3.connect(path)) as db:
        row = db.execute("SELECT created, payload FROM findings WHERE id = ?", (key,)).fetchone()
        if row is None:
            raise KeyError(key)
        return {"id": key, "created": row[0], **json.loads(row[1])}
