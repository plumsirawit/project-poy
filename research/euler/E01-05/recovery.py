"""Finite-state exploration of old/current acknowledgments during a hold."""
from itertools import product
from collections import Counter
import json

ROUTES = {
    'A_daily': ['transfer support', 'return transfer to daily seat', 'commode reset'],
    'A_commode': ['commode support', 'daily seating suitability or transfer', 'commode reset'],
    'B_jam': ['support during jam', 'restore daily seat configuration', 'dock reset'],
    'C_full': ['support and containment', 'restore daily seating', 'collection service/reset'],
}
RULES = ('any_ack', 'current_id', 'confirmed_arrival')


def trace(old, current, rule):
    # State is (tick, escalation pending, old seen, current seen).
    states = [(0, True, False, False)]
    for tick in (1, 2):
        _, pending, old_seen, current_seen = states[-1]
        old_seen |= old == tick
        current_seen |= current == tick
        cancel = ((rule == 'any_ack' and (old_seen or current_seen))
                  or (rule == 'current_id' and current_seen))
        states.append((tick, pending and not cancel, old_seen, current_seen))
    return dict(states=states, escalation_emitted=states[-1][1],
                responder_arrived=False, support_verified=False,
                daily_seating_restored=False, reset_complete=False)


def results():
    rows = []
    for route, rule, old, current in product(ROUTES, RULES, (1, 2, None), (1, 2, None)):
        rows.append(dict(route=route, rule=rule, old=old, current=current,
                         **trace(old, current, rule)))
    return dict(obligations=ROUTES, cases=len(rows),
                suppressed={rule: sum(not r['escalation_emitted'] for r in rows
                                      if r['rule'] == rule) for rule in RULES},
                rows=rows)


if __name__ == '__main__':
    print(json.dumps(results(), indent=2))
