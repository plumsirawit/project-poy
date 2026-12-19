"""Deterministic E01-12 finite assistance sweep."""
import hashlib
import itertools
import json
import sys
from collections import Counter

ROUTES = ("A daily", "A commode", "B jam", "C full")


def simulate(p, delay, g, r, s, width, transit):
    stage = failed2 = failures = sends = 0
    triggered = False
    receipt = None
    trace = []
    for tick in range(1, 19):
        backup = receipt is not None and receipt < tick <= receipt + width
        present = (tick <= 8 and p[tick - 1] == "1") or backup
        if not present:
            if stage == 1:
                stage = 0
        elif stage < 2:
            stage += 1
        elif stage == 2:
            if (g or backup) and failed2 >= delay:
                stage = 3
            else:
                failed2 += 1
                failures += 1
        elif stage == 3:
            if r or backup:
                stage = 4
            else:
                failures += 1
        elif stage == 4 and s:
            stage = 5
        if stage < 4:
            triggered |= not present or failures >= 3
            if triggered and sends < 3:
                sends += 1
                if sends == 3:
                    receipt = tick + transit
        trace.append(stage)
    return trace, sends, receipt


def sweep(path):
    counts = {}
    witnesses = {}
    monotone = Counter()
    digest = hashlib.sha256()
    rows = 0
    with open(path, "wb") as output:
        for route, bits, d, g, r, s in itertools.product(
            ROUTES, itertools.product("01", repeat=8), (0, 3), (0, 1),
            (0, 1), (0, 1)
        ):
            p = "".join(bits)
            previous = None
            for w in range(1, 9):
                pair = [simulate(p, d, g, r, s, w, t) for t in (0, 1)]
                line = ("".join(str(x) for trace, _, _ in pair for x in trace) + "\n").encode("ascii")
                output.write(line)
                digest.update(line)
                rows += 1
                witness = dict(route=route, P=p, D=d, G=g, R=r, S=s, W=w,
                               traces=[line[:18].decode(), line[18:36].decode()],
                               sends=[x[1] for x in pair], receipts=[x[2] for x in pair])
                for t, (trace, sends, receipt) in enumerate(pair):
                    assert all(0 <= x <= 5 for x in trace)
                    assert s or 5 not in trace
                    if previous is not None:
                        assert (sends, receipt) == previous[t][1:]
                        for tick, (old, new) in enumerate(zip(previous[t][0], trace), 1):
                            monotone["comparisons"] += 1
                            if new < old:
                                monotone["regressions"] += 1
                                witnesses.setdefault("W regression", dict(witness, tick=tick, T=t))
                    for horizon in (8, 18):
                        group = counts.setdefault(f"W{w}/T{t}/H{horizon}", Counter())
                        stage = trace[horizon - 1]
                        group["rows"] += 1
                        group["seated"] += stage >= 4
                        group["reset"] += stage == 5
                        group[f"S{s}/stage{stage}"] += 1
                        category = ("no trigger sends" if sends == 0 else
                                    "incomplete dispatch" if receipt is None else
                                    "pending" if horizon < receipt else
                                    "active or just received" if horizon < receipt + w else
                                    "exhausted")
                        # Dispatch categories use full-trace send and receipt information.
                        group[f"{category}/S{s}/stage{stage}"] += 1
                for horizon in (8, 18):
                    group = counts.setdefault(f"W{w}/paired/H{horizon}", Counter())
                    for name, threshold in (("seating", 4), ("reset", 5)):
                        a, b = (x[0][horizon - 1] >= threshold for x in pair)
                        if a != b:
                            kind = "gain" if a else "regression"
                            key = f"{name} {kind}"
                            group[key] += 1
                            # Shortest witness: earliest tick at which the advantaged
                            # trace crosses threshold; ties use assigned row order.
                            winning = pair[0 if a else 1][0]
                            first = next(i for i, x in enumerate(winning, 1) if x >= threshold)
                            witness_key = f"H{horizon}/{key}"
                            if first < witnesses.get(witness_key, {}).get("first", 19):
                                witnesses[witness_key] = dict(witness, first=first)
                previous = pair
    assert rows == 131072
    return dict(rows=rows, sha256=digest.hexdigest(), counts=counts,
                monotonicity=monotone, witnesses=witnesses)


if __name__ == "__main__":
    print(json.dumps(sweep(sys.argv[1]), indent=2, sort_keys=True))
