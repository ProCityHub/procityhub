"""Durable theoretical heartbeat records — Adrien D. Thomas / ProCityHub."""
import json
import sqlite3
from contextlib import closing
from dataclasses import asdict
from unified_runtime import theoretical_heartbeat


def append_heartbeat(path, heartbeat):
    payload = json.dumps(asdict(heartbeat), allow_nan=False, sort_keys=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS heartbeats "
                   "(id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
        return db.execute("INSERT INTO heartbeats(payload) VALUES (?)",
                          (payload,)).lastrowid


def recall_heartbeat(path, key):
    with closing(sqlite3.connect(path)) as db:
        row = db.execute("SELECT payload FROM heartbeats WHERE id=?", (key,)).fetchone()
        if row is None:
            raise KeyError(key)
        return json.loads(row[0])


def repeat_heartbeats(memory, parent_id, knowledge_path, journal_path,
                      count, verified_rsi, cycles):
    """Finite offline research; each completed journal insert is atomic."""
    if type(cycles) is not int or not 1 <= cycles <= 32:
        raise ValueError("cycles must be in [1, 32]")
    keys = []
    for _ in range(cycles):
        result = theoretical_heartbeat(memory, parent_id, knowledge_path,
                                       count, verified_rsi)
        keys.append(append_heartbeat(journal_path, result))
        parent_id = result.candidate_ids[-1]
    return tuple(keys)
