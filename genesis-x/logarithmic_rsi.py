"""Equivalent log-space candidate mathematics — Adrien D. Thomas / ProCityHub."""
import math
from brain import ALPHA, BETA


def positive(*values):
    if not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("Finite positive inputs required")


def log_coherence(o, a, b):
    positive(o, a, b)
    return math.fsum((math.log(o), ALPHA * math.log(a), BETA * math.log(b)))


def log_candidate(s, l):
    if not all(math.isfinite(v) for v in (s, l)):
        raise ValueError("Finite logarithmic inputs required")
    return math.fsum((BETA * s, ALPHA * l))


def log_update(s, l, *, verified):
    if not math.isfinite(s):
        raise ValueError("Finite prior required")
    return log_candidate(s, l) if verified is True else s


def direct_coherence(o, a, b):
    positive(o, a, b)
    return o * a ** ALPHA * b ** BETA
