"""E01-02 exact piecewise sweep and stopping clearance."""
from fractions import Fraction as F
from itertools import product
import json

GRID = tuple(F(i, 4) for i in range(5))


def gap(c, r, a, u):
    if u <= 1:
        return 1 - c - r * u - 4 * a * u * (1 - u)
    return 1 - c - r * u


def minima(c, r, a, delay):
    candidates = [F(0), F(1)]
    if a > 0:
        vertex = (r + 4 * a) / (8 * a)
        if 0 < vertex < 1:
            candidates.append(vertex)
    sweep = min((gap(c, r, a, u), u) for u in candidates)
    # Post-sweep derivative is -r <= 0. Include stop even when delay is zero.
    through_stop = min(sweep, (gap(c, r, a, 1 + delay), 1 + delay))
    return sweep, through_stop


def evaluate(initial):
    counts = dict(completion=0, false_acceptance_sweep=0,
                  false_acceptance_after_sweep=0, false_refusal=0, correct_refusal=0)
    witnesses = dict.fromkeys(counts)
    worst = None
    for c, r, a, delay in product(GRID, repeat=4):
        sweep, stop = minima(c, r, a, delay)
        accepted = gap(c, r, a, F(0)) > 0 and gap(c, r, a, F(1)) > 0
        feasible = stop[0] > 0
        result = dict(c=str(c), r=str(r), a=str(a), L=str(delay),
                      start=str(gap(c, r, a, F(0))), end=str(gap(c, r, a, F(1))),
                      sweep_min=str(sweep[0]), sweep_min_u=str(sweep[1]),
                      stop_min=str(stop[0]), stop_min_u=str(stop[1]),
                      minimum_mm=str(initial * stop[0]))
        if accepted:
            if feasible:
                outcome = "completion"
            elif sweep[0] <= 0:
                outcome = "false_acceptance_sweep"
            else:
                outcome = "false_acceptance_after_sweep"
        else:
            outcome = "false_refusal" if feasible else "correct_refusal"
        counts[outcome] += 1
        if witnesses[outcome] is None:
            witnesses[outcome] = result
        if worst is None or stop[0] < F(worst["stop_min"]):
            worst = result
    return dict(initial_mm=initial, cases=625, counts=counts,
                first_witnesses=witnesses, worst=worst)


def results():
    return {"external_A_B": evaluate(10), "internal_C": evaluate(2)}


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
