"""Local verification for Adrien D. Thomas's Genesis X V29–V34 experiment."""
import hashlib
import json
import math
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from brain import canonical_lattice_score, rsi_update
from garvis.article_xix_math import lattice_c, rsi_transition
from genesis_v34 import CREATOR, Lab, strict_gain


class Checks(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.lab = Lab(Path(root.name))
        self.addCleanup(self.lab.close)

    def test_freeze_and_failure(self):
        def sensor(task, xs):
            self.assertEqual(self.lab.ledger.db.execute(
                "SELECT count(*) FROM frozen_predictions").fetchone()[0], 1)
            raise OSError("offline")
        state = self.lab.cycle("train", "sort", [2, 1], "sort", sensor)
        self.assertEqual(state.error["type"], "OSError")
        self.assertEqual(self.lab.db.execute("SELECT verdict FROM events").fetchone()[0], "FAILED")
        self.assertFalse(self.lab.db.execute("SELECT * FROM knowledge").fetchall())

    def test_ambiguity_and_mismatch(self):
        for value in (None, [True], [], [99]):
            state = self.lab.cycle("train", "count", [1], "count", lambda *_: value)
            self.assertEqual(state.verification["verdict"],
                             "FAILED" if value == [99] else "AMBIGUOUS")
        self.assertFalse(self.lab.db.execute("SELECT * FROM knowledge").fetchall())

    def test_consolidate(self):
        for phase in ("train", "train", "test"):
            self.lab.cycle(phase, "count", [1], "count")
        self.assertEqual(self.lab.db.execute("SELECT occurrences FROM knowledge").fetchall(), [(2,)])
        self.assertEqual(self.lab.db.execute("SELECT count(*) FROM events").fetchone()[0], 3)

    def test_gain(self):
        self.assertFalse(strict_gain([1], [1]))
        self.assertFalse(strict_gain([1], [0]))
        self.assertFalse(strict_gain([], [1]))
        self.assertTrue(strict_gain([0], [1]))

    def test_math_contract(self):
        # Explicit synthetic fixtures only. No production R0.
        c = lattice_c(0.9, 0.5, 0.52)
        self.assertTrue(math.isclose(c, canonical_lattice_score(0.9, 0.5, 0.52)))
        for verdict in ("VERIFIED", "AMBIGUOUS", "FAILED"):
            transition = rsi_transition(2.0, c, verdict)
            self.assertTrue(math.isclose(transition.next_state, rsi_update(
                2.0, c, verified=verdict == "VERIFIED")))


def audit(root):
    """Re-score stored observations without importing the training oracle."""
    if not __debug__:
        raise RuntimeError("Run checks without -O")
    report = json.loads((root / "report.json").read_text())
    with closing(sqlite3.connect((root / "observations.sqlite").resolve().as_uri()
                                 + "?mode=ro", uri=True)) as db:
        db.execute("ATTACH ? AS p", ((root / "predictions.sqlite").resolve().as_uri()
                                    + "?mode=ro",))
        rows = db.execute("""
            SELECT e.cycle,creator,phase,pre,post,verdict,witness,f.payload_json,
                   t.payload_json,r.payload_json
            FROM events e JOIN p.frozen_predictions f ON f.cycle_id=e.cycle
            JOIN p.cycle_timings t USING(prediction_id)
            JOIN p.results r USING(prediction_id)
            ORDER BY e.rowid""").fetchall()
    assert len(rows) == len({row[0] for row in rows}) == report["cycles"]
    totals = []
    scores = {}
    for _, creator, phase, pre, post, verdict, witness, raw, timing, result in rows:
        assert creator == CREATOR
        assert hashlib.sha256(raw.encode()).hexdigest() == witness
        pre, post, pred = map(json.loads, (pre, post, raw))
        assert pre["at_ns"] <= pred["at_ns"] <= post["at_ns"]
        x, task = pre["xs"], pre["task"]
        expected = {"sort": sorted(x), "count": [len(x)], "increment": [v+1 for v in x],
                    "compose": sorted(v+1 for v in x),
                    "bytes": [len("".join(f"{v}\n" for v in x).encode())]}[task]
        assert post["values"] == expected
        assert (verdict == "VERIFIED") == (expected == pred["values"])
        assert json.loads(result)["verification"]["verdict"] == verdict
        times = json.loads(timing)["latency_ns"]
        assert all(times[k] >= 0 for k in ("RAW_PRE", "PREDICT", "ACT", "RAW_POST_CAPTURE",
                                          "DIFF", "VERIFY", "LEARN_CALLBACK"))
        totals.append(times["TOTAL"])
        if phase in ("test", "control"):
            key = "primitive" if phase == "control" else (
                "baseline" if len(scores.setdefault(task, [])) < 24 else "selected")
            if phase == "test":
                scores[task].append((key, x, verdict, pred["rule"]))
            else:
                scores.setdefault(task + "_control", []).append((key, x, verdict, pred["rule"]))
    assert set(report["tasks"]) == {"sort", "count", "increment", "bytes", "compose"}
    for task, metrics in report["tasks"].items():
        trials = scores[task]
        control = scores[task + "_control"]
        assert len(trials) == 48 and len(control) == metrics["total"] == 24
        assert [t[1] for t in trials[:24]] == [t[1] for t in trials[24:]] == [t[1] for t in control]
        assert all(t[3] == "identity" for t in trials[:24])
        assert all(t[3] == metrics["rule"] for t in trials[24:])
        for group in (trials[:24], trials[24:], control):
            assert sum(t[2] == "VERIFIED" for t in group) == metrics[group[0][0]]
    print("Replayed", len(rows), "cycles. Mean heartbeat ns", sum(totals)//len(totals))


if __name__ == "__main__":
    if len(sys.argv) == 2:
        audit(Path(sys.argv.pop()))
    unittest.main()
