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


def test_simulation_matches_closed_form():
    from brain import BETA
    from cognition import simulate

    trajectory = simulate("constant", 1.0, [(1, 2, 2)] * 8)
    assert len(trajectory.steps) == 8
    assert math.isclose(trajectory.final, 2 * (1 / 2) ** (BETA ** 8))
    assert trajectory.initial == 1.0


def test_comparison_and_empty_trajectory():
    from cognition import compare, simulate

    left = simulate("left", 1, [(1, 2, 2)])
    right = simulate("right", 1, [(1, 4, 4)])
    assert compare(left, right) < 0
    assert compare(left, left) == 0
    assert simulate("empty", 1, []).final == 1


def test_reason_and_learning_record():
    from cognition import reason, record_learning

    result = reason("alternatives", 1, [(1, 2, 2)], [(1, 4, 4)])
    assert result.log_ratio < 0
    candidate = result.left.steps[0]
    record = record_learning(candidate, 4, "synthetic test", verified=False)
    assert record.resulting_state == candidate.prior
    assert record.observed_coherence == 4
    assert record.candidate == candidate
    verified = record_learning(candidate, 4, "synthetic test", verified=True)
    assert verified.resulting_state > candidate.proposed
