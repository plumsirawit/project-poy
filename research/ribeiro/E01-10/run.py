"""Exhaustive synthetic tick sweep and independent event-list oracle."""
from collections import Counter
from itertools import product
import hashlib
import json
import sys

ROUTES = ("A daily", "A commode", "B jam", "C full")
POLICIES = ("a", "b", "c")


def stepper(p, initial, delay, g, r, s, loss):
    stage = initial
    failed_two = failed = absent = consecutive = 0
    triggers = [None] * 3
    sends = [[], [], []]
    deliveries = [[], [], []]
    stages = []
    for tick, present in enumerate(p, 1):
        if not present:
            if stage == 1:
                stage = 0
        elif stage < 2:
            stage += 1
        elif stage == 2:
            if g and failed_two >= delay:
                stage = 3
            else:
                failed_two += 1
                failed += 1
        elif stage == 3:
            if r:
                stage = 4
            else:
                failed += 1
        elif stage == 4 and s:
            stage = 5
        stages.append(stage)
        if stage >= 4:
            continue
        if present:
            consecutive = 0
        else:
            absent += 1
            consecutive += 1
        for j, condition in enumerate((consecutive >= 2, absent >= 2, absent >= 1)):
            if triggers[j] is None and (failed >= 3 or condition):
                triggers[j] = tick
            if triggers[j] is not None and not deliveries[j]:
                sends[j].append(tick)
                if len(sends[j]) > loss:
                    deliveries[j].append(tick)
    return stages, triggers, sends, deliveries


def replay(p, initial, delay, g, r, s, loss):
    # Reconstruct stages from event times, without online alarm counters.
    present = [t for t, bit in enumerate(p, 1) if bit]
    if initial == 2:
        support = 0
    else:
        support = next((t for t in present if t - 1 in present), None)
    restore = seat = reset = None
    failures = []
    if support is not None:
        after = [t for t in present if t > support]
        if g and len(after) > delay:
            restore = after[delay]
            failures.extend(after[:delay])
            later = after[delay + 1:]
            if r and later:
                seat = later[0]
                if s and len(later) > 1:
                    reset = later[1]
            elif not r:
                failures.extend(later)
        else:
            failures.extend(after)
    stages = []
    for t in range(1, 9):
        if reset is not None and t >= reset:
            stages.append(5)
        elif seat is not None and t >= seat:
            stages.append(4)
        elif restore is not None and t >= restore:
            stages.append(3)
        elif support is not None and t >= support:
            stages.append(2)
        else:
            stages.append(int(t in present))
    cutoff = seat if seat is not None else 9
    absences = [t for t in range(1, cutoff) if t not in present]
    candidates = [
        next((t for t in absences if t - 1 in absences), None),
        absences[1] if len(absences) >= 2 else None,
        absences[0] if absences else None,
    ]
    triggers, sends, deliveries = [], [], []
    for absence_trigger in candidates:
        failure_trigger = failures[2] if len(failures) >= 3 else None
        trigger = min((t for t in (absence_trigger, failure_trigger) if t is not None),
                      default=None)
        attempts = list(range(trigger, min(cutoff, trigger + loss + 1))) if trigger else []
        triggers.append(trigger)
        sends.append(attempts)
        deliveries.append(attempts[loss:] if len(attempts) > loss else [])
    return stages, triggers, sends, deliveries


def encode(result):
    stages, triggers, sends, deliveries = result
    def mask(ticks):
        return "".join("1" if t in ticks else "0" for t in range(1, 9))
    return ("".join(map(str, stages)) +
            "".join(mask([triggers[j]]) + mask(sends[j]) + mask(deliveries[j])
                    for j in range(3)) + "\n").encode("ascii")


