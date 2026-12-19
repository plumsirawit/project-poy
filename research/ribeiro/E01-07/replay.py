"""Deterministic E01-07 sweep; standard library only."""
import hashlib
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROUTES = ("A daily", "A commode", "B jam", "C full")
DELAYS = (0, 2, "inf")
FLAGS = ("absence", "consecutive1", "consecutive2", "consecutive3",
         "cumulative1", "cumulative2", "cumulative3")


def step_model(presence, delay, service, fault):
    stage = actual = consecutive = cumulative = 0
    stages, failures, alerts = [], [], []
    for tick, present in enumerate(presence, 1):
        if tick == 4 and fault and stage < 4:
            stage = actual = consecutive = cumulative = 0
        failed = False
        if not present:
            consecutive = 0
            if stage == 1:
                stage = 0
        elif stage == 2:
            failed = delay == "inf" or actual < delay
            actual += 1
            if failed:
                consecutive += 1
                cumulative += 1
            else:
                stage = 3
        elif stage < 4 or (stage == 4 and service):
            stage += 1
        stages.append(stage)
        failures.append(failed)
        alerts.append((not present and stage < 4,
                       *(failed and consecutive >= n for n in (1, 2, 3)),
                       *(failed and cumulative >= n for n in (1, 2, 3))))
    return stages, failures, alerts[1:]


def event_replay(presence, delay, service, fault):
    """Reconstruct counters from epoch event history; no stored failure counters."""
    epoch = []
    stages, failures, alerts = [], [], []
    for tick, present in enumerate(presence, 1):
        before = stages[-1] if stages else 0
        if fault and tick == 4 and before in (0, 1, 2, 3):
            before = 0
            epoch = []
        event = "hold"
        after = before
        if not present:
            event = "absence"
            after = 0 if before == 1 else before
        elif before == 0:
            after = 1
        elif before == 1:
            after = 2
        elif before == 2:
            if delay == "inf" or epoch.count("failure") < delay:
                event = "failure"
            else:
                event = "success"
                after = 3
        elif before == 3:
            after = 4
        elif before == 4 and service:
            after = 5
        epoch.append(event)
        suffix = list(itertools.takewhile(lambda e: e == "failure", reversed(epoch)))
        failed = event == "failure"
        stages.append(after)
        failures.append(failed)
        alerts.append(tuple([event == "absence" and after < 4]
                            + [failed and len(suffix) >= n for n in (1, 2, 3)]
                            + [failed and epoch.count("failure") >= n for n in (1, 2, 3)]))
    return stages, failures, alerts[1:]


def encode(result):
    stages, _, alerts = result
    return ("".join(map(str, stages)) +
            "".join("".join(str(int(bit)) for bit in column)
                    for column in zip(*alerts)) + "\n").encode("ascii")


def sweep(output):
    counts = {str(d): Counter() for d in DELAYS}
    witnesses = {}
    prefix_checks = Counter()
    digest = hashlib.sha256()
    def witness(name, tick, presence, delay, service, fault, result):
        stages, failures, alerts = result
        candidate = dict(tick=tick, presence="".join(map(str, presence)),
                         delay=delay, service=service, fault=fault,
                         stages="".join(map(str, stages)),
                         failed_ticks=[i for i, failed in enumerate(failures, 1) if failed],
                         flags=encode(result).decode().strip()[8:])
        if name not in witnesses or tick < witnesses[name]["tick"]:
            witnesses[name] = candidate

    for route in ROUTES:
        for presence in itertools.product((0, 1), repeat=8):
            for delay, service, fault in itertools.product(DELAYS, (0, 1), (0, 1)):
                result = step_model(presence, delay, service, fault)
                assert result == event_replay(presence, delay, service, fault), (route, presence, delay, service, fault)
                stages, failures, alerts = result
                line = encode(result)
                assert len(line) == 58
                digest.update(line)
                if output is not None:
                    output.write(line)
                c = counts[str(delay)]
                c["traces"] += 1
                c["failed_traces"] += any(failures)
                c["failed_ticks"] += sum(failures)
                for name, threshold in (("support", 2), ("route", 3), ("seating", 4), ("reset", 5)):
                    c["final_" + name] += stages[-1] >= threshold
                for name, column in zip(FLAGS, zip(*alerts)):
                    c[name + "_traces"] += any(column)
                    c[name + "_ticks"] += sum(column)
                    if name == "absence":
                        continue
                    if delay == "inf" and any(failures) and not any(column):
                        c[name + "_missed_permanent"] += 1
                        witness(name + "_miss", failures.index(True)+1, presence, delay, service, fault, result)
                    if delay == 2 and any(column):
                        first = column.index(True) + 2
                        recovered = any(s >= 3 for s in stages[first:])
                        c[name + "_recoverable_alert_traces"] += 1
                        c[name + "_recovered_traces"] += recovered
                        c[name + "_insufficient_followup_traces"] += not recovered
                        for tick, bit in enumerate(column, 2):
                            if bit:
                                c[name + "_recovered_alert_ticks"] += any(s >= 3 for s in stages[tick:])
                                c[name + "_insufficient_followup_ticks"] += not any(s >= 3 for s in stages[tick:])
                        witness(name + "_finite", first, presence, delay, service, fault, result)
                        if recovered:
                            witness(name + "_recovery", stages.index(3, first)+1, presence, delay, service, fault, result)
                if delay == 2:
                    permanent = step_model(presence, "inf", service, fault)
                    # Compare through the second failure in each fault epoch, until success.
                    for tick in range(1, 9):
                        if stages[tick-1] != permanent[0][tick-1]:
                            assert stages[tick-1] == 3 and permanent[0][tick-1] == 2
                            prefix_checks["first_divergences"] += 1
                            witness("first_divergence", tick, presence, delay, service, fault, result)
                            break
                        prefix_checks["identical_prefix_ticks"] += 1
                        if failures[tick-1]:
                            prefix_checks["identical_failed_prefix_ticks"] += 1
                            assert permanent[1][tick-1]
                            if sum(failures[:tick]) == 2:
                                witness("two_failures", tick, presence, delay, service, fault, result)
                    else:
                        prefix_checks["identical_full_traces"] += 1
    assert sum(c["traces"] for c in counts.values()) == 12288
    return dict(routes=ROUTES, delays=DELAYS, counts=counts, prefix_checks=prefix_checks,
                witnesses=witnesses, sha256=digest.hexdigest())


def regression():
    # Intermittent absence clears consecutive but preserves actual and cumulative.
    p = tuple(map(int, "11101111"))
    stages, failed, alerts = step_model(p, 2, 1, 0)
    assert stages == [1, 2, 2, 2, 2, 3, 4, 5]
    assert alerts[3] == (False, True, False, False, True, True, False)
    assert failed == [False, False, True, False, True, False, False, False]
    # Tick 4 resets before the presence advance, including the attempt history.
    assert step_model((1,)*8, 2, 1, 1)[0] == [1, 2, 2, 1, 2, 2, 2, 3]
    assert step_model((1,)*8, 0, 1, 1)[0] == [1, 2, 3, 1, 2, 3, 4, 5]
    assert step_model((1,)*8, 0, 0, 0)[0] == [1, 2, 3, 4, 4, 4, 4, 4]


if __name__ == "__main__":
    regression()
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open("wb") as stream:
            result = sweep(stream)
    else:
        result = sweep(None)
    print(json.dumps(result, indent=2, sort_keys=True))
