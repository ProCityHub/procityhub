from cognition import explore
from cognitive_cycle import knowledge_cycle
from mathematical_memory import MathematicalMemory
from mathematical_reasoning import Conjecture, scaling_conjectures
from knowledge_memory import recall_finding


def test_knowledge_cycle(tmp_path):
    path = tmp_path / "knowledge.sqlite"
    memory = MathematicalMemory(tmp_path / "candidates.sqlite")
    try:
        seed = memory.remember(explore(1, 2, 2, 1), "synthetic seed")
        linear, quadratic = scaling_conjectures()
        unresolved = Conjecture("finite agreement", (-2, 1))
        cycle, keys = knowledge_cycle(memory, seed, 2, path,
                                      (linear, quadratic, unresolved), [2])
        assert len(cycle.candidate_ids) == 4
        records = [recall_finding(path, key) for key in keys]
        assert [r["kind"] for r in records] == ["counterexample", "identity", "unresolved"]
        assert records[0]["counterexamples"] == ["2"]
        assert records[2]["samples"] == [["2", "0"]]
        assert memory.recall(seed).prior == 1
    finally:
        memory.close()
