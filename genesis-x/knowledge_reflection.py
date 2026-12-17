"""Exact mathematical re-examination and lineage — Adrien D. Thomas."""
import sqlite3
from contextlib import closing
from fractions import Fraction
from knowledge_memory import recall_finding, remember_finding
from mathematical_reasoning import Conjecture
from associative_knowledge import discover_from_memory


def reflect(path, parent_id, new_inputs):
    """Re-examine a finding without replacing its original evidence."""
    parent = recall_finding(path, parent_id)
    conjecture = Conjecture(parent["name"], tuple(parent["coefficients"]))
    samples = list(dict.fromkeys(Fraction(x) for x, _ in parent["samples"]))
    for x in new_inputs:
        value = Fraction(x)
        if value not in samples:
            samples.append(value)
        if len(samples) > 256:
            raise ValueError("At most 256 distinct samples")
    child = remember_finding(path, conjecture, samples, f"reflection:parent:{parent_id}")
    return child


def relationship_graph(path):
    """Read explicit lineage links from existing finding provenance."""
    with closing(sqlite3.connect(path)) as db:
        keys = tuple(row[0] for row in db.execute("SELECT id FROM findings ORDER BY id"))
    edges = []
    for key in keys:
        record = recall_finding(path, key)
        parts = record["source"].split(":")
        if len(parts) == 3 and parts[0] in ("reflection", "comparison") and parts[1] == "parent":
            if parts[2].isdigit() and int(parts[2]) in keys:
                edges.append((int(parts[2]), key, parts[0]))
    return tuple(edges)


def reflection_cycle(path, parent_id, new_inputs, limit=20):
    """Re-examine and compare finite mathematical findings."""
    samples = tuple(new_inputs)
    child = reflect(path, parent_id, samples)
    record = recall_finding(path, child)
    conjecture = Conjecture(record["name"], tuple(record["coefficients"]))
    comparisons = discover_from_memory(path, conjecture, samples, limit)
    return child, comparisons
