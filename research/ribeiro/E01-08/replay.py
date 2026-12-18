"""E01-08 exhaustive synthetic trace generation, Python standard library only."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

ARCHITECTURES = ('A daily', 'A commode', 'B jam', 'C full')
POLICIES = ('a', 'b', 'c')
TICKS = range(8)


def simulate(presence, delay, service, fault, loss):
    stage = failures = 0
    opened = False
    delivered = [False] * 3
    stages, absence, trigger = [], [], []
    sends = [[], [], []]
    receipts = [[], [], []]
    for tick, present in enumerate(presence):
        if tick == 3 and fault and stage < 4:
            stage = failures = 0
        failed = pulse = False
        if not present:
            if stage == 1:
                stage = 0
        elif stage < 2:
            stage += 1
        elif stage == 2:
            if delay == 3 and failures >= 3:
                stage = 3
            else:
                failures += 1
                failed = True
                pulse = failures == 3
        elif stage == 3 or (stage == 4 and service):
            stage += 1
        opened = opened or pulse
        for i, eligible in enumerate((pulse, failed, stage == 2)):
            send = opened and stage == 2 and eligible and not delivered[i]
            receipt = send and (not loss or any(sends[i]))
            sends[i].append(int(send))
            receipts[i].append(int(receipt))
            delivered[i] |= receipt
        stages.append(stage)
        absence.append(int(tick > 0 and not present and stage < 4))
        trigger.append(int(pulse))
    return [stages, absence, trigger, *[mask for pair in zip(sends, receipts) for mask in pair]]


def event_replay(p, delay, service, fault, loss):
    """Build milestone times from presence indices, then schedule messages offline."""
    epochs = [(0, 3), (3, 8)] if fault else [(0, 8)]
    stages = [0] * 8
    failures = []
    restoration = 8
    for start, end in epochs:
        support = next((t for t in range(start + 1, end) if p[t-1] and p[t]), end)
        for t in range(start, support):
            stages[t] = p[t]
        attempts = [t for t in range(support + 1, end) if p[t]]
        failures.extend(attempts[:3] if delay == 3 else attempts)
        milestones = [(support, 2)]
        if delay == 3 and len(attempts) >= 4:
            restoration = attempts[3]
            milestones.append((restoration, 3))
            if len(attempts) >= 5:
                milestones.append((attempts[4], 4))
            if service and len(attempts) >= 6:
                milestones.append((attempts[5], 5))
        for t in range(support, end):
            stages[t] = max(level for at, level in milestones if at <= t)
        # The first epoch ends after tick 3, too early to trigger.
        if end == 3:
            failures.clear()
    def mask(events):
        return [int(t in events) for t in TICKS]
    pulse = failures[2:3]
    absence = [int(t != 0 and p[t] == 0 and stages[t] < 4) for t in TICKS]
    result = [stages, absence, mask(pulse)]
    candidates = [pulse, failures[2:], [] if not pulse else list(range(pulse[0], restoration))]
    for events in candidates:
        sent = events[:1 + loss]
        result.extend((mask(sent), mask(sent[loss:])))
    return result


def encode(row):
    return (''.join(str(digit) for field in row for digit in field) + '\n').encode('ascii')


def run(rows_path):
    digest = sha256()
    totals = {}
    witnesses = {}
    count = 0
    with rows_path.open('wb') as rows:
        for architecture, p, delay, s, f, l in product(
                ARCHITECTURES, product((0, 1), repeat=8), (3, None), (0, 1), (0, 1), (0, 1)):
            row = simulate(p, delay, s, f, l)
            assert row == event_replay(p, delay, s, f, l), (architecture, p, delay, s, f, l, row)
            encoded = encode(row)
            assert len(encoded) == 73
            rows.write(encoded)
            digest.update(encoded)
            count += 1
            key = f'D={delay if delay is not None else "inf"},L={l}'
            c = totals.setdefault(key, Counter())
            stages, absence, trigger, *messages = row
            final = stages[-1]
            triggered = any(trigger)
            c.update({'traces': 1, 'triggers': int(triggered), 'absence_ticks': sum(absence),
                      'absence_traces': int(any(absence)), 'final_support': int(final >= 2),
                      'final_restoration': int(final >= 3), 'final_seating': int(final >= 4),
                      'final_reset': int(final == 5), 'triggered_reset': int(triggered and final == 5),
                      **{f'final_stage_{i}': int(final == i) for i in range(6)}})
            for i, policy in enumerate(POLICIES):
                sent, received = messages[2*i:2*i+2]
                c.update({f'{policy}_sends': sum(sent), f'{policy}_deliveries': sum(received),
                          f'{policy}_undelivered_resolved': int(triggered and not any(received) and final >= 3),
                          f'{policy}_undelivered_stalled': int(triggered and not any(received) and final == 2)})
            if l and triggered:
                cases = {
                    'last_tick_loss': trigger[-1] == 1,
                    'restoration_before_retry': delay == 3 and final >= 3 and not any(messages[5]),
                    'third_failure_then_reset': final == 5,
                    'absence_retry_only': any(messages[5]) and not any(messages[3]),
                    'failed_attempt_retry': any(messages[3]),
                    'still_stalled_no_tick_retry': final == 2 and not any(messages[5]),
                }
                for name, match in cases.items():
                    if match:
                        witnesses.setdefault(f'{key}:{name}', dict(architecture=architecture,
                            P=''.join(map(str, p)), S=s, F=f, L=l, row=encoded.decode().strip()))
    assert count == 16384
    for c in totals.values():
        assert c['traces'] == 4096
        for policy in POLICIES:
            assert c['triggers'] == sum(c[f'{policy}_{k}'] for k in
                                       ('deliveries', 'undelivered_resolved', 'undelivered_stalled'))
    return dict(rows=count, sha256=digest.hexdigest(), totals=totals, witnesses=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rows', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.rows), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
