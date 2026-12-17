from fractions import Fraction
from mathematical_reasoning import Conjecture, derive, scaling_conjectures


def test_scaling_conjectures():
    linear, quadratic = scaling_conjectures()
    failed = derive(linear, [1, 2, 3])
    assert failed.counterexamples == (Fraction(2), Fraction(3))
    assert not failed.identically_zero
    proved = derive(quadratic, [1, 2, 3])
    assert proved.identically_zero
    assert not proved.counterexamples


def test_finite_agreement_is_not_identity():
    result = derive(Conjecture("x squared minus x", (0, -1, 1)), [0, 1])
    assert not result.counterexamples
    assert not result.identically_zero
