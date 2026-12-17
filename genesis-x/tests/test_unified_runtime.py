from cognition import explore
from mathematical_memory import MathematicalMemory
from knowledge_memory import recall_finding
from unified_runtime import theoretical_heartbeat


def test_unified_theoretical_heartbeat(tmp_path):
    memory = MathematicalMemory(tmp_path / "candidate.sqlite")
    path = tmp_path / "knowledge.sqlite"
    try:
        seed = explore(1, 2, 2, 1)
        key = memory.remember(seed, "synthetic seed")
        result = theoretical_heartbeat(memory, key, path, 2, 1.0)
        assert tuple(stage for stage, _ in result.latency_ns) == (
            "RAW_PRE", "PREDICT", "ACT", "RAW_POST", "DIFF", "VERIFY", "LEARN")
        assert sum(ns for _, ns in result.latency_ns) == result.total_ns
        assert result.prediction == seed
        assert result.observed_coherence is None
        assert result.difference is None
        assert not result.verified
        assert result.resulting_rsi == 1.0
        assert len(result.candidate_ids) == 10
        assert recall_finding(path, result.finding_ids[0])["kind"] == "counterexample"
        assert memory.recall(key) == seed
    finally:
        memory.close()
