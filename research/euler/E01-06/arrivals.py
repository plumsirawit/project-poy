"""Exhaustive synthetic E01-06 recovery traces, using integer ticks."""
import itertools
import json

ROUTES = ("A daily start", "A commode start", "B jam", "C full")
RULES = ("first_arrival", "previous_absence", "current_absence")


def explore(bits):
    presence, recovery, service, fault = bits[:6], *bits[6:]
    stage = 0
    seen = False
    stages = []
    missed = [0, 0, 0]
    present_alerts = [0, 0, 0]
    unattended = 0
    for tick, present in enumerate(presence, 1):
        before = stage
        if tick == 4 and fault and stage < 4:
            stage = 0
        start = stage
        if not present:
            stage = 0 if stage == 1 else stage
        elif stage < 5 and (stage != 2 or recovery) and (stage != 4 or service):
            stage += 1
        # Independent transition table and absorption/guard invariants.
        expected = (1, 2, 2 + recovery, 4, 4 + service, 5) if present else (0, 0, 2, 3, 4, 5)
        assert stage == expected[start]
        assert 0 <= stage <= 5
        assert before < 4 or stage >= before
        assert stage < 3 or recovery
        assert stage < 5 or service
        stages.append(stage)
        seen |= bool(present)
        if tick == 1:
            continue
        alert = (not seen, stage < 4 and not presence[tick - 2], stage < 4 and not present)
        hold = not present and stage < 4
        mask = 1 << (tick - 2)
        if hold:
            unattended |= mask
        for index, active in enumerate(alert):
            if hold and not active:
                missed[index] |= mask
            if present and active:
                present_alerts[index] |= mask
    return stages, unattended, missed, present_alerts


def main():
    rows = []
    summaries = {}
    witnesses = {}
    for route in ROUTES:
        counts = dict(traces=0, seating=0, reset=0, unmet_support=0,
                      unmet_seating=0, unmet_reset=0, unattended_traces=0,
                      unattended_ticks=0,
                      rules={rule: dict(missed_traces=0, missed_ticks=0,
                                        present_traces=0, present_ticks=0) for rule in RULES})
        for bits in itertools.product((0, 1), repeat=9):
            stages, hold, missed, present_alerts = explore(bits)
            final = stages[-1]
            counts["traces"] += 1
            counts["seating"] += final >= 4
            counts["reset"] += final == 5
            counts["unmet_support"] += final < 2
            counts["unmet_seating"] += final < 4
            counts["unmet_reset"] += final < 5
            counts["unattended_traces"] += bool(hold)
            counts["unattended_ticks"] += hold.bit_count()
            for index, rule in enumerate(RULES):
                metric = counts["rules"][rule]
                for kind, mask in (("missed", missed[index]), ("present", present_alerts[index])):
                    metric[kind + "_traces"] += bool(mask)
                    metric[kind + "_ticks"] += mask.bit_count()
                    if mask:
                        tick = (mask & -mask).bit_length() + 1
                        key = (tick, bits)
                        name = rule + "_" + kind
                        if name not in witnesses or key < witnesses[name][0]:
                            witnesses[name] = (key, dict(tick=tick, bits="".join(map(str, bits)),
                                                        stages=stages[:tick], route=route))
            rows.append(["".join(map(str, bits)), "".join(map(str, stages)), hold, *missed, *present_alerts])
        assert counts["traces"] == 512
        assert counts["rules"]["current_absence"] == dict(missed_traces=0, missed_ticks=0,
                                                          present_traces=0, present_ticks=0)
        summaries[route] = counts
    assert len(rows) == 2048
    assert all(summary == summaries[ROUTES[0]] for summary in summaries.values())
    output = dict(routes=ROUTES, rules=RULES, row_fields=["P1..P6,R,S,F", "stages1..6",
                  "unattended_mask", *[r + "_missed_mask" for r in RULES],
                  *[r + "_present_mask" for r in RULES]],
                  mask_ticks="bit 0 = tick 2; bit 4 = tick 6",
                  summaries=summaries, shortest={name: value[1] for name, value in witnesses.items()})
    print(json.dumps(output, indent=2))
    print('ROWS')
    for row in rows:
        print(json.dumps(row, separators=(",", ":")))


if __name__ == "__main__":
    main()
