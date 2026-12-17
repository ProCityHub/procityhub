"""Bounded theoretical cognitive cycle — Adrien D. Thomas / ProCityHub."""
from dataclasses import dataclass
from cognition import compare
from discovery import fibonacci_alternatives


@dataclass(frozen=True)
class CycleResult:
    recalled_id: int
    candidate_ids: tuple[int, ...]
    log_ratio: float


def cognitive_cycle(memory, recalled_id: int, count: int) -> CycleResult:
    """Recall, discover, simulate, compare and preserve theoretical candidates.

    A recalled candidate is a theoretical starting point, not verified RSI.
    Each invocation is finite and has no external action authority.
    """
    recalled = memory.recall(recalled_id)
    forward, reverse = fibonacci_alternatives(recalled.proposed, count)
    difference = compare(forward, reverse)
    ids = memory.remember_many((step, f"cycle:{recalled_id}:{trajectory.label}:{index}")
                for trajectory in (forward, reverse)
                for index, step in enumerate(trajectory.steps))
    return CycleResult(recalled_id, ids, difference)


def knowledge_cycle(memory, recalled_id, count, knowledge_path, conjectures, inputs):
    """Extend a finite candidate cycle with separately persisted exact findings."""
    from knowledge_memory import remember_finding
    samples = tuple(inputs)
    result = cognitive_cycle(memory, recalled_id, count)
    keys = tuple(remember_finding(knowledge_path, conjecture, samples,
                                 f"candidate-cycle:{recalled_id}")
                 for conjecture in conjectures)
    return result, keys
