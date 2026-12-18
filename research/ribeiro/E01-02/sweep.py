"""Deterministic synthetic sweep and stopping experiment (standard library only)."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json

GRID = tuple(F(i, 4) for i in range(5))
STEPS = (4, 7, 16, 64)


def sweep(c, r, a, u):
    return 1 - c - r*u - 4*a*u*(1-u)


def stop(c, r, u):
    return 1 - c - r*u


def oracle(c, r, a, length):
    if a:
        vertex = min(F(1), (r + 4*a)/(8*a))
        sweep_min = 1-c - (r+4*a)*vertex + 4*a*vertex**2
    else:
        vertex = F(1)
        sweep_min = 1-c-r
    stop_min = 1-c-r*(1+length)
    phase = ("sweep" if sweep_min <= 0 else
             "after_sweep" if stop_min <= 0 else "clear")
    return sweep_min, stop_min, phase, vertex


def confusion(accept, clear):
    if accept:
        return "correct_accept" if clear else "false_accept"
    return "false_refuse" if clear else "correct_refuse"


def gap(value, d):
    return {"normalized": str(value), "mm": str(d*value)}


def witness(params, d, sweep_min, stop_min, phase, vertex):
    c, r, a, length = params
    return {
        "c_r_a_L": list(map(str, params)),
        "endpoint_gaps": [gap(1-c, d), gap(1-c-r, d)],
        "sweep_min_u": str(vertex),
        "sweep_min": gap(sweep_min, d),
        "stop_min_u": str(1+length),
        "stop_min": gap(stop_min, d),
        "continuous_min": gap(min(sweep_min, stop_min), d),
        "first_contact_phase": phase,
    }


def fixture(d):
    endpoint = Counter()
    endpoint_witnesses = {}
    endpoint_false_phases = Counter()
    truth_counts = Counter()
    worst = None
    summaries = {
        n: {"exact_sample": Counter(), "binary64_sample": Counter(),
            "enclosure": Counter(), "sample_false_accept_phases": Counter(),
            "max_overestimate": F(0), "first_sample_false_accept": None,
            "first_unresolved": None, "float_mismatches": [],
            "float_decision_disagreements": []}
        for n in STEPS
    }
    for params in product(GRID, repeat=4):
        c, r, a, length = params
        smin, tmin, phase, vertex = oracle(*params)
        actual = min(smin, tmin)
        clear = phase == "clear"
        w = witness(params, d, smin, tmin, phase, vertex)
        truth_counts[phase] += 1
        if worst is None or actual < worst[0]:
            worst = (actual, w)
        decision = confusion(1-c > 0 and 1-c-r > 0, clear)
        endpoint[decision] += 1
        if decision == "false_accept":
            endpoint_false_phases[phase] += 1
            endpoint_witnesses.setdefault(phase, w)

        fc, fr, fa, fl = map(float, params)
        for n, summary in summaries.items():
            sweep_points = [(F(i, n), i/n) for i in range(n+1)]
            stop_points = [(1+length*F(i, n), 1+fl*(i/n))
                           for i in range(n+1)]
            exact_minima = []
            float_minima = []
            mismatches = []
            for segment, points, exact_fn, float_fn in (
                ("sweep", sweep_points, lambda u: sweep(c, r, a, u),
                 lambda u: sweep(fc, fr, fa, u)),
                ("stop", stop_points, lambda u: stop(c, r, u),
                 lambda u: stop(fc, fr, u)),
            ):
                exact_values = []
                float_values = []
                for i, (u, fu) in enumerate(points):
                    ev, fv = exact_fn(u), float_fn(fu)
                    exact_values.append(ev)
                    float_values.append(fv)
                    if (ev > 0) != (fv > 0):
                        mismatches.append({
                            "segment": segment, "index": i, "u": str(u),
                            "binary64_u_hex": fu.hex(),
                            "exact_gap": gap(ev, d),
                            "binary64_normalized": fv,
                            "binary64_hex": fv.hex(),
                            "binary64_mm": d*fv,
                        })
                exact_minima.append(min(exact_values))
                float_minima.append(min(float_values))
            upper = min(exact_minima)
            lower = min(exact_minima[0]-a/n**2, exact_minima[1])
            assert lower <= actual <= upper, (params, n, lower, actual, upper)
            assert exact_minima[1] == tmin
            assert (actual > 0) == clear
            summary["max_overestimate"] = max(summary["max_overestimate"],
                                               upper-actual)
            exact_decision = confusion(upper > 0, clear)
            float_decision = confusion(min(float_minima) > 0, clear)
            summary["exact_sample"][exact_decision] += 1
            summary["binary64_sample"][float_decision] += 1
            sw = dict(w, enclosure_lower=gap(lower, d),
                      sample_min=gap(upper, d))
            if exact_decision == "false_accept":
                summary["sample_false_accept_phases"][phase] += 1
                if summary["first_sample_false_accept"] is None:
                    summary["first_sample_false_accept"] = sw
            if lower > 0:
                assert clear
                outcome = "certified_clear"
            elif upper <= 0:
                assert not clear
                outcome = "certified_contact"
            else:
                outcome = "unresolved_clear" if clear else "unresolved_contact"
                if summary["first_unresolved"] is None:
                    summary["first_unresolved"] = sw
            summary["enclosure"][outcome] += 1
            if mismatches:
                summary["float_mismatches"].append({
                    "c_r_a_L": w["c_r_a_L"], "samples": mismatches})
            if exact_decision != float_decision:
                summary["float_decision_disagreements"].append(dict(
                    sw, exact_decision=exact_decision, float_decision=float_decision,
                    binary64_sample_min=min(float_minima)))

    assert sum(truth_counts.values()) == sum(endpoint.values()) == 625
    for summary in summaries.values():
        for key in ("exact_sample", "binary64_sample", "enclosure"):
            assert sum(summary[key].values()) == 625
        summary["max_overestimate"] = gap(summary["max_overestimate"], d)
    return dict(D_mm=d, cases=625, truth=truth_counts, endpoint=endpoint,
                endpoint_false_accept_phases=endpoint_false_phases,
                first_endpoint_false_accept=endpoint_witnesses,
                worst=worst[1], subdivisions=summaries)


def main():
    # Exact tangency, delayed equality, and zero-length stopping regressions.
    assert oracle(F(0), F(0), F(1), F(0))[:3] == (0, 1, "sweep")
    assert oracle(F(0), F(1, 2), F(0), F(1))[:3] == (F(1, 2), 0, "after_sweep")
    assert oracle(F(0), F(0), F(0), F(0))[:3] == (1, 1, "clear")
    fixtures = [fixture(d) for d in (10, 2)]
    for key in ("truth", "endpoint", "endpoint_false_accept_phases"):
        assert fixtures[0][key] == fixtures[1][key]
    for n in STEPS:
        for key in ("exact_sample", "binary64_sample", "enclosure"):
            assert fixtures[0]["subdivisions"][n][key] == fixtures[1]["subdivisions"][n][key]
    print(json.dumps({"scope": "synthetic only", "fixtures": fixtures},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
