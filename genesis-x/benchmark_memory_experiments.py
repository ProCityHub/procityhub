"""Paired synthetic experiments; never modifies original research stores."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from cognition import explore
from mathematical_memory import MathematicalMemory
from cognitive_cycle import knowledge_cycle
from mathematical_discovery import explore_relationships
from knowledge_reflection import reflection_cycle
from mathematical_reasoning import scaling_conjectures
from associative_knowledge import related_findings
from runtime_snapshot import publish_snapshot,recover_snapshot
from memory_experiments import publish_chunks,recover_chunks,batch_candidates,indexed_related


def timed(fn,*args):
    start=perf_counter_ns()
    result=fn(*args)
    return result,perf_counter_ns()-start


def benchmark():
    report={"synthetic":True,"act":[],"storage":[],"retrieval":[]}
    with TemporaryDirectory() as directory:
        root=Path(directory)
        c,k,h=[root/n for n in ("c.sqlite","k.sqlite","h.sqlite")]
        memory=MathematicalMemory(c)
        seed=explore(1.,2.,2.,1.)
        parent=memory.remember(seed,"synthetic")
        h.touch()
        conjectures=scaling_conjectures()
        try:
            for i in range(10):
                result,t1=timed(knowledge_cycle,memory,parent,2,k,conjectures,[1,2,3])
                _,t2=timed(explore_relationships,memory,parent,2)
                _,t3=timed(reflection_cycle,k,result[1][0],[4])
                report["act"].append({"knowledge_cycle_ns":t1,"relationships_ns":t2,"reflection_ns":t3})
                a,ta=timed(related_findings,k,conjectures[0])
                b,tb=timed(indexed_related,k,conjectures[0])
                assert a==b
                report["retrieval"].append({"scan_ns":ta,"temporary_index_ns":tb})
                full=root/"full.sqlite"
                chunks=root/"chunks.sqlite"
                key,tf=timed(publish_snapshot,full,c,k,h)
                images=recover_snapshot(full,key)
                ck,tc=timed(publish_chunks,chunks,images)
                assert recover_chunks(chunks,ck)==images
                report["storage"].append({"full_bytes":full.stat().st_size,"chunk_bytes":chunks.stat().st_size,
                    "full_publish_ns":tf,"chunk_publish_ns":tc})
        finally:
            memory.close()
        for mode in ("individual","batch"):
            m=MathematicalMemory(root/(mode+".sqlite"))
            try:
                candidates=[seed]*100
                fn=(lambda:tuple(m.remember(x,"synthetic") for x in candidates)) if mode=="individual" else (lambda:batch_candidates(m,candidates,"synthetic"))
                keys,elapsed=timed(fn)
                assert all(m.recall(key)==seed for key in keys)
                report[mode+"_ns"]=elapsed
            finally:
                m.close()
    return report


if __name__=="__main__":
    print(json.dumps(benchmark(),sort_keys=True))
