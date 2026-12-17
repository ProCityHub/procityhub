"""Associative polynomial knowledge — Adrien D. Thomas / ProCityHub."""
import json
import sqlite3
from contextlib import closing
from mathematical_reasoning import Conjecture, derive
from knowledge_memory import remember_finding


def normalize(coefficients):
    values = list(coefficients)
    while len(values) > 1 and values[-1] == 0:
        values.pop()
    return tuple(values)


def related_findings(path, conjecture, limit=20):
    """Retrieve by shared nonzero polynomial powers, not semantic truth."""
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("limit must be in [1, 100]")
    target = normalize(conjecture.coefficients)
    powers = {i for i, c in enumerate(target) if c}
    matches = []
    with closing(sqlite3.connect(path)) as db:
        for key, payload in db.execute("SELECT id, payload FROM findings"):
            record = json.loads(payload)
            other = normalize(record["coefficients"])
            overlap = len(powers & {i for i, c in enumerate(other) if c})
            if overlap or other == target:
                matches.append((key, record, overlap, other == target))
    matches.sort(key=lambda row: (-int(row[3]), -row[2], row[0]))
    return tuple(matches[:limit])


def compare_conjectures(left, right, inputs):
    """Examine exact difference of two polynomial expressions."""
    a, b = left.coefficients, right.coefficients
    coefficients = tuple((a[i] if i < len(a) else 0) -
                         (b[i] if i < len(b) else 0)
                         for i in range(max(len(a), len(b))))
    return derive(Conjecture(left.name + " minus " + right.name, coefficients), inputs)


def discover_from_memory(path, conjecture, inputs, limit=20):
    """Persist derived differences with source record links; originals unchanged."""
    samples = tuple(inputs)
    keys = []
    for key, record, _, _ in related_findings(path, conjecture, limit):
        other = Conjecture(record["name"], tuple(record["coefficients"]))
        finding = compare_conjectures(conjecture, other, samples)
        keys.append(remember_finding(path, finding.conjecture, samples,
                                     f"comparison:parent:{key}"))
    return tuple(keys)
