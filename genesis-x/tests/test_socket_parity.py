import json
import math
import subprocess
from pathlib import Path

from body_interface import evaluate_envelope, remember_envelope
from mathematical_memory import MathematicalMemory


def test_socket_parity():
    root = Path(__file__).resolve().parents[2]
    source = root / "garvis-body/src/modules/brainAdapter.js"
    cases = [{"operation": "mathematical_exploration",
              "inputs": dict(zip(("O", "A", "B", "R"), values))}
             for values in [(1, 1, 1, 1), (2, 2, 2, 1), (.2, 3, 7, .4),
                            (1, 1e-100, 1e100, 2), (0, 1, 1, 1)]]
    script = """
import {readFileSync} from 'node:fs';
const source = readFileSync(process.argv[1]);
const {think} = await import('data:text/javascript;base64,' + source.toString('base64'));
const cases = JSON.parse(readFileSync(0, 'utf8'));
console.log(JSON.stringify(await Promise.all(cases.map(think))));
"""
    actual = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", script, str(source)],
        input=json.dumps(cases), text=True))
    for case, js in zip(cases, actual):
        py = evaluate_envelope(case)
        assert py["status"] == js["status"]
        if py["output"] is not None:
            for key, value in py["output"].items():
                assert math.isclose(value, js["output"][key], rel_tol=1e-12)


def test_explicit_candidate_memory(tmp_path):
    memory = MathematicalMemory(tmp_path / "body.sqlite")
    try:
        result = remember_envelope(
            {"operation": "mathematical_exploration",
             "inputs": {"O": 1, "A": 2, "B": 2, "R": 1}},
            memory, "synthetic socket test")
        assert memory.recall(result["candidate_id"]).coherence == result["output"]["coherence"]
    finally:
        memory.close()
