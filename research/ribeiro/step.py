"""Run the frozen Ribeiro E01-01 scalar verification with Python 3.10+."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
import json


STEPS = (Q(1, 4), Q(1, 7), Q(1, 16), Q(1, 64))
OUTCOMES = (
    "completion", "false_acceptance", "false_refusal", "correct_refusal"
)


def trace(initial, rate, age, step, cast):
    # Use rational timestamps even in the floating-point gap replay so that
    # drift in timestamps cannot obscure the error from gap accumulation.
    gap = cast(initial)
    time = Q(0)
    first_contact = time if gap <= 0 else None
    while time < age:
        delta = min(step, age - time)
        gap -= cast(rate) * cast(delta)
        time += delta
        if first_contact is None and gap <= 0:
            first_contact = time
    return gap, first_contact


def outcome(accept, feasible):
    if accept:
        return "completion" if feasible else "false_acceptance"
    return "false_refusal" if feasible else "correct_refusal"


def witness(case, minimum):
    return {"c_r_t": [str(value) for value in case], "minimum_normalized": str(minimum)}


def analyze(cases, d0, steps=STEPS):
    counts = {rule: Counter(dict.fromkeys(OUTCOMES, 0)) for rule in ("stale", "interval")}
    first = {}
    signs = Counter(dict.fromkeys(("positive", "zero", "negative"), 0))
    refinement = {
        str(step): {
            "max_exact_minimum_error": Q(0),
            "max_sampled_contact_delay": Q(0),
            "worst_sampled_contact": None,
            "binary64_max_minimum_error": 0.0,
            "binary64_feasibility_disagreements": 0,
            "first_binary64_disagreement": None,
        }
        for step in steps
    }
    worst_accepted = {}

    for case in cases:
        compliance, rate, age = case
        initial = 1 - compliance
        endpoint = initial - rate * age
        accepted = {"stale": d0 > 0, "interval": initial - age > 0}
        true_contact = None
        if endpoint <= 0:
            true_contact = Q(0) if initial == 0 else initial / rate

        for step in steps:
            row = refinement[str(step)]
            minimum, sampled = trace(initial, rate, age, step, Q)
            error = abs(minimum - endpoint)
            row["max_exact_minimum_error"] = max(row["max_exact_minimum_error"], error)
            if error or (sampled is None) != (true_contact is None):
                raise RuntimeError(f"oracle mismatch: {case}, step={step}, min={minimum}, endpoint={endpoint}")
            if sampled is not None:
                delay = sampled - true_contact
                if not 0 <= delay <= step:
                    raise RuntimeError(f"invalid sampled contact: {case}, step={step}")
                if delay > row["max_sampled_contact_delay"]:
                    row["max_sampled_contact_delay"] = delay
                    row["worst_sampled_contact"] = {
                        **witness(case, minimum),
                        "crossing": str(true_contact),
                        "sampled": str(sampled),
                    }

            float_minimum, float_contact = trace(initial, rate, age, step, float)
            row["binary64_max_minimum_error"] = max(
                row["binary64_max_minimum_error"], abs(float_minimum - float(endpoint))
            )
            if (float_contact is None) != (sampled is None):
                row["binary64_feasibility_disagreements"] += 1
                if row["first_binary64_disagreement"] is None:
                    row["first_binary64_disagreement"] = {
                        **witness(case, minimum), "binary64_minimum": float_minimum
                    }

        feasible = minimum > 0
        sign = "zero" if minimum == 0 else ("positive" if feasible else "negative")
        signs[sign] += 1
        first.setdefault(sign, witness(case, minimum))
        if not feasible and compliance < 1 and rate * age < 1:
            first.setdefault("interaction", witness(case, minimum))

        for rule, accept in accepted.items():
            result = outcome(accept, feasible)
            counts[rule][result] += 1
            if result.startswith("false_"):
                first.setdefault(f"{rule}_{result}", witness(case, minimum))
            if accept and (rule not in worst_accepted or minimum < worst_accepted[rule][1]):
                worst_accepted[rule] = (case, minimum)

    return {
        "trials": sum(signs.values()),
        "minimum_signs": signs,
        "counts": counts,
        "first_witnesses": first,
        "worst_accepted": {
            rule: {**witness(case, minimum), "minimum_mm": str(d0 * minimum)}
            for rule, (case, minimum) in worst_accepted.items()
        },
        "time_refinement": refinement,
    }


def levels(divisions):
    return [Q(i, divisions) for i in range(divisions + 1)]


def main():
    grid = levels(4)
    result = {"external_AB": {}, "internal_C": {}}
    for interface, d0 in (("external_AB", 10), ("internal_C", 2)):
        result[interface] = {
            "initial_gap_mm": d0,
            "common_grid": analyze(product(grid, repeat=3), d0),
            "rate_fault": analyze(product(grid, [Q(2)], grid), d0),
            "input_refinement": {
                str(n): analyze(product(levels(n), repeat=3), d0, steps=(Q(1, 7),))
                for n in (8, 16)
            },
            "contact_probe": analyze(
                [(Q(1, 4), Q(1), Q(3, 4) + delta) for delta in (Q(-1, 1024), Q(0), Q(1, 1024))], d0
            ),
        }
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
