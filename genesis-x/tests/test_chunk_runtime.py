from mathematical_memory import MathematicalMemory
from cognition import explore
from heartbeat_memory import repeat_heartbeats, recall_heartbeat
from memory_experiments import publish_chunks, recover_chunks
from transactional_runtime import run_transaction


def test_opt_in_chunk_runtime(tmp_path):
    paths=[tmp_path/n for n in ("c.sqlite","k.sqlite","h.sqlite")]
    m=MathematicalMemory(paths[0])
    seed=explore(1.,2.,2.,1.)
    try:
        parent=m.remember(seed,"original")
        repeat_heartbeats(m,parent,paths[1],paths[2],2,1.,1)
    finally:
        m.close()
    images=tuple(p.read_bytes() for p in paths)
    store=tmp_path/"chunks.sqlite"
    base=publish_chunks(store,images)
    result=run_transaction(store,base,parent,2,1.,1,storage="chunks")
    assert recover_chunks(store,base)==images
    restored=recover_chunks(store,result["snapshot_id"])
    for p,data in zip(paths,restored):
        p.write_bytes(data)
    m=MathematicalMemory(paths[0])
    try:
        assert m.recall(parent)==seed
    finally:
        m.close()
    record=recall_heartbeat(paths[2],result["heartbeat_ids"][0])
    assert record["resulting_rsi"]==1.
    assert record["verified"] is False
