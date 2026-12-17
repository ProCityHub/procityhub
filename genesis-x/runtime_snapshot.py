"""Atomic research snapshots — Adrien D. Thomas / ProCityHub.
Single SQLite transaction publishes all three staged databases together.
Existing source databases are never modified by this publication function.
"""
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def publish_snapshot(store, candidate, knowledge, heartbeat):
    """Inputs must be closed, quiescent research databases."""
    with TemporaryDirectory() as directory:
        payloads = []
        for index, source in enumerate((candidate, knowledge, heartbeat)):
            target = Path(directory) / str(index)
            with closing(sqlite3.connect(Path(source).resolve().as_uri() + "?mode=ro", uri=True)) as src:
                with closing(sqlite3.connect(target)) as dst:
                    src.backup(dst)
            payloads.append(target.read_bytes())
        with closing(sqlite3.connect(store)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS snapshots "
                       "(id INTEGER PRIMARY KEY, candidate BLOB NOT NULL, "
                       "knowledge BLOB NOT NULL, heartbeat BLOB NOT NULL)")
            return db.execute("INSERT INTO snapshots(candidate,knowledge,heartbeat) "
                              "VALUES (?,?,?)", payloads).lastrowid


def recover_snapshot(store, key):
    """Return the complete committed database images, without overwriting files."""
    with closing(sqlite3.connect(store)) as db:
        row = db.execute("SELECT candidate,knowledge,heartbeat FROM snapshots WHERE id=?",
                         (key,)).fetchone()
        if row is None:
            raise KeyError(key)
        return tuple(row)
