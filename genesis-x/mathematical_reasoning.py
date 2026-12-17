"""Finite exact conjecture exploration — Adrien D. Thomas / ProCityHub."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Conjecture:
    name: str
    coefficients: tuple[int, ...]


@dataclass(frozen=True)
class Finding:
    conjecture: Conjecture
    samples: tuple[tuple[Fraction, Fraction], ...]
    counterexamples: tuple[Fraction, ...]
    identically_zero: bool


def derive(conjecture, inputs):
    """Examine a polynomial equality p(x)=0 using exact rational arithmetic.

    Zero coefficients establish the polynomial identity; finite samples alone do not.
    """
    coefficients = conjecture.coefficients
    if not coefficients or len(coefficients) > 64:
        raise ValueError("Expected 1 to 64 coefficients")
    if any(type(c) is not int for c in coefficients):
        raise ValueError("Integer coefficients required")
    samples = []
    for i, value in enumerate(inputs):
        if i >= 256:
            raise ValueError("At most 256 samples per exploration")
        x = Fraction(value)
        y = Fraction(0)
        for coefficient in reversed(coefficients):
            y = y*x + coefficient
        samples.append((x, y))
    return Finding(conjecture, tuple(samples),
                   tuple(x for x, y in samples if y != 0),
                   all(c == 0 for c in coefficients))


def scaling_conjectures():
    """Candidate integer scaling laws for equal positive OAB inputs.

    C(x,x,x)=x^2 follows from alpha+beta=1, not empirical measurement.
    Coefficients represent x^2 minus the proposed scaling law.
    """
    return (Conjecture("joint_degree_one", (0, -1, 1)),
            Conjecture("joint_degree_two", (0, 0, 0)))
