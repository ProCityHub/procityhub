import math
from cognition import simulate
from logarithmic_rsi import log_coherence, log_candidate


def test_simulation_retains_log_state():
    inputs = [(1., 3., 7.), (2., 1e-100, 1e100)] * 50
    trajectory = simulate("log integration", 3., inputs)
    s = math.log(3.)
    prior = 3.
    for step, values in zip(trajectory.steps, inputs):
        s = log_candidate(s, log_coherence(*values))
        assert step.prior == prior
        assert step.proposed == math.exp(s)
        prior = step.proposed
    assert len(trajectory.steps) == 100
