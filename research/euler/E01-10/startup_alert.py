"""E01-10 deterministic startup and lost-send sweep (synthetic ticks)."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
import sys

ROUTES = ('A daily', 'A commode', 'B jam', 'C full')
POLICIES = 'abc'


def stages(presence, initial, delay, gate, return_gate, reset):
    stage = initial
    failed = 0
    history = []
    for present in presence:
        failure = False
        if not present:
            if stage == 1:
                stage = 0
        elif stage < 2:
            stage += 1
        elif stage == 2:
            if gate and failed >= delay:
                stage = 3
            else:
                failed += 1
                failure = True
        elif stage == 3:
            if return_gate:
                stage = 4
            else:
                failure = True
        elif stage == 4 and reset:
            stage = 5
        history.append((stage, failure))
    return history


def oracle(p, initial, delay, gate, ret, reset):
    # Milestones: startup needs adjacent presence, then present-event ranks.
    support = 0 if initial == 2 else next((t for t in range(2, 9) if p[t-2:t] == (1, 1)), 9)
    events = [t for t in range(support + 1, 9) if p[t-1]]
    restored = events[delay] if gate and len(events) > delay else 9
    later = [t for t in events if t > restored]
    seated = later[0] if ret and later else 9
    reset_tick = next((t for t in later if t > seated), 9) if reset else 9
    result = []
    for t in range(1, 9):
        stage = 5 if t >= reset_tick else 4 if t >= seated else 3 if t >= restored else 2 if t >= support else p[t-1]
        failure = bool(p[t-1] and ((support < t < restored) or (restored < t < seated)))
        result.append((stage, failure))
    return result


def alerts(p, history, loss, policy):
    failed = absent = consecutive = sends = 0
    triggered = delivered = False
    masks = [[], [], []]
    for present, (stage, failure) in zip(p, history):
        pulse = send = receipt = False
        if stage < 4:
            failed += failure
            absent += not present
            consecutive = 0 if present else consecutive + 1
            condition = (consecutive >= 2, absent >= 2, absent >= 1)[policy]
            if not triggered and (failed >= 3 or condition):
                triggered = pulse = True
            if triggered and not delivered:
                sends += 1
                send = True
                if sends > loss:
                    delivered = receipt = True
        for mask, flag in zip(masks, (pulse, send, receipt)):
            mask.append(int(flag))
    return tuple(tuple(m) for m in masks)


def maskstr(mask):
    return ''.join(map(str, mask))


def run(output):
    digest = sha256()
    groups = defaultdict(Counter)
    witnesses = {}
    trigger_bounds = defaultdict(int)
    startup = defaultdict(Counter)
    count = 0
    for route, p, initial, delay, gate, ret, reset, loss in product(ROUTES, product(range(2), repeat=8), (0, 2), (0, 3), range(2), range(2), range(2), range(3)):
        hist = stages(p, initial, delay, gate, ret, reset)
        assert hist == oracle(p, initial, delay, gate, ret, reset)
        final = hist[-1][0]
        masks = [alerts(p, hist, loss, policy) for policy in range(3)]
        assert [any(m[2]) for m in masks] == sorted(any(m[2]) for m in masks)
        row = maskstr([s for s, _ in hist]) + ''.join(maskstr(mask) for m in masks for mask in m) + '\n'
        digest.update(row.encode('ascii'))
        if output:
            output.write(row)
        count += 1
        for policy, (trigger, send, delivery) in zip(POLICIES, masks):
            group = groups[f'I={initial},L={loss},{policy}']
            group['rows'] += 1
            group[f'final_{final}'] += 1
            group['sends'] += sum(send)
            group['deliveries'] += sum(delivery)
            group['deliveries_final_ge4'] += int(final >= 4 and any(delivery))
            assert sum(trigger) <= 1 and sum(delivery) <= 1
            assert all(not d or s for s, d in zip(send, delivery))
            assert sum(delivery) == int(sum(send) > loss)
            case = [route, maskstr(p), initial, delay, gate, ret, reset, loss, row.strip()]
            key = f'I={initial},{policy}'
            if any(trigger):
                tick = trigger.index(1) + 1
                if tick > trigger_bounds[key]:
                    trigger_bounds[key] = tick
                    witnesses[key + ',latest_trigger'] = case
            if final < 4 and not any(delivery):
                group['unresolved'] += 1
                reason = 'insufficient_sends' if any(trigger) else 'never_triggered'
                group[reason] += 1
                witnesses.setdefault(key + ',L=' + str(loss) + ',' + reason, case)
                if any(trigger):
                    group['latest_unresolved_trigger'] = max(group['latest_unresolved_trigger'], tick)
            if initial == 0:
                supported_hist = stages(p, 2, delay, gate, ret, reset)
                supported_delivery = any(alerts(p, supported_hist, loss, POLICIES.index(policy))[2])
                if final < 4 and not any(delivery):
                    if supported_hist[-1][0] >= 4:
                        startup[f'L={loss},{policy}']['previously_seated'] += 1
                    elif supported_delivery:
                        startup[f'L={loss},{policy}']['previously_delivered_unseated'] += 1
                    else:
                        startup[f'L={loss},{policy}']['also_unresolved'] += 1
    assert count == 98304
    print(json.dumps(dict(rows=count, sha256=digest.hexdigest(), groups=groups, latest_trigger=trigger_bounds, startup=startup, witnesses=witnesses), indent=2, sort_keys=True))


if __name__ == '__main__':
    if len(sys.argv) == 2:
        with open(sys.argv[1], 'w', encoding='ascii', newline='\n') as rows:
            run(rows)
    else:
        run(None)
