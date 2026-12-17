"""Local stdin/stdout mathematical socket — Adrien D. Thomas / ProCityHub."""
import json
import sys
from body_interface import evaluate_envelope


def main():
    envelope = json.loads(sys.stdin.readline(65536))
    if not isinstance(envelope, dict):
        raise ValueError("Expected object")
    print(json.dumps(evaluate_envelope(envelope), allow_nan=False))


if __name__ == "__main__":
    main()
