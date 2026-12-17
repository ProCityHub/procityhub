"""Offline mathematical envelope prototype, Adrien D. Thomas / ProCityHub.

Not connected to the live body. No actions or persistent writes.
"""
from dataclasses import asdict
from cognition import explore


def evaluate_envelope(envelope: dict) -> dict:
    request_id = envelope.get("request_id")
    if envelope.get("operation") != "mathematical_exploration":
        return {"request_id": request_id, "status": "NOT_IMPLEMENTED", "output": None}
    try:
        values = envelope["inputs"]
        candidate = explore(values["O"], values["A"], values["B"], values["R"])
    except (KeyError, TypeError, ValueError, OverflowError):
        return {"request_id": request_id, "status": "INVALID_INPUT", "output": None}
    return {"request_id": request_id, "status": "THEORETICAL",
            "output": asdict(candidate)}


def remember_envelope(envelope: dict, memory, source: str) -> dict:
    """Explicit local candidate persistence; never updates verified RSI."""
    from cognition import Candidate
    result = evaluate_envelope(envelope)
    if result["status"] == "THEORETICAL":
        result["candidate_id"] = memory.remember(Candidate(**result["output"]), source)
    return result


def evaluate_research_cycle(envelope, memory, knowledge_path, journal_path, verified_rsi):
    """Explicit local host invocation; paths and verified state supplied by host."""
    from heartbeat_memory import repeat_heartbeats
    if envelope.get("operation") != "mathematical_research_cycle":
        return {"status": "NOT_IMPLEMENTED", "output": None}
    values = envelope["inputs"]
    keys = repeat_heartbeats(memory, values["parent_id"], knowledge_path,
                             journal_path, values["count"], verified_rsi, values["cycles"])
    return {"request_id": envelope.get("request_id"), "status": "THEORETICAL",
            "output": {"heartbeat_ids": keys}}
