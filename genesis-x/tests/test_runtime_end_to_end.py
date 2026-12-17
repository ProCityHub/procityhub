import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from cognition import explore
from mathematical_memory import MathematicalMemory
from heartbeat_memory import repeat_heartbeats
from runtime_snapshot import publish_snapshot
from transactional_runtime import run_transaction
from memory_manifest import manifest, verify_manifest


def test_concurrent_and_body_transactions(tmp_path):
    paths = [tmp_path / name for name in ("c.sqlite", "k.sqlite", "h.sqlite")]
    memory = MathematicalMemory(paths[0])
    try:
        parent = memory.remember(explore(1, 2, 2, 1), "synthetic")
        repeat_heartbeats(memory, parent, paths[1], paths[2], 2, 1.0, 1)
    finally:
        memory.close()
    store = tmp_path / "store.sqlite"
    base = publish_snapshot(store, *paths)
    original = manifest(store, base)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: run_transaction(store, base, parent, 2, 1.0, 1), range(2)))
    assert len({r["snapshot_id"] for r in results}) == 2
    root = Path(__file__).resolve().parents[2]
    adapter = (root / "garvis-body/src/modules/localPythonAdapter.mjs").as_uri()
    envelope = {"operation": "mathematical_research_cycle", "inputs":
                {"base_id": base, "parent_id": parent, "count": 2, "cycles": 1}}
    script = f'import {{thinkLocal}} from {json.dumps(adapter)}; console.log(JSON.stringify(thinkLocal({json.dumps(envelope)})));'
    env = dict(os.environ, GARVIS_RESEARCH_STORE=str(store), GARVIS_RESEARCH_RSI="1")
    result = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", script], env=env, text=True))
    assert result["status"] == "THEORETICAL"
    assert result["output"]["heartbeat_ids"]
    assert result["output"]["snapshot_id"] not in {base, *(r["snapshot_id"] for r in results)}
    assert verify_manifest(store, original)
