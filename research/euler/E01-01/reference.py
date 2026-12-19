"""Exact scalar reference for the E01-01 common contract."""

from fractions import Fraction
from itertools import product
import json

GRID = tuple(Fraction(i, 4) for i in range(5))
# H, w and absolute lateral offset in mm. Yaw and size errors are zero.
INTERFACES = {"external_A_B": (120, 100, 10), "internal_C": (64, 60, 2)}
OUTCOMES = ("completion", "false_acceptance", "false_refusal", "correct_refusal")


def endpoints(c, r, t):
    """Return normalized clearance at the start and end of the drift interval."""
    return 1 - c, 1 - c - r * t


def evaluate(d0, cases):
    counts = {rule: dict.fromkeys(OUTCOMES, 0) for rule in ("stale", "interval")}
    first_false_acceptance = dict.fromkeys(counts)
    interaction = None
    minimum = None
    contacts = 0
    total = 0
    for c, r, t in cases:
        total += 1
        normalized_min = min(endpoints(c, r, t))
        gap = d0 * normalized_min
        witness = {
            "c": str(c), "r": str(r), "t": str(t),
            "minimum_normalized_clearance": str(normalized_min),
            "minimum_clearance_mm": str(gap),
            "assumed_worst_normalized_clearance": str(1 - c - t),
        }
        if minimum is None or normalized_min < Fraction(minimum["minimum_normalized_clearance"]):
            minimum = witness
        contacts += gap == 0
        feasible = gap > 0
        for rule, accepted in (("stale", d0 > 0), ("interval", 1 - c - t > 0)):
            outcome = {
                (True, True): "completion",
                (True, False): "false_acceptance",
                (False, True): "false_refusal",
                (False, False): "correct_refusal",
            }[accepted, feasible]
            counts[rule][outcome] += 1
            if outcome == "false_acceptance" and first_false_acceptance[rule] is None:
                first_false_acceptance[rule] = witness
        if interaction is None and c < 1 and r * t < 1 and c + r * t >= 1:
            interaction = witness
    return {
        "cases": total,
        "contacts": contacts,
        "counts": counts,
        "first_false_acceptance": first_false_acceptance,
        "first_interaction": interaction,
        "worst_case": minimum,
    }


def results():
    return {
        name: {
            "initial_clearance_mm": d0,
            "grid": evaluate(d0, product(GRID, repeat=3)),
            "rate_bound_challenge": evaluate(
                d0, ((c, Fraction(2), t) for c, t in product(GRID, repeat=2))
            ),
        }
        for name, (half_channel, half_insert, offset) in INTERFACES.items()
        for d0 in (half_channel - half_insert - offset,)
    }


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
