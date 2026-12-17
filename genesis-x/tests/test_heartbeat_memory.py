from cognition import explore
from mathematical_memory import MathematicalMemory
from heartbeat_memory import repeat_heartbeats, recall_heartbeat


def test_durable_repeated_heartbeats(tmp_path):
    memory = MathematicalMemory(tmp_path / "candidate.sqlite")
    journal = tmp_path / "heartbeat.sqlite"
    try:
        seed = explore(1, 2, 2, 1)
        parent = memory.remember(seed, "synthetic seed")
        keys = repeat_heartbeats(memory, parent, tmp_path / "knowledge.sqlite",
                                journal, 2, 1.0, 2)
        assert len(keys) == 2
        for key in keys:
            record = recall_heartbeat(journal, key)
            assert record["resulting_rsi"] == 1.0
            assert record["observed_coherence"] is None
            assert not record["verified"]
            assert len(record["latency_ns"]) == 7
        assert memory.recall(parent) == seed
    finally:
        memory.close()
