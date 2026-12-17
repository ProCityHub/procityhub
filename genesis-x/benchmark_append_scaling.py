"""Bounded synthetic scaling experiment — Adrien D. Thomas / ProCityHub."""
import json
import sqlite3
import shutil
import platform
from hashlib import sha256
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from contextlib import closing
from cognition import explore
from mathematical_memory import MathematicalMemory
from heartbeat_memory import repeat_heartbeats, recall_heartbeat
from memory_experiments import publish_chunks, recover_chunks


def audit_knowledge(source, destination):
    """Separate append-only projection; retain every original occurrence."""
    with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(destination)) as dst, dst:
        dst.execute("CREATE TABLE content(hash TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        dst.execute("CREATE TABLE occurrences(id INTEGER PRIMARY KEY, created TEXT, source TEXT, hash TEXT)")
        count=0
        for key,created,raw in src.execute("SELECT o.id,o.created,json_set(c.payload,'$.source',o.source) FROM occurrences o JOIN content c ON o.hash=c.hash ORDER BY o.id"):
            payload=json.loads(raw)
            provenance=payload.pop("source")
            coefficients=payload["coefficients"]
            for x,y in payload["samples"]:
                x=Fraction(x)
                assert Fraction(y)==sum((c*x**i for i,c in enumerate(coefficients)),Fraction(0))
            canonical=json.dumps(payload,sort_keys=True,separators=(",",":"))
            digest=sha256(canonical.encode()).hexdigest()
            dst.execute("INSERT OR IGNORE INTO content VALUES (?,?)",(digest,canonical))
            dst.execute("INSERT INTO occurrences VALUES (?,?,?,?)",(key,created,provenance,digest))
            count+=1
        unique=dst.execute("SELECT count(*) FROM content").fetchone()[0]
        for key,created,provenance,raw in dst.execute("SELECT o.id,o.created,o.source,c.payload FROM occurrences o JOIN content c ON o.hash=c.hash"):
            expected=src.execute("SELECT o.created,json_set(c.payload,'$.source',o.source) FROM occurrences o JOIN content c ON o.hash=c.hash WHERE o.id=?",(key,)).fetchone()
            assert created==expected[0] and dict(json.loads(raw),source=provenance)==json.loads(expected[1])
    return {"occurrences":count,"unique_payloads":unique,"duplicate_payloads":count-unique,
            "original_bytes":source.stat().st_size,"projection_bytes":destination.stat().st_size}


def benchmark(cycles=1000):
    import append_knowledge as new
    import knowledge_memory as km
    import knowledge_reflection as kr
    import associative_knowledge as ak
    from unittest.mock import patch
    with patch.object(km,"remember_finding",new.remember_finding), patch.object(kr,"remember_finding",new.remember_finding), patch.object(kr,"recall_finding",new.recall_finding), patch.object(ak,"remember_findings",new.remember_findings), patch.object(ak,"related_findings",new.related_findings):
        return run(cycles)


def run(cycles):
    report={"platform":platform.platform(),"python":platform.python_version(),"synthetic":True,"cycles":[],"checkpoints":[]}
    with TemporaryDirectory() as directory:
        root=Path(directory)
        paths=[root/n for n in ("c.sqlite","k.sqlite","h.sqlite")]
        memory=MathematicalMemory(paths[0])
        parent=memory.remember(explore(1.,2.,2.,1.),"synthetic")
        try:
            for i in range(1,cycles+1):
                start=perf_counter_ns()
                keys=repeat_heartbeats(memory,parent,paths[1],paths[2],2,1.,1)
                elapsed=perf_counter_ns()-start
                record=recall_heartbeat(paths[2],keys[0])
                assert record["resulting_rsi"]==1. and not record["verified"]
                report["cycles"].append({"cycle":i,"elapsed_ns":elapsed,"heartbeat_ns":record["total_ns"],"stage_ns":record["latency_ns"],"image_bytes":[p.stat().st_size for p in paths]})
                if i in (10,100,1000) or i==cycles:
                    images=tuple(p.read_bytes() for p in paths)
                    start=perf_counter_ns()
                    key=publish_chunks(root/"snapshots.sqlite",images)
                    publish_ns=perf_counter_ns()-start
                    start=perf_counter_ns()
                    recovered=recover_chunks(root/"snapshots.sqlite",key)
                    recovery_ns=perf_counter_ns()-start
                    assert recovered==images
                    report["checkpoints"].append({"cycle":i,"publish_ns":publish_ns,"recovery_ns":recovery_ns,
                        "store_bytes":(root/"snapshots.sqlite").stat().st_size,
                        "knowledge":audit_knowledge(paths[1],root/f"projection-{i}.sqlite")})
        finally:
            memory.close()
    return report


if __name__=="__main__":
    print(json.dumps(benchmark(),sort_keys=True))
