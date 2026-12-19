"""Exact dimensionless sweep and stopping threshold brackets."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from polynomial import add, mul, scale, value, contact

ZERO, ONE = F(0), F(1)
Z = [0, 4, -4]
CAP = F(1, 16)
WIDTH = F(1, 8192)
OFFSETS = (F(-1, 8), ZERO, F(1, 8))
HEIGHTS = (ZERO, F(1, 32), CAP)
LENGTHS = (F(1, 2), ONE)
ALPHAS = (ZERO, F(1, 2))


def walls(b, d, h, L, k, alpha, stop):
    t = add([0, h*L], scale(Z, k)) if stop else scale(Z, h)
    center = [b+d, d*L] if stop else [b, d]
    erosion = scale(mul(Z, t), alpha) if stop else []
    den = add([1], mul(t, t))
    return [add(mul(add(add([F(7, 32)], scale(center, -side)),
                       scale(erosion, -1)), den),
                add(scale(t, -4), scale(mul(t, t), 2)))
            for side in (-1, 1)]


def witness(polys):
    for side, poly in zip((-1, 1), polys):
        proof = contact(poly, ZERO, ONE)
        if proof:
            return dict(wall=side, polynomial=list(map(str, poly)), **proof)
    return None


def bracket(path, alpha):
    def at(k):
        return witness(walls(*path, k, alpha, True))

    lo, hi = ZERO, CAP
    proof = at(lo)
    if proof:
        return dict(status='contact_at_zero', clear_lower=None,
                    contact_upper='0', witness=proof)
    proof = at(hi)
    if not proof:
        return dict(status='clear_through_cap', clear_lower=str(hi),
                    contact_upper=None, witness=None)
    while hi-lo > WIDTH:
        mid = (lo+hi)/2
        hit = at(mid)
        if hit:
            hi, proof = mid, hit
        else:
            lo = mid
    return dict(status='bracketed', clear_lower=str(lo),
                contact_upper=str(hi), witness=proof)


def shift(a, b):
    # At zero, the threshold is exactly zero. A cap-clear case is censored.
    def bounds(row):
        if row['status'] == 'contact_at_zero':
            return ZERO, ZERO
        return F(row['clear_lower']), (F(row['contact_upper'])
                                       if row['contact_upper'] is not None else None)
    al, ah = bounds(a)
    bl, bh = bounds(b)
    return dict(lower=str(max(ZERO, al-bh)) if bh is not None else '0',
                upper=str(ah-bl) if ah is not None else None,
                censored=ah is None or bh is None)


def results():
    rows, pairs, rejected = [], [], []
    for path in product(OFFSETS, OFFSETS, HEIGHTS, LENGTHS):
        key = dict(zip(('b', 'd', 'h', 'L'), map(str, path)))
        sweep = witness(walls(*path, ZERO, ZERO, False))
        final = min(value(p, ONE) for p in walls(*path, ZERO, ZERO, True))
        if sweep or final <= 0:
            rejected.append(dict(**key, sweep_witness=sweep, final_numerator=str(final)))
            continue
        a, b = [dict(**key, alpha=str(alpha), **bracket(path, alpha))
                for alpha in ALPHAS]
        rows.extend([a, b])
        pairs.append(dict(**key, **shift(a, b)))
    return dict(paths=54, retained=len(pairs), rejected=rejected,
                counts=dict(Counter(r['status'] for r in rows)),
                positive_shift_bounds=sum(F(p['lower']) > 0 for p in pairs),
                rows=rows, pairs=pairs)


if __name__ == '__main__':
    print(json.dumps(results(), indent=2))
