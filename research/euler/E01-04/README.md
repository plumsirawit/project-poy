# E01-04 Euler evidence

The model is dimensionless. For either wall with side sign s, the gap is
5/4 − e − s(b+du) − (1−t²+4t)/(1+t²). The yaw range gives 0 ≤ t ≤ 1/8,
so both sine and cosine are nonnegative. Multiplication by the strictly
positive denominator gives an exact rational polynomial. Positive endpoints
and zero distinct interior roots certify strict positivity. Sturm variation
counts include repeated roots, and endpoints at zero count as contact.
The sweep and stop are evaluated separately in their own unit intervals.

All 324 ordered tuples are in geometry.json. Each of the six groups contains
54 cases. Every group has 30 sweep refusals and eight stop refusals. The
remaining cases are clear or missed stop contacts.

| k | alpha | Clear | Missed stop | Unresolved |
|---|---|---:|---:|---:|
| 0 | 0 | 16 | 0 | 0 |
| 0 | 1/2 | 16 | 0 | 0 |
| 1/32 | 0 | 10 | 6 | 0 |
| 1/32 | 1/2 | 10 | 6 | 0 |
| 1/16 | 0 | 0 | 16 | 0 |
| 1/16 | 1/2 | 0 | 16 | 0 |

The paired transitions show no verdict changes from alpha alone at fixed k.
Overshoot converts six or sixteen baseline clear cases into missed stop
contacts. Across the grid, 44/96 authorizations conceal stop contact.
The first lexicographic witness has (b,d,h,L,k,alpha) =
(-1/8,0,0,1/2,1/32,0), constant sweep gap 3/32, final minimum gap 3/32,
and one distinct wall root in [2087/8192,4175/16384].
The other wall final gap is 11/32. Root isolation is exact and the bracket
width is 1/16384. This certificate establishes contact even without sampling
a negative point. The grid does not represent a probability distribution.

The prior E01-03 chord check uses rational transformed corner gaps and
the director's curvature bound of 3, with phasewise bisection to depth 18.
It reproduced 24 accepted sweep contacts, 69 accepted clear cases, 57 sweep
refusals and 12 stop refusals, with no undecided case labels.

The four interrupted holds in recovery.json retain unverified support,
no confirmed return to ordinary seating and no completed reset after an
alert is delivered with no responder. The support, seating and service
conditions are separate obligations. No actual support or response time
is established by the traces.

Numerical uncertainty is limited to the certified root location brackets.
Model uncertainty includes actual yaw and stopping profiles, compliance,
loaded geometry, vertical clearance and recovery support. A/B/C remain
unranked. Reject the continuous-sweep plus final-sample authorization in
this toy model. Actual response availability and measured stopping envelopes
would be needed to challenge the model assumptions.

Replay from the repository root via Slurm with one CPU, no GPU, and an
existing private output directory. Job 25241055 completed in 7 seconds wall
time with 3.508 CPU seconds, Node 22.4.0 and Python 3.10.12. E00 matched
results.json byte-for-byte; four checkpoint tests and seven report tests
passed. The evidence is independently generated before peer inspection.
