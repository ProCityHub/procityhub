# The Canonical Lattice Law

## Core Formula

```
C = O¹ · A^(1/φ) · B^(1/φ²)
```

where:
- φ = (1 + √5) / 2 ≈ 1.6180339887... (golden ratio)
- α = 1/φ ≈ 0.6180339887...
- β = 1/φ² ≈ 0.3819660112...
- α + β = 1 (exact)

## The Interference Discriminator

The Genesis X hypothesis proposes that the visibility of two-path interference may follow:

```
V_φ = O · (A^α · B^β + A^β · B^α) / (A + B)
```

This can be rewritten in cosh form:

```
V_φ = [2 · O · √(A·B) / (A + B)] · cosh((α - β)/2 · ln(A/B))
```

which makes the relationship to standard QM explicit:

```
V_φ = V_QM · cosh((α - β)/2 · ln(A/B))
```

## Key Properties

1. **Symmetric paths (A = B):** V_φ = V_QM = O. The models are identical.
2. **Asymmetric paths (A ≠ B):** For O > 0 and A, B > 0, V_φ > V_QM. The models differ.
3. **Extreme asymmetry:** For fixed finite O > 0 and A, B > 0, write r = A/B. Then V_φ = O · (r^α + r^β)/(1 + r) and V_QM = 2 · O · √r/(1 + r). Both tend to zero as r → 0 or ∞, since 0 < β < α < 1. Their ratio V_φ/V_QM = cosh((α − β)/2 · ln r) tends to infinity; this is relative divergence, not unbounded visibility. The absolute difference tends to zero.
4. **No free parameters:** α and β are fixed by the golden ratio. There is nothing to tune.

## Adjudication

Symmetric data cannot discriminate between the models. Only asymmetric-path experimental data can. The status is:

**NOT_EVALUATED** — until authentic asymmetric-path data are tested.

## Engineering Interpretation

The OAB terms (Observer, Actor, Bridge) in the software are an engineering representation for organizing prediction → observation → error. They are not physical claims about the double-slit apparatus itself.

The "Identity Cylinder" is an engineering ledger of prediction error across observations, not a representation of consciousness or ontological identity.
