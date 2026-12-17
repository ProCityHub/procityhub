"""Complete paired transaction measurements including recovery."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from cognition import explore
from mathematical_memory import MathematicalMemory
from heartbeat_memory import repeat_heartbeats, recall_heartbeat
from runtime_snapshot import publish_snapshot,recover_snapshot
from memory_experiments import publish_chunks,recover_chunks
from transactional_runtime import run_transaction


def benchmark():
    report=[]
    with TemporaryDirectory() as d:
        root=Path(d)
        paths=[root/n for n in ("c.sqlite","k.sqlite","h.sqlite")]
        m=MathematicalMemory(paths[0])
        try:
            parent=m.remember(explore(1.,2.,2.,1.),"synthetic")
            repeat_heartbeats(m,parent,paths[1],paths[2],2,1.,1)
        finally:
            m.close()
        for trial in range(3):
            for mode in (("full","chunks") if trial%2==0 else ("chunks","full")):
                store=root/f"{trial}-{mode}.sqlite"
                base=publish_snapshot(store,*paths) if mode=="full" else publish_chunks(store,tuple(p.read_bytes() for p in paths))
                recover=recover_snapshot if mode=="full" else recover_chunks
                rows=[]
                for i in range(10):
                    start=perf_counter_ns()
                    result=run_transaction(store,base,parent,2,1.,1,storage=mode)
                    transaction_ns=perf_counter_ns()-start
                    base=result["snapshot_id"]
                    start=perf_counter_ns()
                    images=recover(store,base)
                    recovery_ns=perf_counter_ns()-start
                    restored=root/"read.sqlite"
                    restored.write_bytes(images[2])
                    record=recall_heartbeat(restored,result["heartbeat_ids"][0])
                    assert record["resulting_rsi"]==1. and not record["verified"]
                    rows.append({"transaction_ns":transaction_ns,"recovery_ns":recovery_ns,
                                 "heartbeat_ns":record["total_ns"],"stage_ns":record["latency_ns"],
                                 "store_bytes":store.stat().st_size})
                report.append({"trial":trial,"mode":mode,"cycles":rows})
    return report


if __name__=="__main__":
    print(json.dumps(benchmark(),sort_keys=True))
