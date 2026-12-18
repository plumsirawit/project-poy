"""E01-04 exact rational transformed-corner interval experiment."""
import itertools
import json
from collections import Counter
from fractions import Fraction as F

DEPTH = 16
CORNERS = tuple(itertools.product((-1, 1), (-2, 2)))


class Interval:
    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = F(lo if hi is None else hi)

    def __add__(self, other):
        other = as_interval(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + -as_interval(other)

    def __rsub__(self, other):
        return as_interval(other) + -self

    def __mul__(self, other):
        other = as_interval(other)
        products = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Interval(min(products), max(products))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = as_interval(other)
        assert other.lo > 0
        return self * Interval(1 / other.hi, 1 / other.lo)


def as_interval(value):
    return value if isinstance(value, Interval) else Interval(value)


def gaps(case, phase, p):
    b, d, h, length, k, alpha = case
    z = 4 * p * (1 - p)
    if phase == 'sweep':
        u, t, e = p, h * z, F(1, 32)
    else:
        u = 1 + length * p
        t = h * length * p + k * z
        e = F(1, 32) + alpha * z * t
    cosine = (1 - t * t) / (1 + t * t)
    sine = 2 * t / (1 + t * t)
    xs = [b + d * u + x * cosine - y * sine for x, y in CORNERS]
    return [F(5, 4) - e - side * x for side in (-1, 1) for x in xs]


def point(case, phase, p):
    values = gaps(case, phase, p)
    return min(values[:4]), min(values[4:])


def witness(case, phase, p):
    return {'parameter': str(p), 'left_right_gaps': list(map(str, point(case, phase, p)))}


def scan(case, phase):
    counts = Counter()
    ambiguous = []
    contact = None

    def visit(lo, hi, depth):
        nonlocal contact
        bounds = gaps(case, phase, Interval(lo, hi))
        if min(g.lo for g in bounds) > 0:
            counts['clear'] += 1
            return
        if min(g.hi for g in bounds) <= 0:
            counts['contact'] += 1
            if contact is None:
                contact = witness(case, phase, lo)
            return
        if depth == DEPTH:
            counts['ambiguous'] += 1
            ambiguous.append([str(lo), str(hi), str(min(g.lo for g in bounds)),
                              str(min(g.hi for g in bounds))])
            if contact is None:
                for p in (lo, (lo + hi) / 2, hi):
                    if min(point(case, phase, p)) <= 0:
                        contact = witness(case, phase, p)
                        break
            return
        mid = (lo + hi) / 2
        visit(lo, mid, depth + 1)
        visit(mid, hi, depth + 1)

    # Include time endpoints explicitly, even for isolated equality.
    for p in (F(0), F(1)):
        if min(point(case, phase, p)) <= 0:
            contact = witness(case, phase, p)
            break
    visit(F(0), F(1), 0)
    verdict = 'contact' if contact else 'unresolved' if ambiguous else 'clear'
    return {'verdict': verdict, 'leaf_counts': dict(counts),
            'ambiguous_cells': ambiguous, 'contact_witness': contact}


def combine(*verdicts):
    if 'contact' in verdicts:
        return 'contact'
    return 'unresolved' if 'unresolved' in verdicts else 'clear'


def outcome(row):
    early, full = row['sweep_final'], row['through_stop']
    if 'unresolved' in (early, full):
        return 'unresolved'
    if early == 'clear' and full == 'contact':
        return 'missed_stop'
    assert early == full
    return 'both_' + early


def workflow():
    holds = {'A_daily': 'transfer to commode interrupted',
             'A_commode': 'positioning on commode interrupted',
             'B': 'configurable seat transition interrupted',
             'C': 'collection service interrupted'}
    rows = []
    for start, hold in holds.items():
        for remove in (False, True):
            state = dict(hold=True, sent=False, received=False, acknowledged=False,
                         responder_available=True, assisted=False, recovery_authorized=False)
            trace = []
            def step(event, **updates):
                state.update(updates)
                trace.append({'event': event, **state})
            step(hold)
            step('send', sent=True)
            step('receive', received=True)
            step('dispatcher acknowledges', acknowledged=True)
            if remove:
                step('responder becomes unavailable', responder_available=False)
            if state['acknowledged'] and state['responder_available']:
                step('responder provides modeled help', assisted=True, recovery_authorized=True)
            else:
                step('wait for help')
            assert state['acknowledged'] and state['assisted'] == (not remove)
            assert state['recovery_authorized'] == state['assisted']
            rows.append({'start': start, 'remove_responder': remove, 'trace': trace,
                         'full_cycle_verified': False})
    return rows


def main():
    # Exact fixtures independently derived for aligned rectangle and quarter-turn.
    zero = (F(0),) * 6
    assert point(zero, 'sweep', F(0)) == (F(7, 32), F(7, 32))
    equality = (F(7, 32), F(0), F(0), F(0), F(0), F(0))
    assert point(equality, 'sweep', F(0)) == (F(7, 16), F(0))
    assert scan(equality, 'sweep')['verdict'] == 'contact'
    offsets = [F(-1, 8), F(0), F(1, 8)]
    yaws = [F(0), F(1, 32), F(1, 16)]
    rows = []
    sweep_cache = {}
    for case in itertools.product(offsets, offsets, yaws, (F(1, 2), F(1)), yaws, (F(0), F(1, 2))):
        key = case[:3]
        if key not in sweep_cache:
            sweep_cache[key] = scan(case, 'sweep')
        sweep = sweep_cache[key]
        stop = scan(case, 'stop')
        final = witness(case, 'stop', F(1))
        end = 'contact' if min(map(F, final['left_right_gaps'])) <= 0 else 'clear'
        row = {'case': list(map(str, case)), 'sweep': sweep, 'stop': stop,
               'final': final, 'final_verdict': end,
               'sweep_final': combine(sweep['verdict'], end),
               'through_stop': combine(sweep['verdict'], stop['verdict'])}
        row['comparison'] = outcome(row)
        rows.append(row)
    assert len(rows) == 324
    lookup = {tuple(row['case']): row for row in rows}
    groups = []
    for k, alpha in itertools.product(yaws, (F(0), F(1, 2))):
        group = [r for r in rows if r['case'][4:] == [str(k), str(alpha)]]
        assert len(group) == 54
        entry = {'k': str(k), 'alpha': str(alpha)}
        for field in ('comparison', 'sweep_final', 'through_stop', 'sweep', 'stop'):
            entry[field] = dict(Counter(r[field]['verdict'] if isinstance(r[field], dict) else r[field] for r in group))
        for label, reference_k in [('vs_zero', '0'), ('vs_alpha_zero', str(k))]:
            pairs = {}
            for field in ('comparison', 'sweep_final', 'through_stop'):
                changes = Counter()
                for r in group:
                    reference = lookup[tuple(r['case'][:4] + [reference_k, '0'])]
                    changes[reference[field] + ' -> ' + r[field]] += 1
                pairs[field] = dict(changes)
            entry[label] = pairs
        groups.append(entry)
    first = next((r for r in rows if r['comparison'] == 'missed_stop'), None)
    print(json.dumps({'case_order': ['b', 'd', 'h', 'L', 'k', 'alpha'], 'max_depth': DEPTH,
                      'groups': groups, 'first_missed_stop': first, 'workflow': workflow(),
                      'cases': rows}, indent=2))


if __name__ == '__main__':
    main()
