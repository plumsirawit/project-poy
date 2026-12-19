"""Deterministic E01-08 state exploration, with independent mask oracle."""
from collections import Counter
from hashlib import sha256
from itertools import product


def explore(presence, delay, service, fault, loss):
    stage = failures = 0
    stages, absent, trigger, failed = [], [], [], []
    masks = [[[], []] for _ in range(3)]
    for tick, present in enumerate(presence, 1):
        if tick == 4 and fault and stage < 4:
            stage = failures = 0
        previous = stage
        failure = False
        if not present:
            stage = 0 if stage == 1 else stage
        elif stage == 2:
            if delay == 3 and failures == 3:
                stage = 3
            else:
                failures += 1
                failure = True
        elif stage < 4 or (stage == 4 and service):
            stage += 1
        pulse = failure and failures == 3
        stages.append(stage)
        absent.append(int(tick > 1 and not present and stage < 4))
        trigger.append(int(pulse))
        failed.append(int(failure))
        assert 0 <= stage <= 5
        assert stage <= previous + 1
        assert not failure or (present and previous == stage == 2)
        assert not pulse or not any(trigger[:-1])
        for policy, (sends, receipts) in enumerate(masks):
            retry = any(trigger[:-1]) and stage == 2 and (
                (policy == 1 and failure) or policy == 2
            )
            send = (pulse or retry) and not any(receipts)
            deliver = send and (not loss or any(sends))
            sends.append(int(send))
            receipts.append(int(deliver))
    # Independent event-history oracle: first eligible tick and at most one retry.
    for policy, (send, delivery) in enumerate(masks):
        eligible = []
        if any(trigger):
            start = trigger.index(1)
            eligible = [start]
            for i in range(start + 1, 8):
                if stages[i] != 2:
                    break
                if policy == 2 or (policy == 1 and failed[i]):
                    eligible.append(i)
        expected = eligible[:1 + loss]
        assert [i for i, bit in enumerate(send) if bit] == expected
        assert [i for i, bit in enumerate(delivery) if bit] == eligible[loss:loss+1]
    return [stages, absent, trigger, *[mask for pair in masks for mask in pair]], failed


def main():
    digest = sha256()
    counts = {}
    witnesses = {}
    total = 0
    for route in ("A daily", "A commode", "B jam", "C full"):
        for p in product(range(2), repeat=8):
            for delay, service, fault, loss in product((3, float("inf")), range(2), range(2), range(2)):
                rows, failed = explore(p, delay, service, fault, loss)
                stages, absent, trigger, *masks = rows
                assert rows[:3] == explore(p, delay, service, fault, 0)[0][:3]
                digest.update(("".join(str(bit) for row in rows for bit in row) + "\n").encode("ascii"))
                total += 1
                c = counts.setdefault((delay, loss), Counter())
                c["traces"] += 1
                c["trigger"] += any(trigger)
                for stage, label in enumerate(("support", "restoration", "seating", "reset"), 2):
                    c[label] += stages[-1] >= stage
                c["trigger_reset"] += bool(any(trigger) and stages[-1] == 5)
                for name, send, delivery in zip("abc", masks[::2], masks[1::2]):
                    c[name+" sends"] += sum(send)
                    c[name+" delivered"] += any(delivery)
                    if any(trigger) and not any(delivery):
                        c[name+" unresolved" if stages[-1] == 2 else name+" resolved"] += 1
                        key = (delay, loss, name, stages[-1] >= 3)
                        t = trigger.index(1)
                        witness = (t+1, sum(p), p, service, fault, tuple(stages))
                        if key not in witnesses or witness < witnesses[key]:
                            witnesses[key] = witness
                assert all(c[name+" delivered"] + c[name+" resolved"] + c[name+" unresolved"] == c["trigger"] for name in "abc")
    assert total == 16384
    print("traces", total, "canonical SHA-256", digest.hexdigest())
    for key, c in counts.items():
        print(key, dict(sorted(c.items())))
    for key, witness in witnesses.items():
        print("witness", key, witness)
    for p in ("11111", "111111", "11111000", "11111111", "00011111"):
        for delay in (3, float("inf")):
            rows, _ = explore(tuple(map(int, p.ljust(8, "0"))), delay, 1, 0, 1)
            print("example", p, delay, *("".join(map(str, row)) for row in rows))


if __name__ == "__main__":
    main()
