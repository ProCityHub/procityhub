from mathematical_reasoning import Conjecture
from knowledge_memory import remember_finding, recall_finding
from associative_knowledge import related_findings, compare_conjectures, discover_from_memory


def test_associative_discovery_preserves_original(tmp_path):
    path = tmp_path / "knowledge.sqlite"
    a = Conjecture("a", (0, -1, 1))
    b = Conjecture("b", (0, -1, 1, 0))
    key = remember_finding(path, a, [2], "synthetic")
    original = recall_finding(path, key)
    assert related_findings(path, b)[0][0] == key
    assert compare_conjectures(a, b, [2]).identically_zero
    children = discover_from_memory(path, b, [2])
    assert len(children) == 1
    assert recall_finding(path, children[0])["kind"] == "identity"
    assert recall_finding(path, key) == original


def test_difference_counterexample():
    result = compare_conjectures(Conjecture("x", (0, 1)),
                                 Conjecture("square", (0, 0, 1)), [1, 2])
    assert result.counterexamples == (2,)
