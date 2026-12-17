import json
import sqlite3
import subprocess
from pathlib import Path
from contextlib import closing
from runtime_snapshot import publish_snapshot, recover_snapshot


def test_snapshot_roundtrip(tmp_path):
    sources = []
    for i in range(3):
        path = tmp_path / f"source{i}.sqlite"
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE sample(value INTEGER)")
            db.execute("INSERT INTO sample VALUES (?)", (i,))
        sources.append(path)
    store = tmp_path / "store.sqlite"
    key = publish_snapshot(store, *sources)
    for i, payload in enumerate(recover_snapshot(store, key)):
        restored = tmp_path / f"restored{i}.sqlite"
        restored.write_bytes(payload)
        with closing(sqlite3.connect(restored)) as db:
            assert db.execute("SELECT value FROM sample").fetchone() == (i,)


def test_local_python_socket():
    root = Path(__file__).resolve().parents[2]
    adapter = (root / "garvis-body/src/modules/localPythonAdapter.mjs").as_uri()
    script = f'import {{thinkLocal}} from {json.dumps(adapter)}; console.log(JSON.stringify(thinkLocal({{operation:"mathematical_exploration",inputs:{{O:2,A:2,B:2,R:1}}}})));'
    result = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", script], text=True))
    assert result["status"] == "THEORETICAL"
    assert abs(result["output"]["coherence"] - 4) < 1e-12
