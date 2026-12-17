import math
from cognition import explore
from cognitive_cycle import cognitive_cycle
from mathematical_memory import MathematicalMemory


def test_recursive_candidate_cycle(tmp_path):
    path = tmp_path / "cycle.sqlite"
    memory = MathematicalMemory(path)
    try:
        seed = explore(1, 2, 2, 1)
        seed_id = memory.remember(seed, "synthetic seed")
        first = cognitive_cycle(memory, seed_id, 4)
        assert len(first.candidate_ids) == 8
        assert math.isfinite(first.log_ratio)
        assert memory.recall(seed_id) == seed
        next_id = first.candidate_ids[-1]
        prior = memory.recall(next_id).proposed
    finally:
        memory.close()
    memory = MathematicalMemory(path)
    try:
        second = cognitive_cycle(memory, next_id, 2)
        assert len(second.candidate_ids) == 4
        assert memory.recall(second.candidate_ids[0]).prior == prior
        assert memory.recall(seed_id) == seed
    finally:
        memory.close()
