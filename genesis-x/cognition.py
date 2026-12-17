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
    from logarithmic_rsi import log_coherence, log_candidate
    initial = R
    state = math.log(R)
    steps = []
    for O, A, B in inputs:
        coherence_log = log_coherence(O, A, B)
        next_state = log_candidate(state, coherence_log)
        try:
            coherence = math.exp(coherence_log)
            proposed = math.exp(next_state)
        except OverflowError as exc:
            raise ValueError("Candidate outside representable positive domain") from exc
        if not all(math.isfinite(v) and v > 0 for v in (coherence, proposed)):
            raise ValueError("Candidate outside representable positive domain")
        steps.append(Candidate(O, A, B, coherence, R, proposed))
        state, R = next_state, proposed
    return Simulation(label, initial, tuple(steps))


def compare(left: Simulation, right: Simulation) -> float:
    """Signed log ratio of theoretical final states, not a truth score."""
    return math.log(left.final) - math.log(right.final)


@dataclass(frozen=True)
class MathematicalComparison:
    left: Simulation
    right: Simulation
    log_ratio: float


def reason(label: str, R: float, left_inputs, right_inputs) -> MathematicalComparison:
    """Compare supplied hypotheses without interpreting magnitude as truth."""
    left = simulate(label + ":left", R, left_inputs)
    right = simulate(label + ":right", R, right_inputs)
    return MathematicalComparison(left, right, compare(left, right))


@dataclass(frozen=True)
class LearningRecord:
    candidate: Candidate
    observed_coherence: float
    source: str
    verified: bool
    resulting_state: float


def record_learning(candidate: Candidate, observed_C: float, source: str,
                    *, verified: bool) -> LearningRecord:
    """Construct an in-memory record; caller owns verification and persistence."""
    if not isinstance(source, str) or not source.strip():
        raise ValueError("Observation source required")
    if not math.isfinite(observed_C) or observed_C <= 0:
        raise ValueError("Positive finite observed coherence required")
    return LearningRecord(candidate, observed_C, source, verified is True,
                          learn(candidate, observed_C, verified=verified))
