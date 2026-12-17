from knowledge_memory import remember_finding, recall_finding
from mathematical_reasoning import Conjecture
from knowledge_reflection import reflection_cycle, relationship_graph


def test_reflection_preserves_unresolved_and_counterexample(tmp_path):
    path = tmp_path / "reflection.sqlite"
    key = remember_finding(path, Conjecture("x squared minus x", (0, -1, 1)),
                           [0, 1], "synthetic")
    original = recall_finding(path, key)
    child, comparisons = reflection_cycle(path, key, [2])
    assert original["kind"] == "unresolved"
    assert recall_finding(path, child)["kind"] == "counterexample"
    assert recall_finding(path, child)["counterexamples"] == ["2"]
    assert recall_finding(path, key) == original
    assert (key, child, "reflection") in relationship_graph(path)
    assert comparisons
