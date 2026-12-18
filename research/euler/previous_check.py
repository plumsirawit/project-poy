"""Reproduce E01-03 labels using rational corner gaps and chord certificates."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
import json

def gap(b,d,h,e,u,sweep):
    t=4*h*u*(1-u) if sweep else h*(u-1)
    c,s=(1-t*t)/(1+t*t),2*t/(1+t*t)
    return F(5,4)-e-max(abs(b+d*u+x*c-y*s) for x,y in product((-1,1),(-2,2)))

def classify(b,d,h,e,lo,hi,sweep,depth=0):
    a,z=gap(b,d,h,e,lo,sweep),gap(b,d,h,e,hi,sweep)
    if min(a,z)<=0:
        return 'contact'
    if min(a,z)>3*(hi-lo)**2/8:
        return 'clear'
    if depth==18:
        return 'unresolved'
    mid=(lo+hi)/2
    left=classify(b,d,h,e,lo,mid,sweep,depth+1)
    right=classify(b,d,h,e,mid,hi,sweep,depth+1)
    return 'contact' if 'contact' in (left,right) else 'unresolved' if 'unresolved' in (left,right) else 'clear'

def results():
    counts=Counter()
    for b,d,h,L,e in product((F(-1,8),F(0),F(1,8)),(F(-1,8),F(0),F(1,8)),
                           (F(0),F(1,32),F(1,16)),(F(0),F(1,2),F(1)),(F(0),F(1,32))):
        samples=[gap(b,d,h,e,u,u<=1) for u in (F(0),F(1),1+L)]
        accepted=min(samples)>0
        sweep=classify(b,d,h,e,F(0),F(1),True)
        stop=classify(b,d,h,e,F(1),1+L,False)
        label='sweep' if sweep=='contact' else 'stop' if stop=='contact' else 'unresolved' if 'unresolved' in (sweep,stop) else 'clear'
        counts[('accepted_' if accepted else 'refused_')+label]+=1
    return dict(counts)

if __name__=='__main__':
    print(json.dumps(results(),indent=2))
