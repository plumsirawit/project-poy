"""Exact dimensionless E01-04 sweep and stop clearance."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from polynomial import add, mul, scale, value, contact

ZERO, ONE = F(0), F(1)
Z = [0, 4, -4]
OFFSETS = (F(-1,8), ZERO, F(1,8))
YAWS = (ZERO, F(1,32), F(1,16))
LENGTHS = (F(1,2), ONE)
ALPHAS = (ZERO, F(1,2))
GRID = product(OFFSETS, OFFSETS, YAWS, LENGTHS, YAWS, ALPHAS)

def phase(b,d,h,L,k,alpha,stop):
    t = add([0,h*L], scale(Z,k)) if stop else scale(Z,h)
    center = [b+d,d*L] if stop else [b,d]
    erosion = add([F(1,32)],scale(mul(Z,t),alpha)) if stop else [F(1,32)]
    den = add([1],mul(t,t))
    polys = [add(mul(add(add([F(5,4)],scale(erosion,-1)),scale(center,-side)),den),
                 add([-1],add(mul(t,t),scale(t,-4)))) for side in (-1,1)]
    return polys, den

def solve(args):
    sweep, sd = phase(*args,False)
    stop, td = phase(*args,True)
    s = [contact(p,ZERO,ONE) for p in sweep]
    q = [contact(p,ZERO,ONE) for p in stop]
    end = [value(p,ONE)/value(td,ONE) for p in stop]
    accept = not any(s) and min(end)>0
    truth = not any(s) and not any(q)
    label = 'clear' if truth else 'missed_stop' if accept else 'sweep_refusal' if any(s) else 'stop_refusal'
    row = dict(zip(('b','d','h','L','k','alpha'),map(str,args)))
    row.update(sweep_clear=not any(s), final_gaps=list(map(str,end)), through_stop_clear=truth, verdict=label)
    if label == 'missed_stop':
        i = next(i for i,r in enumerate(q) if r)
        p = stop[i]
        proof = q[i]
        row['certificate'] = dict(wall=(-1,1)[i], polynomial=list(map(str,p)), **proof)
        if 'point' in proof:
            x = F(proof['point'])
            row['certificate']['gap'] = str(value(p,x)/value(td,x))
    return row

def results():
    rows = [solve(args) for args in product(OFFSETS,OFFSETS,YAWS,LENGTHS,YAWS,ALPHAS)]
    counts, paired = {}, {}
    index = {(r['b'],r['d'],r['h'],r['L'],r['k'],r['alpha']):r for r in rows}
    for k,a in product(YAWS,ALPHAS):
        key = f'k={k},alpha={a}'
        group = [r for r in rows if (r['k'],r['alpha'])==(str(k),str(a))]
        counts[key] = dict(Counter(r['verdict'] for r in group),unresolved=0)
        paired[key] = {}
        for name,ref in [('zero',('0','0')),('fixed_k',(str(k),'0'))]:
            transitions = Counter()
            for r in group:
                old=index[tuple(r[x] for x in ('b','d','h','L'))+ref]
                transitions[old['verdict']+' -> '+r['verdict']]+=1
            paired[key][name]=dict(transitions)
    return dict(cases=len(rows),counts=counts,paired=paired,unresolved=0,
                first_missed=next((r for r in rows if r['verdict']=='missed_stop'),None),rows=rows)

if __name__=='__main__':
    print(json.dumps(results(),indent=2))