def run():
    digest = hashlib.sha256()
    totals = {}
    bounds = {}
    paired = {}
    count = 0
    for route in ROUTES:
        route_digest = hashlib.sha256()
        # Keys are in the exact specified row order.
        for p in product((0, 1), repeat=8):
            pairs = {}
            for i, d, g, r, s, loss in product((0, 2), (0, 3), (0, 1), (0, 1), (0, 1), range(3)):
                key = [route, "".join(map(str, p)), i, d, g, r, s, loss]
                result = stepper(p, i, d, g, r, s, loss)
                oracle = replay(p, i, d, g, r, s, loss)
                assert result == oracle, (key, result, oracle)
                row = encode(result)
                assert len(row) == 81
                digest.update(row)
                route_digest.update(row)
                if len(sys.argv) == 2 and sys.argv[1] == "--rows":
                    sys.stdout.buffer.write(row)
                count += 1
                stages, triggers, sends, deliveries = result
                final = stages[-1]
                assert all(not deliveries[j] or deliveries[j][0] == sends[j][loss]
                           for j in range(3)), key
                # Inclusion of delivered traces and delivery-time dominance.
                for early, late in ((2, 1), (1, 0)):
                    assert not deliveries[late] or (
                        deliveries[early] and deliveries[early][0] <= deliveries[late][0]), key
                if loss:
                    previous = stepper(p, i, d, g, r, s, loss - 1)
                    assert previous[:2] == result[:2], key
                    for j in range(3):
                        assert not deliveries[j] or (previous[3][j] and
                            previous[3][j][0] < deliveries[j][0]), key
                for j, policy in enumerate(POLICIES):
                    group = f"I{i}/L{loss}/{policy}"
                    stat = totals.setdefault(group, Counter())
                    stat["rows"] += 1
                    stat[f"final_{final}"] += 1
                    stat["sends"] += len(sends[j])
                    stat["deliveries"] += bool(deliveries[j])
                    stat["sends_ending_ge4"] += len(sends[j]) if final >= 4 else 0
                    stat["deliveries_ending_ge4"] += bool(deliveries[j]) and final >= 4
                    if final < 4:
                        stat["ending_lt4"] += 1
                        trigger = triggers[j]
                        bound = bounds.setdefault(group, {})
                        if trigger is not None:
                            for label in (["latest_trigger_lt4"] +
                                          ([] if deliveries[j] else ["latest_trigger_lt4_undelivered"])):
                                if trigger > bound.get(label, {}).get("tick", 0):
                                    bound[label] = {"tick": trigger, "input": key, "row": row.decode().strip()}
                        else:
                            bound.setdefault("never_triggered_witness", {"input": key, "row": row.decode().strip()})
                        if not deliveries[j]:
                            stat["undelivered_lt4"] += 1
                            stat["never_triggered" if trigger is None else "insufficient_sends"] += 1
                    pair_key = (d, g, r, s, loss, j)
                    bad = final < 4 and not deliveries[j]
                    if i == 0:
                        pairs[pair_key] = (bad, final, row.decode().strip())
                    else:
                        startup_bad, startup_final, startup_row = pairs[pair_key]
                        comparison = paired.setdefault(f"L{loss}/{policy}", {"counts": Counter(), "witnesses": {}})
                        label = f"startup_{int(startup_bad)}_supported_{int(bad)}"
                        comparison["counts"][label] += 1
                        if startup_bad and not bad:
                            kind = "both_lt4" if final < 4 else "supported_reaches_4"
                            comparison["counts"][kind] += 1
                            comparison["witnesses"].setdefault(kind, {
                                "supported_input": key, "startup_row": startup_row,
                                "supported_row": row.decode().strip()})
        if route == ROUTES[0]:
            first_digest = route_digest.hexdigest()
        else:
            assert route_digest.hexdigest() == first_digest
    assert count == 98304
    for stat in totals.values():
        assert stat["rows"] == 16384
        assert sum(stat[f"final_{x}"] for x in range(6)) == stat["rows"]
        for key in ("never_triggered", "insufficient_sends", "undelivered_lt4"):
            stat[key] += 0
        assert stat["never_triggered"] + stat["insufficient_sends"] == stat["undelivered_lt4"]
    summary = dict(rows=count, sha256=digest.hexdigest(), route_sha256=first_digest,
                   totals=totals, bounds=bounds, startup_pairs=paired)
    if len(sys.argv) == 1:
        print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    run()
