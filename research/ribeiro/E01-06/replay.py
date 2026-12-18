"""Deterministic event replay for the E01-06 synthetic contract."""
import csv
import itertools
import json
import sys
from pathlib import Path

ROUTES = ("A daily start", "A commode start", "B jam", "C full")
RULES = ("first_arrival", "previous_absence", "current_absence")
MILESTONES = ("check", "support", "route", "seating", "reset")


def replay(presence, recovery, service, fault):
    completed = []
    arrived = False
    stages = []
    misses = [[] for _ in RULES]
    present_alerts = [[] for _ in RULES]
    for tick, present in enumerate(presence, 1):
        if tick == 4 and fault and "seating" not in completed:
            completed.clear()
        if present:
            arrived = True
            next_event = len(completed)
            if next_event < len(MILESTONES):
                event = MILESTONES[next_event]
                if (event != "route" or recovery) and (event != "reset" or service):
                    completed.append(event)
        elif completed == ["check"]:
            completed.clear()

        stage = len(completed)
        stages.append(stage)
        if tick < 2:
            continue
        hold = stage < 4
        alerts = (not arrived, hold and not presence[tick - 2],
                  hold and not present)
        for index, alert in enumerate(alerts):
            if hold and not present and not alert:
                misses[index].append(tick)
            if present and alert:
                present_alerts[index].append(tick)
    return stages, misses, present_alerts


def regressions():
    # Fault clears verified support before the fourth present tick checks again.
    assert replay((1, 1, 1, 1, 1, 1), 1, 1, 1)[0] == [1, 2, 3, 1, 2, 3]
    assert replay((1, 1, 1, 0, 1, 1), 1, 1, 1)[0] == [1, 2, 3, 0, 1, 2]
    # Departure after verified support leaves a hold; stale alert catches up.
    stages, misses, alerts = replay((1, 1, 0, 0, 0, 0), 1, 1, 0)
    assert stages == [1, 2, 2, 2, 2, 2]
    assert misses == [[3, 4, 5, 6], [3], []]
    assert alerts == [[], [], []]
    # Reappearance after absence produces a stale alert.
    assert replay((0, 1, 0, 0, 0, 0), 1, 1, 0)[2] == [[], [2], []]
    assert replay((1, 0, 1, 1, 1, 1), 1, 0, 0)[0] == [1, 0, 1, 2, 3, 4]
    assert replay((1, 1, 1, 1, 1, 0), 1, 1, 0)[0] == [1, 2, 3, 4, 5, 5]
    assert replay((1, 1, 1, 1, 1, 1), 0, 1, 0)[0] == [1, 2, 2, 2, 2, 2]


def bitstring(values):
    return "".join(map(str, values))


def tick_mask(ticks):
    return bitstring(int(tick in ticks) for tick in range(2, 7))


def run(directory):
    regressions()
    summary = {}
    witnesses = {}
    with (directory / "outcomes.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["route", "P1P2P3P4P5P6", "R", "S", "F", "stages_1_to_6",
                         "unmet_support_1_to_6", "unmet_seating_1_to_6",
                         "unmet_reset_1_to_6"] +
                        [f"{kind}_{rule}_2_to_6" for kind in ("miss", "present_alert")
                         for rule in RULES])
        for route in ROUTES:
            counts = dict(traces=0, unattended_ticks=0, unattended_traces=0,
                          final_unmet_support=0, final_unmet_seating=0,
                          final_unmet_reset=0, final_seated_or_better=0, final_reset=0)
            for rule in RULES:
                counts[rule] = dict(miss_traces=0, miss_ticks=0,
                                    present_alert_traces=0, present_alert_ticks=0)
            for bits in itertools.product((0, 1), repeat=9):
                presence, (recovery, service, fault) = bits[:6], bits[6:]
                stages, misses, alerts = replay(presence, recovery, service, fault)
                counts["traces"] += 1
                unattended = sum(not p and stage < 4
                                 for p, stage in zip(presence[1:], stages[1:]))
                counts["unattended_ticks"] += unattended
                counts["unattended_traces"] += bool(unattended)
                final = stages[-1]
                counts["final_unmet_support"] += final < 2
                counts["final_unmet_seating"] += final < 4
                counts["final_unmet_reset"] += final < 5
                counts["final_seated_or_better"] += final >= 4
                counts["final_reset"] += final == 5
                for index, rule in enumerate(RULES):
                    for kind, ticks in (("miss", misses[index]), ("present_alert", alerts[index])):
                        counts[rule][kind + "_ticks"] += len(ticks)
                        counts[rule][kind + "_traces"] += bool(ticks)
                        key = (rule, kind)
                        if ticks and (key not in witnesses or ticks[0] < witnesses[key]["tick"]):
                            witnesses[key] = dict(route=route, presence=bitstring(presence),
                                                  R=recovery, S=service, F=fault,
                                                  tick=ticks[0], stages=stages)
                writer.writerow([route, bitstring(presence), recovery, service, fault,
                                 bitstring(stages)] +
                                [bitstring(int(stage < limit) for stage in stages)
                                 for limit in (2, 4, 5)] +
                                [tick_mask(ticks) for ticks in misses + alerts])
            summary[route] = counts
    assert sum(counts["traces"] for counts in summary.values()) == 2048
    assert all(counts["current_absence"] == dict(miss_traces=0, miss_ticks=0,
                                                present_alert_traces=0, present_alert_ticks=0)
               for counts in summary.values())
    (directory / "summary.json").write_text(json.dumps(
        dict(routes=summary, shortest_witnesses=[
            dict(rule=rule, kind=kind, **witness)
            for (rule, kind), witness in witnesses.items()]), indent=2) + "\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
