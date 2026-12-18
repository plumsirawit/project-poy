"""Enumerate the director's finite synthetic E01-11 domain."""
import hashlib
import itertools
import json
import sys
from collections import Counter


def trace(p, d, g, r, s, receipt=0, k=0):
    stage = failures = restoration_failures = 0
    stages, failed = [], []
    for tick, present in enumerate(p, 1):
        active = k > 0 and 0 < receipt < tick
        present = present or active
        restore = g or (active and k in (2, 4))
        seat = r or (active and k in (3, 4))
        failure = False
        if not present:
            if stage == 1:
                stage = 0
        elif stage < 2:
            stage += 1
        elif stage == 2:
            if restore and restoration_failures >= d:
                stage = 3
            else:
                restoration_failures += 1
                failure = True
        elif stage == 3:
            if seat:
                stage = 4
            else:
                failure = True
        elif stage == 4 and s:
            stage = 5
        failures += failure
        stages.append(stage)
        failed.append(failures)
    return stages, failed


def milestones(p, d, g, r, s, receipt, k):
    """Independent earliest-event calculation using effective tick schedules."""
    active = lambda t: k > 0 and 0 < receipt < t
    present = [t for t in range(1, 9) if p[t-1] or active(t)]
    support = next((t for t in present if t-1 in present), 9)
    attempts = [t for t in present if t > support]
    restore = next((t for i, t in enumerate(attempts)
                    if i >= d and (g or (active(t) and k in (2, 4)))), 9)
    seat = next((t for t in present if t > restore
                 and (r or (active(t) and k in (3, 4)))), 9)
    reset = next((t for t in present if t > seat and s), 9)
    return [sum(t >= event for event in (support, restore, seat, reset)) + 1
            if t >= support else int(t in present)
            for t in range(1, 9)]


def main(path):
    groups = {(t, k): Counter() for t in (0, 1) for k in range(5)}
    witnesses = {}
    digest = hashlib.sha256()
    rows = 0
    with open(path, 'wb') as out:
        for route, p, d, g, r, s, t in itertools.product(
                ('A daily', 'A commode', 'B jam', 'C full'),
                itertools.product((0, 1), repeat=8), (0, 3),
                (0, 1), (0, 1), (0, 1), (0, 1)):
            baseline, failures = trace(p, d, g, r, s)
            trigger = next((i for i in range(1, 9)
                            if baseline[i-1] < 4 and
                            (not p[i-1] or failures[i-1] >= 3)), 0)
            sends = [i for i in range(1, 9) if 0 < trigger <= i
                     and baseline[i-1] < 4][:3]
            arrival = sends[2] + t if len(sends) == 3 else 0
            receipt = arrival if 0 < arrival <= 8 else 0
            stages = [trace(p, d, g, r, s, receipt, k)[0] for k in range(5)]
            assert stages[0] == baseline
            for k, seq in enumerate(stages):
                assert seq == milestones(p, d, g, r, s, receipt, k)
                assert all(a >= b for a, b in zip(seq, baseline))
                assert all(a >= b for a, b in zip(stages[4], seq))
                if k:
                    assert all(a >= b for a, b in zip(seq, stages[1]))
                c = groups[t, k]
                c['rows'] += 1
                c['receipt'] += bool(receipt)
                c['receipt_below_4'] += bool(receipt and seq[receipt-1] < 4)
                c['active'] += bool(k and 0 < receipt < 8)
                c[f'final_{seq[-1]}'] += 1
                for name, threshold in [('seat', 4), ('reset', 5)]:
                    c[name+'_gain'] += seq[-1] >= threshold > baseline[-1]
                    c[name+'_regression'] += baseline[-1] >= threshold > seq[-1]
                c['receipt_unseated_final'] += bool(receipt and seq[-1] < 4)
                c['active_unseated_final'] += bool(k and 0 < receipt < 8 and seq[-1] < 4)
            final = [seq[-1] for seq in stages]
            mask = lambda ticks: ''.join(str(int(i in ticks)) for i in range(1, 9))
            row = mask([trigger]) + mask(sends) + mask([receipt]) + ''.join(
                ''.join(map(str, seq)) for seq in stages)
            data = (row + '\n').encode('ascii')
            out.write(data)
            digest.update(data)
            rows += 1
            info = dict(route=route, P=''.join(map(str, p)), D=d, G=g, R=r, S=s, T=t,
                        trigger=trigger, sends=sends, arrival=arrival, receipt=receipt,
                        stages=[''.join(map(str, seq)) for seq in stages])
            conditions = {'late_past_horizon': arrival > 8,
                          'receipt_tick_8': receipt == 8,
                          'no_third_send_unseated': len(sends) < 3 and final[0] < 4,
                          'receipt_after_seating': bool(receipt and baseline[receipt-1] >= 4),
                          'service_limit': bool(0 < receipt < 8 and final[4] == 4 and not s),
                          'both_active_unseated': bool(0 < receipt < 8 and final[4] < 4)}
            for name, threshold in [('seat', 4), ('reset', 5)]:
                complement = final[4] >= threshold > max(final[2], final[3])
                groups[t, 4][name+'_complementarity'] += complement
                conditions[name+'_complementarity'] = complement
            for name, condition in conditions.items():
                if condition:
                    witnesses.setdefault(f'T{t}_{name}', info)
    assert rows == 32768
    print(json.dumps(dict(rows=rows, sha256=digest.hexdigest(),
                          groups={f'T{t}_K{k}': dict(c) for (t, k), c in groups.items()},
                          witnesses=witnesses), indent=2, sort_keys=True))


if __name__ == '__main__':
    main(sys.argv[1])
