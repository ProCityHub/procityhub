"""Synthetic runtime benchmark — Adrien D. Thomas / ProCityHub."""
import json
import platform
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from fractions import Fraction
from cognition import explore
from mathematical_memory import MathematicalMemory
from heartbeat_memory import repeat_heartbeats, recall_heartbeat
from runtime_snapshot import publish_snapshot, recover_snapshot
from transactional_runtime import run_transaction
from mathematical_reasoning import Conjecture, derive


def benchmark():
    report = {"python": platform.python_version(), "platform": platform.platform(),
              "synthetic": True, "cycles": [], "reasoning": []}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        paths = [root / n for n in ("c.sqlite", "k.sqlite", "h.sqlite")]
        memory = MathematicalMemory(paths[0])
        try:
            parent = memory.remember(explore(1.,2.,2.,1.), "synthetic benchmark")
            repeat_heartbeats(memory,parent,paths[1],paths[2],2,1.,1)
        finally:
            memory.close()
        store = root / "store.sqlite"
        base = publish_snapshot(store,*paths)
        for i in range(10):
            start = perf_counter_ns()
            result = run_transaction(store,base,parent,2,1.,1)
            elapsed = perf_counter_ns()-start
            base = result["snapshot_id"]
            images = recover_snapshot(store,base)
            restored = root / "read.sqlite"
            restored.write_bytes(images[2])
            heartbeat = recall_heartbeat(restored,result["heartbeat_ids"][-1])
            report["cycles"].append({"iteration":i+1,"transaction_ns":elapsed,
                "heartbeat_ns":heartbeat["total_ns"],"stage_ns":heartbeat["latency_ns"],
                "image_bytes":list(map(len,images)),"store_bytes":store.stat().st_size})
    # Independent exact rational direct polynomial evaluation versus Horner.
    for coefficients in [(0,-1,1),(0,0,0),(2,-3,0,5)]:
        samples = tuple(Fraction(i,7) for i in range(-20,21))
        start = perf_counter_ns()
        finding = derive(Conjecture("benchmark",coefficients),samples)
        horner_ns = perf_counter_ns()-start
        start = perf_counter_ns()
        reference = tuple((x,sum((c*x**i for i,c in enumerate(coefficients)),Fraction(0))) for x in samples)
        direct_ns = perf_counter_ns()-start
        assert finding.samples == reference
        report["reasoning"].append({"coefficients":coefficients,"samples":len(samples),
             "horner_ns":horner_ns,"direct_ns":direct_ns,"exact_agreement":True})
    return report


if __name__ == "__main__":
    print(json.dumps(benchmark(),sort_keys=True))
