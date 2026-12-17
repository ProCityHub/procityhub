"""Paired storage and reflection profiling, isolated synthetic workload."""
import json
import statistics
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from unittest.mock import patch
import knowledge_reflection as kr
import associative_knowledge as ak
from knowledge_memory import remember_finding
from mathematical_reasoning import scaling_conjectures
from benchmark_memory_experiments import benchmark


def profile():
    timings={}
    def wrap(name,fn):
        def measured(*args,**kwargs):
            start=perf_counter_ns()
            try:
                return fn(*args,**kwargs)
            finally:
                timings.setdefault(name,[]).append(perf_counter_ns()-start)
        return measured
    with TemporaryDirectory() as d:
        path=Path(d)/"knowledge.sqlite"
        parent=remember_finding(path,scaling_conjectures()[0],[1,2,3],"synthetic")
        with patch.object(kr,"recall_finding",wrap("recall",kr.recall_finding)), \
             patch.object(kr,"remember_finding",wrap("reflection_write",kr.remember_finding)), \
             patch.object(ak,"related_findings",wrap("association",ak.related_findings)), \
             patch.object(ak,"compare_conjectures",wrap("comparison",ak.compare_conjectures)), \
             patch.object(ak,"remember_findings",wrap("comparison_batch_write",ak.remember_findings)):
            for _ in range(10):
                kr.reflection_cycle(path,parent,[4])
    return timings


if __name__=="__main__":
    trials=[benchmark() for _ in range(3)]
    print(json.dumps({"reflection_ns":profile(),"paired_trials":trials},sort_keys=True))
