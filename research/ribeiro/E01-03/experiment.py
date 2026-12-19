"""Exact rational corner replay with interval enclosures, synthetic inputs only."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json

CORNERS = tuple(product((-1, 1), (-2, 2)))
WALL = F(5, 4)
GRID = tuple(product((F(-1, 8), F(0), F(1, 8)),
                     (F(-1, 8), F(0), F(1, 8)),
                     (F(0), F(1, 32), F(1, 16)),
                     (F(0), F(1, 2), F(1)),
                     (F(0), F(1, 32))))


def tangent(h, u, phase):
    return 4*h*u*(1-u) if phase == "sweep" else h*(u-1)


def rotation(t):
    return (1-t*t)/(1+t*t), 2*t/(1+t*t)


def gap(case, u, phase):
    b, d, h, _, e = case
    c, s = rotation(tangent(h, u, phase))
    corners = [b+d*u+x*c-y*s for x, y in CORNERS]
    return WALL-e-max(map(abs, corners))


def enclosure(case, a, z, phase):
    b, d, h, _, e = case
    ts = [tangent(h, v, phase) for v in (a, z)]
    if phase == "sweep" and a <= F(1, 2) <= z:
        ts.append(h)
    # t lies in [0, 1/16]; cosine decreases, sine increases.
    c_low, s_high = rotation(max(ts))
    c_high, s_low = rotation(min(ts))
    centers = sorted((b+d*a, b+d*z))
    lower, upper = [], []
    for x, y in CORNERS:
        xc = sorted((x*c_low, x*c_high))
        ys = sorted((-y*s_low, -y*s_high))
        lo = centers[0]+xc[0]+ys[0]
        hi = centers[1]+xc[1]+ys[1]
        lower.extend((WALL-e-hi, WALL-e+lo))
        upper.extend((WALL-e-lo, WALL-e+hi))
    return min(lower), min(upper)


def phase_scan(case, a, z, phase, depth):
    witness = None
    unresolved = []
    cells = Counter()

    def visit(lo, hi, level):
        nonlocal witness
        lower, upper = enclosure(case, lo, hi, phase)
        mid = (lo+hi)/2
        for u in (lo, mid, hi):
            value = gap(case, u, phase)
            assert lower <= value <= upper
            if value <= 0 and (witness is None or u < witness[0]):
                witness = (u, value)
        if lower > 0:
            cells["clear"] += 1
        elif upper <= 0:
            cells["contact"] += 1
        elif level == depth:
            cells["unresolved"] += 1
            unresolved.append((lo, hi, lower, upper))
        else:
            visit(lo, mid, level+1)
            visit(mid, hi, level+1)

    visit(a, z, 0)
    status = "contact" if witness else "unresolved" if unresolved else "clear"
    return dict(status=status, witness=witness, cells=dict(cells), unresolved=unresolved)


def classify(case, depth):
    endpoints = [gap(case, F(0), "sweep"), gap(case, F(1), "sweep"),
                 gap(case, 1+case[3], "stop")]
    sweep = phase_scan(case, F(0), F(1), "sweep", depth)
    stop = phase_scan(case, F(1), 1+case[3], "stop", depth)
    if endpoints[0] <= 0:
        first = "initial"
    elif sweep["status"] != "clear":
        first = "sweep" if sweep["status"] == "contact" else "unresolved"
    elif stop["status"] != "clear":
        first = "stop" if stop["status"] == "contact" else "unresolved"
    else:
        first = "clear"
    return dict(case=case, endpoints=endpoints, accept=min(endpoints)>0,
                first=first, sweep=sweep, stop=stop)


def summarize(rows):
    counts = Counter()
    first = {}
    for row in rows:
        counts[(row["accept"], row["first"])] += 1
        if row["accept"] and row["first"] in ("initial", "sweep", "stop"):
            first.setdefault(row["first"], row["case"])
    return dict(counts={f"{'accept' if a else 'reject'}_{p}": n
                        for (a, p), n in sorted(counts.items())},
                first_false_accept=first,
                unresolved_cells=sum(len(r[p]["unresolved"]) for r in rows
                                     for p in ("sweep", "stop")))


def recovery():
    # Explicit optimistic dependency chains after interruption.
    chains = {
        "A_daily": ["help", "return_transfer", "daily_seating", "service_reset"],
        "A_commode": ["help", "return_transfer", "daily_seating", "service_reset"],
        "B": ["help", "confirm_support", "release_jam", "restore_seat", "service_reset"],
        "C": ["help", "containment_restored", "service_available", "remove_collection",
              "daily_seating", "service_reset"],
    }
    removed = {"A_daily": "return_transfer", "A_commode": "return_transfer",
               "B": "confirm_support", "C": "remove_collection"}
    result = {}
    for name, chain in chains.items():
        trace = chain[:chain.index(removed[name])]
        result[name] = dict(optimistic=chain, removed=removed[name], reached=trace,
                            complete=False, no_service_reached=(chain[:chain.index("service_available")]
                                                               if name == "C" else chain[:-1]))
    return result


def main():
    assert len(GRID) == 162
    assert gap((F(0),)*5, F(0), "sweep") == F(1, 4)
    assert gap((F(1, 8), F(1, 8), F(0), F(0), F(0)), F(1), "sweep") == 0
    refinements = {}
    for depth in (0, 4, 8, 12, 16):
        rows = [classify(case, depth) for case in GRID]
        refinements[depth] = summarize(rows)
    assert all(not r["first"] == "clear" or r["accept"] for r in rows)
    matched = []
    for row in rows:
        if row["case"][-1] == F(1, 32):
            actual = classify(row["case"][:-1]+(F(1, 16),), 16)
            matched.append(dict(assumed=row["case"], assumed_first=row["first"],
                                assumed_accept=row["accept"], actual=actual))
    pairs = Counter((m["assumed_first"], m["actual"]["first"]) for m in matched)
    stress = dict(transitions={f"{a}_to_{b}": n for (a,b), n in sorted(pairs.items())},
                  newly_contact_among_certified_clear=sum(
                      m["assumed_first"] == "clear" and m["actual"]["first"] in
                      ("initial", "sweep", "stop") for m in matched),
                  matched=matched)
    print(json.dumps(dict(refinements=refinements, rows=rows, stress=stress,
                          recovery=recovery()), default=str, indent=2))


if __name__ == "__main__":
    main()
