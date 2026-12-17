"""Local mathematical socket — Adrien D. Thomas / ProCityHub."""
import json
import sys
import os
from body_interface import evaluate_envelope
from transactional_runtime import run_transaction


def main():
    envelope = json.loads(sys.stdin.readline(65536))
    if not isinstance(envelope, dict):
        raise ValueError("Expected object")
    if envelope.get("operation") == "mathematical_research_cycle":
        # Explicit host configuration, never a path or verified state from the envelope.
        store = os.environ.get("GARVIS_RESEARCH_STORE")
        prior = os.environ.get("GARVIS_RESEARCH_RSI")
        if not store or prior is None:
            result = {"status": "NOT_CONFIGURED", "output": None}
        else:
            v = envelope["inputs"]
            result = {"status": "THEORETICAL", "request_id": envelope.get("request_id"),
                      "output": run_transaction(store, v["base_id"], v["parent_id"],
                                                v["count"], float(prior), v["cycles"])}
    else:
        result = evaluate_envelope(envelope)
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
