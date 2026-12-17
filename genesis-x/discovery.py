"""Bounded mathematical hypothesis generation — Adrien D. Thomas / ProCityHub."""
from cognition import simulate


def fibonacci_alternatives(R: float, count: int):
    """Generate theoretical OAB paths using explicit Fibonacci ratios.

    O=1 is an explicit simulation convention, not a measured observer.
    No empirical or physical relationship is asserted.
    """
    if type(count) is not int or not 1 <= count <= 64:
        raise ValueError("count must be an integer in [1, 64]")
    a, b = 1, 1
    forward, reverse = [], []
    for _ in range(count):
        forward.append((1.0, a / b, b / a))
        reverse.append((1.0, b / a, a / b))
        a, b = b, a + b
    return (simulate("fibonacci-forward", R, forward),
            simulate("fibonacci-reverse", R, reverse))
