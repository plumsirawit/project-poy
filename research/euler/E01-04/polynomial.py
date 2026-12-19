"""Exact E01-03 wall clearance and certified contact classification."""
from fractions import Fraction as F
from itertools import product
import json

# Polynomials are ascending rational coefficients.
def trim(p):
    p = list(map(F, p))
    while p and not p[-1]:
        p.pop()
    return p


def add(p, q):
    return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0)
                 for i in range(max(len(p), len(q)))])


def scale(p, k):
    return trim([k * v for v in p])


def mul(p, q):
    result = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            result[i + j] += a * b
    return trim(result)


def value(p, x):
    total = F(0)
    for v in reversed(p):
        total = total * x + v
    return total


def remainder(p, q):
    p = p[:]
    while p and len(p) >= len(q):
        k = p[-1] / q[-1]
        i = len(p) - len(q)
        for j, v in enumerate(q):
            p[i + j] -= k * v
        p = trim(p)
    return p


def sturm(p):
    derivative = trim([i * p[i] for i in range(1, len(p))])
    chain = [p]
    if derivative:
        chain.append(derivative)
        while len(chain[-1]) > 1:
            nxt = scale(remainder(chain[-2], chain[-1]), -1)
            if not nxt:
                break
            chain.append(nxt)
    return chain


def variations(chain, u):
    signs = [v > 0 for p in chain if (v := value(p, u))]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def contact(p, lo, hi):
    """Certify nonpositive clearance, including even-multiplicity roots."""
    if value(p, lo) <= 0:
        return {"point": str(lo), "numerator": str(value(p, lo))}
    if value(p, hi) <= 0:
        return {"point": str(hi), "numerator": str(value(p, hi))}
    if lo == hi:
        return None
    chain = sturm(p)
    roots = variations(chain, lo) - variations(chain, hi)
    if not roots:
        return None
    # Isolate a root by preserving a positive root count through bisection.
    for _ in range(14):
        mid = (lo + hi) / 2
        if value(p, mid) == 0:
            return {"point": str(mid), "numerator": "0"}
        if variations(chain, lo) - variations(chain, mid):
            hi = mid
        else:
            lo = mid
    return {"root_interval": [str(lo), str(hi)],
            "distinct_roots": variations(chain, lo) - variations(chain, hi)}


