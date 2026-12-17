from cognition import explore
from mathematical_memory import MathematicalMemory
from mathematical_discovery import primes, identities, IdentityCheck, explore_relationships


def test_exact_identities_and_contradiction():
    assert primes(7) == (2, 3, 5, 7, 11, 13, 17)
    assert all(check.holds for check in identities())
    assert not IdentityCheck("false", 665, 666).holds


def test_relationship_memory(tmp_path):
    memory = MathematicalMemory(tmp_path / "relationships.sqlite")
    try:
        parent = explore(1, 2, 2, 1)
        key = memory.remember(parent, "synthetic parent")
        children = explore_relationships(memory, key, 7)
        assert len(children) == 21
        assert memory.recall(children[0]).prior == parent.proposed
        assert memory.recall(key) == parent
    finally:
        memory.close()
