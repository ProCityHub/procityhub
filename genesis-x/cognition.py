"""Isolated mathematical cognition prototype — Adrien D. Thomas / ProCityHub.

No external actions, persistent memory writes, or empirical claims.
"""
from dataclasses import dataclass
import math

from brain import canonical_lattice_score, rsi_candidate, rsi_update


@dataclass(frozen=True)
class Candidate:
    observer: float
    actor: float
    bridge: float
    coherence: float
    prior: float
    proposed: float


def explore(O: float, A: float, B: float, R: float) -> Candidate:
    """Explore a positive mathematical state without empirical prerequisites."""
    if not all(math.isfinite(v) and v > 0 for v in (O, A, B, R)):
        raise ValueError("Positive finite inputs required")
    C = canonical_lattice_score(O, A, B)
    return Candidate(O, A, B, C, R, rsi_candidate(R, C))


def learn(candidate: Candidate, observed_C: float, *, verified: bool) -> float:
    """Pure calculation from independently supplied observed coherence.

    Caller owns evidence verification; this function does not verify evidence.
    """
    return rsi_update(candidate.prior, observed_C, verified=verified)


@dataclass(frozen=True)
class Simulation:
    """A theoretical trajectory, never a verified memory record."""
    label: str
    initial: float
    steps: tuple[Candidate, ...]

    @property
    def final(self) -> float:
        return self.steps[-1].proposed if self.steps else self.initial


def simulate(label: str, R: float, inputs) -> Simulation:
    """Propagate candidate RSI through explicitly supplied OAB triples."""
    if not math.isfinite(R) or R <= 0:
        raise ValueError("Positive finite initial RSI required")
    initial = R
    steps = []
    for O, A, B in inputs:
        candidate = explore(O, A, B, R)
        if not math.isfinite(candidate.proposed) or candidate.proposed <= 0:
            raise ValueError("Candidate outside representable positive domain")
        steps.append(candidate)
        R = candidate.proposed
    return Simulation(label, initial, tuple(steps))


def compare(left: Simulation, right: Simulation) -> float:
    """Signed log ratio of theoretical final states, not a truth score."""
    return math.log(left.final) - math.log(right.final)
