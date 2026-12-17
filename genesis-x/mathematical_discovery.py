"""Mathematical discovery prototype — Adrien D. Thomas / ProCityHub."""
from dataclasses import dataclass
import math
from cognition import simulate
from discovery import fibonacci_alternatives


def primes(count):
    if type(count) is not int or not 1 <= count <= 64:
        raise ValueError("count must be an integer in [1, 64]")
    values = []
    n = 2
    while len(values) < count:
        if all(n % p for p in values if p <= math.isqrt(n)):
            values.append(n)
        n += 1
    return tuple(values)


@dataclass(frozen=True)
class IdentityCheck:
    name: str
    left: int
    right: int

    @property
    def holds(self):
        return self.left == self.right


def identities():
    return (IdentityCheck("triangular_36", sum(range(1, 37)), 666),
            IdentityCheck("seven_prime_squares", sum(p*p for p in primes(7)), 666))


def explore_relationships(memory, parent_id, count):
    """Generate bounded theoretical paths; source records preserve parent links."""
    p = primes(count + 1) if count < 64 else primes(64)
    parent = memory.recall(parent_id)
    paths = fibonacci_alternatives(parent.proposed, count)
    ratios = [(1.0, a/b, b/a) for a, b in zip(p, p[1:])]
    paths += (simulate("prime-ratios", parent.proposed, ratios),)
    return tuple(memory.remember(step, f"relationship:{parent_id}:{path.label}:{i}")
                 for path in paths for i, step in enumerate(path.steps))
