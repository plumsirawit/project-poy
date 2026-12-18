"""E01-09 exhaustive tick replay and independent milestone oracle."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json

ROUTES = ("A daily", "A commode", "B jam", "C full")
POLICIES = ("a", "b", "c")
TICKS = range(1, 9)


def mask(events):
    return "".join(str(int(tick in events)) for tick in TICKS)


def tick_replay(presence, delay, restore, returning, reset, loss):
    stage = 2
    faults2 = faults3 = 0
    stages, absent = [], []
    pulses = [[[], [], []] for _ in POLICIES]
    for tick, present in enumerate(presence, 1):
        if present:
            if stage == 2:
                if restore and faults2 >= delay:
                    stage = 3
                else:
                    faults2 += 1
            elif stage == 3:
                if returning:
                    stage = 4
                else:
                    faults3 += 1
            elif stage == 4 and reset:
                stage = 5
        elif stage < 4:
            absent.append(tick)
        stages.append(stage)
        for index, (trigger, send, delivery) in enumerate(pulses):
            failures = faults2 + (faults3 if index == 2 else 0)
            cutoff = 3 if index == 0 else 4
            if failures >= 3 and not trigger:
                trigger.append(tick)
            if trigger and not delivery and stage < cutoff:
                send.append(tick)
                if not loss or len(send) > 1:
                    delivery.append(tick)
    return stages, absent, pulses


def milestone_replay(presence, delay, restore, returning, reset, loss):
    present = [t for t in TICKS if presence[t - 1]]
    milestones = []
    if restore and len(present) > delay:
        milestones.append(present[delay])
        if returning and len(present) > delay + 1:
            milestones.append(present[delay + 1])
            if reset and len(present) > delay + 2:
                milestones.append(present[delay + 2])
    stages = [2 + sum(m <= t for m in milestones) for t in TICKS]
    absent = [t for t in TICKS if t not in present and stages[t - 1] < 4]
    stage2 = [t for t in present if t < (milestones or [9])[0]]
    stage3 = []
    if milestones and not returning:
        stage3 = [t for t in present if t > milestones[0]]
    pulses = []
    for policy in POLICIES:
        failures = stage2 + (stage3 if policy == "c" else [])
        trigger = failures[2:3]
        cutoff = 3 if policy == "a" else 4
        candidates = [t for t in TICKS if trigger and t >= trigger[0]
                      and stages[t - 1] < cutoff]
        send = candidates[:1 + loss]
        delivery = candidates[loss:loss + 1]
        pulses.append([trigger, send, delivery])
    return stages, absent, pulses


def serialize(result):
    stages, absent, pulses = result
    return ("".join(map(str, stages)) + mask(absent)
            + "".join(mask(events) for policy in pulses for events in policy)
            + "\n").encode("ascii")


def run(rows_path):
    digest = sha256()
    counts = Counter()
    final3_misses = Counter()
    differences = Counter()
    witnesses = {}
    row_count = 0

    def witness(name, rank, case, row):
        if name not in witnesses or rank < witnesses[name][0]:
            witnesses[name] = (rank, {"case": case, "row": row.decode().strip()})

    with open(rows_path, "wb") as output:
        for route in ROUTES:
            for p in product((0, 1), repeat=8):
                for d, g, r, s, l in product((0, 3), *[(0, 1)] * 4):
                    case = dict(route=route, P="".join(map(str, p)),
                                D=d, G=g, R=r, S=s, L=l)
                    stages, absent, pulses = tick_replay(p, d, g, r, s, l)
                    row = serialize((stages, absent, pulses))
                    oracle = serialize(milestone_replay(p, d, g, r, s, l))
                    assert row == oracle, (case, row, oracle)
                    assert len(row) == 89
                    output.write(row)
                    digest.update(row)
                    row_count += 1
                    final = stages[-1]
                    delivered = [bool(policy[2]) for policy in pulses]
                    assert delivered == sorted(delivered), case
                    for policy, (trigger, send, delivery) in zip(POLICIES, pulses):
                        key = (policy, d, l, final)
                        for metric, value in (
                            ("traces", 1), ("triggered", bool(trigger)),
                            ("sends", len(send)), ("delivered", bool(delivery)),
                            ("never_triggered", not trigger),
                            ("triggered_undelivered", bool(trigger) and not delivery)
                        ):
                            counts[key + (metric,)] += value
                        if final == 3 and not delivery:
                            last = bool(trigger and trigger[0] == 8)
                            reason = ("never_triggered" if not trigger else
                                      "cancelled" if policy == "a" and not last
                                      else "cutoff")
                            return_opportunity = any(p[t - 1] and stages[t - 2] == 3
                                                     for t in range(2, 9))
                            final3_misses[policy, d, l, r, int(last),
                                          int(return_opportunity), reason] += 1
                            witness(f"final3_{policy}_{reason}_R{r}_opportunity{int(return_opportunity)}",
                                    (sum(p),), case, row)
                    for i, j in ((0, 1), (1, 2), (0, 2)):
                        if delivered[j] and not delivered[i]:
                            name = POLICIES[i] + "_to_" + POLICIES[j]
                            differences[name, d, l, final] += 1
                            witness(name, (pulses[j][2][0], sum(p)), case, row)
    assert row_count == 32768
    tables = []
    for policy, d, l, final in product(POLICIES, (0, 3), (0, 1), (2, 3, 4, 5)):
        key = (policy, d, l, final)
        record = {m: counts[key + (m,)] for m in (
            "traces", "triggered", "sends", "delivered",
            "never_triggered", "triggered_undelivered")}
        assert record["traces"] == record["never_triggered"] + record["triggered"]
        assert record["triggered"] == record["delivered"] + record["triggered_undelivered"]
        tables.append(dict(policy=policy, D=d, L=l, final=final, **record))
    return dict(rows=row_count, sha256=digest.hexdigest(), tables=tables,
                final3_misses=[dict(policy=k[0], D=k[1], L=k[2], R=k[3],
                                   last_tick_trigger=k[4], return_opportunity=k[5],
                                   reason=k[6], traces=v)
                               for k, v in sorted(final3_misses.items())],
                paired_gains=[dict(pair=k[0], D=k[1], L=k[2], final=k[3], traces=v)
                              for k, v in sorted(differences.items())],
                witnesses={k: v[1] for k, v in sorted(witnesses.items())})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.rows), indent=2))
