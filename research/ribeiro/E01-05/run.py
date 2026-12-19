"""Single-process exact rational E01-05 geometry and recovery experiment."""
from fractions import Fraction as F
from itertools import product
import json
import sys

ZERO, ONE = F(0), F(1)
LIMIT = F(1, 16)
WIDTH = F(1, 8192)
MAX_DEPTH = 24
MAX_BOXES = 20000


def bump(x):
    return 4*x*(1-x)


def extent(t):
    return (4*t-2*t*t)/(1+t*t)


def gap(offset, t, z, alpha):
    return F(7, 32)-abs(offset)-extent(t)-alpha*z*t


def point(case, phase, k, alpha, x):
    b, d, h, length = case
    z = bump(x)
    if phase == 'sweep':
        return gap(b+d*x, h*z, ZERO, ZERO)
    return gap(b+d*(1+length*x), h*length*x+k*z, z, alpha)


def corner_bounds(case, phase, k, alpha, left, right):
    b, d, h, length = case
    z_min = min(bump(left), bump(right))
    z_max = ONE if left <= F(1, 2) <= right else max(bump(left), bump(right))
    if phase == 'sweep':
        offsets = (b+d*left, b+d*right)
        ts = (h*z_min, h*z_max)
        zs = (ZERO, ZERO)
    else:
        offsets = (b+d*(1+length*left), b+d*(1+length*right))
        ts = (h*length*left+k*z_min, h*length*right+k*z_max)
        zs = (z_min, z_max)
    # Include the cusp of |offset| if the independent box straddles zero.
    if min(offsets) <= 0 <= max(offsets):
        offsets += (ZERO,)
    corners = [gap(o, t, z, alpha) for o, t, z in product(offsets, ts, zs)]
    return min(corners), max(corners)


def classify(case, phase, k=ZERO, alpha=ZERO):
    """Exact direct witnesses or a full cover of strictly positive boxes."""
    pending = [(ZERO, ONE, 0)]
    minimum = None
    boxes = 0
    unresolved = False
    while pending:
        left, right, depth = pending.pop()
        mid = (left+right)/2
        boxes += 1
        lower, upper = corner_bounds(case, phase, k, alpha, left, right)
        for x in (left, mid, right):
            observed = point(case, phase, k, alpha, x)
            assert lower <= observed <= upper, 'corner enclosure regression'
            if observed <= 0:
                return dict(verdict='contact', x=x, gap=observed, boxes=boxes)
        if lower > 0:
            minimum = lower if minimum is None else min(minimum, lower)
        elif depth == MAX_DEPTH:
            unresolved = True
        else:
            pending.extend(((mid, right, depth+1), (left, mid, depth+1)))
        if boxes >= MAX_BOXES:
            unresolved |= bool(pending)
            break
    if unresolved:
        return dict(verdict='unknown', boxes=boxes)
    return dict(verdict='clear', lower_gap=minimum, boxes=boxes)


def threshold(case, alpha):
    low, high = ZERO, LIMIT
    clear = classify(case, 'stop', low, alpha)
    contact = classify(case, 'stop', high, alpha)
    row = dict(alpha=alpha, at_zero=clear, at_limit=contact, probes=[])
    if clear['verdict'] == 'contact':
        return dict(row, status='contact_at_zero', lower=None, upper=ZERO,
                    witness=clear)
    if contact['verdict'] == 'clear':
        return dict(row, status='no_contact_in_domain', lower=high, upper=None,
                    clear=contact)
    if clear['verdict'] != 'clear' or contact['verdict'] != 'contact':
        return dict(row, status='unknown', lower=low if clear['verdict']=='clear' else None,
                    upper=high if contact['verdict']=='contact' else None,
                    clear=clear, witness=contact)
    while high-low > WIDTH:
        # Alternative probes retain bounds when exact tangency limits refinement.
        progressed = False
        for portion in (F(1, 2), F(1, 4), F(3, 4)):
            trial = low + (high-low)*portion
            result = classify(case, 'stop', trial, alpha)
            row['probes'].append(dict(k=trial, **result))
            if result['verdict'] == 'clear':
                low, clear = trial, result
                progressed = True
                break
            if result['verdict'] == 'contact':
                high, contact = trial, result
                progressed = True
                break
        if not progressed:
            break
    return dict(row, status='bracketed' if high-low <= WIDTH else 'unknown',
                lower=low, upper=high, clear=clear, witness=contact)


def sample(case, alpha):
    return [any(point(case, 'stop', F(k, 64), alpha, F(v, 16)) <= 0
                for v in range(17)) for k in range(5)]


def replay(old, current, rule):
    pending = True
    trace = ['0: new hold/current alert']
    for tick in (1, 2):
        for identity, delivery in (('old', old), ('current', current)):
            if delivery == tick:
                trace.append(f'{tick}: {identity} acknowledgment')
                if rule == 'any' or (rule == 'current' and identity == 'current'):
                    pending = False
        if tick == 2:
            trace.append('2 end: escalate' if pending else '2 end: suppressed')
    # There is no confirmed arrival event in the assignment.
    return dict(suppressed=not pending, trace=trace)


def recovery():
    rows = []
    for scenario, old, current, rule in product(
            ('A daily start', 'A commode start', 'B jam', 'C full'),
            (1, 2, None), (1, 2, None), ('any', 'current', 'arrival')):
        replayed = replay(old, current, rule)
        expected = {'any': old is not None or current is not None,
                    'current': current is not None, 'arrival': False}[rule]
        assert replayed['suppressed'] == expected, 'event replay regression'
        rows.append(dict(scenario=scenario, old=old, current=current, rule=rule, **replayed))
    return rows


def main():
    paths = []
    pairs = []
    thresholds = []
    for case in product((-F(1, 8), ZERO, F(1, 8)), (-F(1, 8), ZERO, F(1, 8)),
                        (ZERO, F(1, 32), F(1, 16)), (F(1, 2), ONE)):
        sweep = classify(case, 'sweep')
        final = point(case, 'stop', ZERO, ZERO, ONE)
        keep = sweep['verdict'] == 'clear' and final > 0
        paths.append(dict(case=case, sweep=sweep, final_gap=final, retained=keep))
        if not keep:
            continue
        a, b = (threshold(case, alpha) for alpha in (ZERO, F(1, 2)))
        samples = [sample(case, alpha) for alpha in (ZERO, F(1, 2))]
        shift = None
        if all(row['status'] == 'bracketed' for row in (a, b)):
            shift = (max(ZERO, a['lower']-b['upper']), a['upper']-b['lower'])
            assert shift[1] >= shift[0], 'loss monotonicity regression'
        for row, sampled in zip((a, b), samples):
            thresholds.append(dict(case=case, sampled_contacts=sampled, **row))
        pairs.append(dict(case=case, shift_bounds=shift, sampled_agreement=samples[0]==samples[1],
                          sampled_contacts=samples))
    output = dict(paths=paths, thresholds=thresholds, pairs=pairs, recovery=recovery())
    json.dump(output, sys.stdout, indent=2, default=str)
    print()


if __name__ == '__main__':
    main()
