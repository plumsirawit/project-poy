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


def numerator(b, d, h, e, side, sweep):
    # |cos yaw|=cos yaw and |sin yaw|=sin yaw on this nonnegative small-angle domain.
    t = trim([0, 4*h, -4*h] if sweep else [-h, h])
    available = trim([F(5, 4) - e - side*b, -side*d])
    # Denominator 1+t^2 is strictly positive; subtract (1-t^2+4t)/(1+t^2).
    return add(add(mul(available, add([1], mul(t, t))), [-1]),
               add(mul(t, t), scale(t, -4)))


def gap(b, d, h, e, u):
    t = 4*h*u*(1-u) if u <= 1 else h*(u-1)
    return F(5, 4) - e - abs(b+d*u) - (1-t*t+4*t)/(1+t*t)


def evaluate_case(b, d, h, delay, e):
    endpoints = [gap(b,d,h,e,u) for u in (F(0), F(1), 1+delay)]
    accepted = min(endpoints) > 0
    first = None
    witness = None
    for phase, lo, hi in (("sweep", F(0), F(1)), ("stop", F(1), 1+delay)):
        for side in (-1, 1):
            poly = numerator(b,d,h,e,side,phase == "sweep")
            proof = contact(poly, lo, hi)
            if proof is not None:
                first = phase
                witness = {"wall": side, "numerator_coefficients": list(map(str, poly)),
                           **proof}
                break
        if first:
            break
    outcome = ("false_acceptance_" + first if accepted and first else
               "completion" if accepted else "correct_refusal_" + first if first
               else "false_refusal")
    return outcome, {"b": str(b), "d": str(d), "h": str(h), "L": str(delay), "e": str(e),
                     "endpoint_gaps": list(map(str, endpoints)), "certificate": witness}


def results():
    values = ((F(-1,8), F(0), F(1,8)),)*2 + (
        (F(0), F(1,32), F(1,16)), (F(0), F(1,2), F(1)), (F(0), F(1,32)))
    counts = dict.fromkeys(("completion", "false_acceptance_sweep", "false_acceptance_stop",
                            "correct_refusal_sweep", "correct_refusal_stop", "false_refusal",
                            "unresolved"), 0)
    first = {}
    for args in product(*values):
        outcome, witness = evaluate_case(*args)
        counts[outcome] += 1
        first.setdefault(outcome, witness)
    return {"cases": sum(counts.values()), "counts": counts, "first_witnesses": first}


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
