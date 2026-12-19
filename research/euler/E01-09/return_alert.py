"""Exhaustive synthetic post-support traces and independent event oracle."""
from collections import defaultdict, Counter
from itertools import product
from hashlib import sha256

routes = ("A daily", "A commode", "B jam", "C full")
digest = sha256()
counts = defaultdict(Counter)
misses = Counter()
witnesses = {}
rows = 0

def mask(indices):
    return ''.join(str(int(t in indices)) for t in range(8))

def explore(p, d, g, r, s, loss):
    stage = 2
    failures = [0, 0]
    stages, absence = [], []
    pulses, sends, deliveries = ([set() for _ in range(3)] for _ in range(3))
    for t, present in enumerate(p):
        if present:
            if stage == 2:
                if g and failures[0] >= d:
                    stage = 3
                else:
                    failures[0] += 1
            elif stage == 3:
                if r:
                    stage = 4
                else:
                    failures[1] += 1
            elif stage == 4 and s:
                stage = 5
        elif stage < 4:
            absence.append(t)
        stages.append(stage)
        for k, threshold in enumerate((3, 4, 4)):
            if not pulses[k] and failures[0] + (failures[1] if k == 2 else 0) >= 3:
                pulses[k].add(t)
            if pulses[k] and stage < threshold and not deliveries[k]:
                sends[k].add(t)
                if len(sends[k]) > loss:
                    deliveries[k].add(t)
    return stages, absence, pulses, sends, deliveries

def oracle(p, d, g, r, s, loss):
    present = [i for i, bit in enumerate(p) if bit]
    restore = present[d] if g and len(present) > d else 8
    seat = present[d+1] if restore < 8 and r and len(present) > d+1 else 8
    reset = present[d+2] if seat < 8 and s and len(present) > d+2 else 8
    stages = [2 + sum(t >= event for event in (restore, seat, reset)) for t in range(8)]
    failure2 = [t for t in present if t < restore]
    failure3 = [t for t in present if restore < t < seat]
    pulses, sends, deliveries = [], [], []
    for fail, cancel in ((failure2, restore), (failure2, seat),
                         (failure2 + failure3, seat)):
        trigger = fail[2:3]
        send = list(range(trigger[0], min(cancel, trigger[0]+1+loss, 8))) if trigger else []
        pulses.append(set(trigger))
        sends.append(set(send))
        deliveries.append(set(send[loss:]))
    return stages, [t for t in range(8) if not p[t] and t < seat], pulses, sends, deliveries

def witness(key, p, d, g, r, s, loss, row, time):
    rank = (time, sum(p), p, d, g, r, s, loss)
    if key not in witnesses or rank < witnesses[key][0]:
        witnesses[key] = (rank, row)

for route in routes:
    for p in product((0, 1), repeat=8):
        for d, g, r, s, loss in product((0, 3), (0, 1), (0, 1), (0, 1), (0, 1)):
            result = explore(p, d, g, r, s, loss)
            assert result == oracle(p, d, g, r, s, loss)
            stages, absence, pulses, sends, deliveries = result
            assert stages == sorted(stages)
            assert bool(deliveries[0]) <= bool(deliveries[1]) <= bool(deliveries[2])
            assert all(len(x) <= 1 for x in pulses + deliveries)
            assert stages == explore(p, d, g, r, s, 1-loss)[0]
            row = ''.join(map(str, stages)) + mask(absence)
            for k in range(3):
                row += mask(pulses[k]) + mask(sends[k]) + mask(deliveries[k])
                c = counts[d, loss, stages[-1], "abc"[k]]
                c.update(traces=1, triggered=bool(pulses[k]), sends=len(sends[k]),
                         delivered=bool(deliveries[k]), never_triggered=not pulses[k],
                         triggered_undelivered=bool(pulses[k] and not deliveries[k]))
                if stages[-1] == 3 and not deliveries[k]:
                    misses[d, loss, "abc"[k], r, bool(pulses[k]), 7 in pulses[k]] += 1
            assert len(row) == 88
            digest.update((row+'\n').encode('ascii'))
            rows += 1
            for k in (1, 2):
                if deliveries[k] and not deliveries[k-1]:
                    witness("abc"[k]+" minus "+"abc"[k-1], p,d,g,r,s,loss,row,min(deliveries[k])+1)
            if stages[-1] == 3 and not deliveries[2]:
                reason = "never" if not pulses[2] else "last tick" if 7 in pulses[2] else "other"
                witness(f"final3 R={r} {reason}",p,d,g,r,s,loss,row,8)

assert rows == 32768
print("Rows", rows, "SHA-256", digest.hexdigest())
print("D L final policy traces triggered sends delivered never_triggered triggered_undelivered")
for d,l,stage,k in product((0,3),(0,1),(2,3,4,5),"abc"):
    c = counts[d,l,stage,k]
    assert c["traces"] == c["triggered"] + c["never_triggered"]
    assert c["triggered"] == c["delivered"] + c["triggered_undelivered"]
    print(d,l,stage,k,*(c[key] for key in ("traces","triggered","sends","delivered","never_triggered","triggered_undelivered")))
print("Final-3 misses: D L policy R triggered last_tick count")
for key, count in sorted(misses.items()):
    print(*key,count)
print("Witnesses ranked by delivery tick (or horizon for misses), presence count, lexicographic inputs")
for key, (rank, row) in sorted(witnesses.items()):
    print(key, rank, row)
