"""Supplemental arithmetic diagnostic after the frozen grid run."""
from fractions import Fraction as F
from itertools import product
import json
from math import inf, nextafter

from sweep import GRID, STEPS, sweep


def main():
    # Algebraically expanded evaluation of the same sweep samples.
    disagreements = {}
    for n in STEPS:
        count = 0
        first = None
        for c, r, a, length in product(GRID, repeat=4):
            for i in range(n+1):
                u = F(i, n)
                f = float(u)
                exact = sweep(c, r, a, u)
                expanded = 1-float(c)-(float(r)+4*float(a))*f+4*float(a)*f*f
                if (exact > 0) != (expanded > 0):
                    count += 1
                    if first is None:
                        first = dict(c_r_a_L=list(map(str, (c, r, a, length))),
                                     u=str(u), exact=str(exact), expanded=expanded)
        disagreements[n] = dict(count=count, first=first)

    # Adjacent representable times around the first tangency, outside the
    # prescribed sampling grids. The stored binary64 time is the exact input.
    probe = []
    for u in (nextafter(0.5, 0), 0.5, nextafter(0.5, inf)):
        exact = sweep(F(0), F(0), F(1), F(u))
        original = sweep(0., 0., 1., u)
        squared = (2*u-1)**2
        probe.append(dict(u_hex=u.hex(), exact=str(exact),
                          original=original, squared=squared,
                          original_positive=original > 0,
                          exact_positive=exact > 0))
    print(json.dumps(dict(expanded_grid_disagreements=disagreements,
                          adjacent_tangency_probe=probe), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
