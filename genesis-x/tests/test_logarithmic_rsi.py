import math
from decimal import Decimal, localcontext
from logarithmic_rsi import log_coherence, log_candidate, log_update


def test_extreme_logarithmic_inputs():
    with localcontext() as ctx:
        ctx.prec = 80
        phi = (1 + Decimal(5).sqrt()) / 2
        for inputs in [(1e308, 1e308, 1e308), (5e-324, 5e-324, 5e-324),
                       (1., 1e308, 5e-324)]:
            o,a,b = map(Decimal.from_float, inputs)
            expected = o.ln() + a.ln()/phi + b.ln()/(phi*phi)
            assert abs(Decimal.from_float(log_coherence(*inputs))-expected) < Decimal("1e-12")


def test_long_candidate_recurrence():
    s = math.log(3)
    l = math.log(7)
    for _ in range(10000):
        s = log_candidate(s, l)
    assert math.isclose(s, l, abs_tol=1e-14)
    assert log_update(s, float("nan"), verified=False) == s
