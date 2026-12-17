from decimal import Decimal, localcontext
from brain import canonical_lattice_score, rsi_candidate


def test_independent_decimal_reference():
    with localcontext() as ctx:
        ctx.prec = 80
        phi = (Decimal(1) + Decimal(5).sqrt()) / 2
        alpha, beta = 1 / phi, 1 / (phi * phi)
        for o, a, b, r in [(1., 2., 3., 1.), (.2, 3., 7., .4),
                           (1., 1e-100, 1e100, 2.), (2., 2., 2., 1.)]:
            O, A, B, R = map(Decimal.from_float, (o, a, b, r))
            c = O * A ** alpha * B ** beta
            observed = canonical_lattice_score(o, a, b)
            assert abs(Decimal.from_float(observed) / c - 1) < Decimal("1e-12")
            expected_r = R ** beta * c ** alpha
            actual_r = rsi_candidate(r, observed)
            assert abs(Decimal.from_float(actual_r) / expected_r - 1) < Decimal("1e-12")
