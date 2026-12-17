import math
from cognition import explore
from mathematical_memory import MathematicalMemory
from discovery import fibonacci_alternatives


def test_candidate_survives_reopen(tmp_path):
    path = tmp_path / "memory.sqlite"
    candidate = explore(1, 2, 3, 1)
    memory = MathematicalMemory(path)
    key = memory.remember(candidate, "synthetic")
    memory.close()
    memory = MathematicalMemory(path)
    assert memory.recall(key) == candidate
    memory.close()


def test_fibonacci_alternatives():
    from brain import ALPHA, BETA, PHI
    left, right = fibonacci_alternatives(1, 40)
    assert len(left.steps) == len(right.steps) == 40
    assert math.isclose(left.final, PHI ** (BETA - ALPHA), rel_tol=1e-9)
    assert math.isclose(right.final, PHI ** (ALPHA - BETA), rel_tol=1e-9)
    assert math.isclose(left.final * right.final, 1, rel_tol=1e-12)
