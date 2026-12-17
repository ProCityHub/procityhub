import math
from body_interface import evaluate_envelope


def test_mathematical_envelope():
    result = evaluate_envelope({"request_id": "test", "operation": "mathematical_exploration",
                                "inputs": {"O": 1, "A": 2, "B": 2, "R": 1}})
    assert result["status"] == "THEORETICAL"
    assert result["request_id"] == "test"
    assert math.isclose(result["output"]["coherence"], 2)


def test_unsupported_and_invalid():
    assert evaluate_envelope({"operation": "external_action"})["status"] == "NOT_IMPLEMENTED"
    assert evaluate_envelope({"operation": "mathematical_exploration"})["status"] == "INVALID_INPUT"
