import sqlite3
import subprocess
import sys
from contextlib import closing
from cognition import explore
from mathematical_memory import MathematicalMemory
from heartbeat_memory import repeat_heartbeats
from runtime_snapshot import publish_snapshot, recover_snapshot
from transactional_runtime import run_transaction


def test_transaction_and_interruption(tmp_path, monkeypatch):
    paths = [tmp_path / name for name in ("c.sqlite", "k.sqlite", "h.sqlite")]
    memory = MathematicalMemory(paths[0])
    try:
        parent = memory.remember(explore(1, 2, 2, 1), "synthetic")
        repeat_heartbeats(memory, parent, paths[1], paths[2], 2, 1.0, 1)
    finally:
        memory.close()
    store = tmp_path / "store.sqlite"
    base = publish_snapshot(store, *paths)
    original = recover_snapshot(store, base)
    result = run_transaction(store, base, parent, 2, 1.0, 1)
    assert result["snapshot_id"] != base
    assert recover_snapshot(store, base) == original
    script = """import sqlite3, sys, os
db = sqlite3.connect(sys.argv[1])
db.execute("INSERT INTO snapshots(candidate,knowledge,heartbeat) VALUES (?,?,?)",
           (b'partial', b'partial', b'partial'))
os._exit(23)
"""
    assert subprocess.run([sys.executable, "-c", script, str(store)]).returncode == 23
    with closing(sqlite3.connect(store)) as db:
        assert db.execute("SELECT count(*) FROM snapshots").fetchone() == (2,)
    assert recover_snapshot(store, base) == original
