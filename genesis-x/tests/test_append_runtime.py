from benchmark_append_scaling import benchmark

def test_integrated_append_heartbeat_smoke():
    report=benchmark(3)
    assert len(report["cycles"])==3
    assert all(len(row["stage_ns"])==7 for row in report["cycles"])
    checkpoint=report["checkpoints"][-1]
    assert checkpoint["cycle"]==3
    assert checkpoint["knowledge"]["occurrences"]>0
    assert checkpoint["knowledge"]["unique_payloads"]>0
