import math

from cognition import explore, learn


def test_candidate_does_not_replace_observation():
    candidate = explore(1, 2, 2, 1)
    assert math.isclose(candidate.coherence, 2)
    assert learn(candidate, 4, verified=False) == 1
    assert learn(candidate, 4, verified=True) > candidate.proposed
    assert candidate.prior == 1


def test_exploration_rejects_undefined_inputs():
    import pytest

    with pytest.raises(ValueError):
        explore(0, 1, 1, 1)
