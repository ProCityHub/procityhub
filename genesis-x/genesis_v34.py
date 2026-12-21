"""V29–V34 local experiment. Creator and conceptual architect: Adrien D. Thomas."""
import argparse
import json
import random
import sqlite3
import tempfile
import time
from contextlib import closing
from pathlib import Path

from garvis.heartbeat_kernel import (
    CycleStatus, HeartbeatKernel, PredictionWitnessLedger, SideEffectQueue,
)

CREATOR = "Adrien D. Thomas"
RULES = {
    "identity": list,
    "sort": sorted,
    "reverse": lambda xs: xs[::-1],
    "count": lambda xs: [len(xs)],
    "increment": lambda xs: [x + 1 for x in xs],
    "bytes": lambda xs: [sum(len(str(x)) + 1 for x in xs)],
}


def measure(task, xs):
    """V29. Independent implementations receive only the task and raw input."""
    if task == "bytes":
        with tempfile.TemporaryFile() as stream:
            for x in xs:
                stream.write(("%d\n" % x).encode("ascii"))
            stream.flush()
            return [stream.seek(0, 2)]
    queries = {
        "compose": "SELECT x+1 FROM sample ORDER BY x",
        "sort": "SELECT x FROM sample ORDER BY x",
        "count": "SELECT count(*) FROM sample",
        "increment": "SELECT x+1 FROM sample ORDER BY rowid",
    }
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE sample(x INTEGER)")
        db.executemany("INSERT INTO sample VALUES (?)", ((x,) for x in xs))
        return [v for v, in db.execute(queries[task])]


def apply(rule, xs):
    for name in rule.split("|"):
        xs = RULES[name](xs)
    return xs


def strict_gain(before, after):
    return bool(before) and len(before) == len(after) and sum(after) > sum(before)


class Lab:
    def __init__(self, root):
        root.mkdir(parents=True, exist_ok=True)
        self.ledger = PredictionWitnessLedger(root / "predictions.sqlite")
        self.queue = SideEffectQueue(root / "queue.sqlite")
        self.kernel = HeartbeatKernel(self.ledger, self.queue)
        self.db = sqlite3.connect(root / "observations.sqlite")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS events(
                cycle TEXT PRIMARY KEY, creator TEXT, phase TEXT, pre TEXT,
                post TEXT, verdict TEXT, error TEXT, witness TEXT);
            CREATE TABLE IF NOT EXISTS knowledge(
                fact TEXT PRIMARY KEY, occurrences INTEGER);
        """)

    def close(self):
        self.db.close()
        self.ledger.close()
        self.queue.close()

    def cycle(self, phase, task, xs, rule, sensor=measure):
        def act(proposal):
            values = sensor(proposal["task"], proposal["xs"])
            return dict(values=values, at_ns=time.time_ns(),
                        source="temporary-file" if task == "bytes" else "SQLite")

        def verify(pre, post, prediction):
            values = post["values"]
            valid = (type(values) is list and all(type(v) is int for v in values)
                     and len(values) == (1 if task in ("count", "bytes") else len(xs)))
            verdict = "AMBIGUOUS" if not valid else (
                "VERIFIED" if prediction["values"] == values else "FAILED")
            return dict(verdict=verdict, contradictions=[] if verdict == "VERIFIED"
                        else [{"verdict": verdict}])

        def learn(state):
            verdict = state.verification.get("verdict", "FAILED")
            with self.db:
                self.db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?)", (
                    state.cycle_id, CREATOR, phase, json.dumps(state.raw_pre),
                    json.dumps(state.raw_post), verdict, str(state.error),
                    state.prediction_sha256))
                if (phase == "train" and state.status == CycleStatus.COMPLETED
                        and verdict == "VERIFIED" and not state.contradictions):
                    fact = json.dumps([task, xs, state.raw_post["values"]])
                    self.db.execute("""INSERT INTO knowledge VALUES (?,1)
                        ON CONFLICT(fact) DO UPDATE SET occurrences=occurrences+1""", (fact,))

        return self.kernel.run_cycle(
            observe=lambda: dict(task=task, xs=xs, at_ns=time.time_ns(), source=phase),
            predict=lambda pre: dict(rule=rule, values=apply(rule, pre["xs"]),
                                     at_ns=time.time_ns(), source="Python"),
            propose=lambda pre, prediction: dict(task=pre["task"], xs=pre["xs"]),
            plan=lambda *args: {"operation": "local measurement"},
            is_protected=lambda proposal: False,  # fixed, local-only operations
            execute_internal=act, verify=verify, learn=learn,
            diff=lambda pred, post: {"match": pred["values"] == post["values"]},
            provenance={"creator": CREATOR, "scope": "synthetic experiment"})

    def reusable(self, task, rule):
        facts = self.db.execute("SELECT fact FROM knowledge")
        matches = 0
        for (fact,) in facts:
            name, xs, values = json.loads(fact)
            if name == task:
                if apply(rule, xs) != values:
                    return False
                matches += 1
        return matches >= 2

    def assess(self, phase, task, cases, rule):
        scores = []
        for xs in cases:
            state = self.cycle(phase, task, xs, rule)
            verdict = state.verification.get("verdict")
            if state.status != CycleStatus.COMPLETED or verdict not in ("VERIFIED", "FAILED"):
                raise RuntimeError("Incomplete observation, evaluation stopped")
            scores.append(verdict == "VERIFIED")
        return scores


def evaluate(root, seed):
    # A new directory isolates holdouts from prior runs.
    root.mkdir(parents=True, exist_ok=False)
    rng = random.Random(seed)
    lab = Lab(root)
    report = dict(creator=CREATOR, seed=seed, rsi=None, tasks={},
                  scope="synthetic, fixed rule library, no independent certification")
    try:
        retained = []
        for task in ("sort", "count", "increment", "bytes", "compose"):
            # Disjoint lengths, held-out inputs include negative values.
            def cases(start, stop, n, low):
                return [[rng.randrange(low, 20) for _ in range(rng.randrange(start, stop))]
                        for _ in range(n)]
            train = cases(2, 6, 8, 0)
            validation = cases(6, 9, 8, 0)
            test = cases(9, 20, 24, -50)
            pool = list(RULES)
            if task == "compose":
                reuse = [r for name, r in retained if lab.reusable(name, r)]
                pool.extend(a + "|" + b for a in reuse for b in reuse if a != b)
            scores = {r: sum(lab.assess("train", task, train, r)) for r in pool}
            candidate = max(scores, key=scores.get)
            old = lab.assess("validation", task, validation, "identity")
            new = lab.assess("validation", task, validation, candidate)
            selected = candidate if strict_gain(old, new) else "identity"
            if selected != "identity":
                retained.append((task, selected))
            with (root / "policy.jsonl").open("a") as out:
                out.write(json.dumps([task, selected, scores, old, new]) + "\n")
            primitive = max(RULES, key=scores.get)
            control = lab.assess("control", task, test, primitive)
            before = lab.assess("test", task, test, "identity")
            after = lab.assess("test", task, test, selected)
            report["tasks"][task] = dict(rule=selected, primitive=sum(control), baseline=sum(before),
                                         selected=sum(after), total=len(test))
        report["facts"], report["verified_train_occurrences"] = lab.db.execute(
            "SELECT count(*),sum(occurrences) FROM knowledge").fetchone()
        report["cycles"] = lab.db.execute("SELECT count(*) FROM events").fetchone()[0]
        (root / "report.json").write_text(json.dumps(report, indent=2))
        return report
    finally:
        lab.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.directory, args.seed), indent=2))
