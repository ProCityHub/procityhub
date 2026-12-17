from discovery import fibonacci_alternatives
from mathematical_memory import MathematicalMemory


def test_fibonacci_candidate_roundtrip(tmp_path):
    forward, reverse = fibonacci_alternatives(1.0, 8)
    assert len(forward.steps) == len(reverse.steps) == 8
    assert forward.initial == reverse.initial == 1.0
    path = tmp_path / "candidate.sqlite"
    memory = MathematicalMemory(path)
    try:
        key = memory.remember(forward.steps[-1], "theoretical Fibonacci simulation")
    finally:
        memory.close()
    memory = MathematicalMemory(path)
    try:
        assert memory.recall(key) == forward.steps[-1]
    finally:
        memory.close()
