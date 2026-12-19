# E01-04 independent Ribeiro evidence

Base `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`. Synthetic dimensionless geometry, deterministic complete Cartesian grid of 324 tuples. No sampling distribution or random seed. No peer implementation consulted. All findings concern the specified rectangle and paths.

## Method and falsifier

The claim under test is that a strictly clear sweep and strictly positive final stop gaps suffice to exclude contact throughout the stop. One admissible tuple with both tests passing and any nonpositive stop gap falsifies it. A separate challenge asks whether the coupling term in clearance loss changes classifications at fixed overshoot. The null for that challenge is no paired classification change on this grid.

For corners `(x,y)` in `{−1,1} × {−2,2}`, rotate the corner and translate horizontally. Its horizontal coordinate is `b + d*u + x*(1-t*t)/(1+t*t) - y*2*t/(1+t*t)`. The left and right gaps are the minimum over corners of `5/4 - e + X` and `5/4 - e - X`. The eight signed corner gaps are evaluated directly with rational interval arithmetic. The sweep uses `u=p`, `t=4*h*p*(1-p)`, `e=1/32`. The stop uses `u=1+L*p`, `z=4*p*(1-p)`, `t=h*L*p+k*z`, `e=1/32+alpha*z*t`. In each phase `p` ranges over the closed unit interval.

`run.py` uses Python Fraction endpoints throughout. The interval operations enclose each arithmetic operation, including division by a strictly positive denominator. Each dyadic cell is certified clear when every corner gap has a strictly positive lower bound. A cell is certified contact throughout when any corner gap has a nonpositive upper bound. Otherwise bisect through depth 16 inclusive. At ambiguous leaves check both endpoints and midpoint exactly. Phase endpoints are checked separately. A phase is contact when any exact point or entire cell certifies contact, clear when all cells certify clearance, and unresolved otherwise. This conservatively distinguishes an unresolved leaf from an unresolved whole-phase verdict. All ambiguous leaves are retained even for phases with a certified contact elsewhere. Each leaf record is `[lo, hi, lower bound on minimum gap, upper bound on minimum gap]`. Dependency in interval arithmetic can widen bounds, but rational arithmetic introduces no rounding error.

The final sample is an exact stop endpoint. Both rules combine phase verdicts with contact overriding unresolved and unresolved overriding clear. No reverse discrepancy is possible when both are decided because the full path includes the early rule's checks. The archive contains all tuples in ascending numeric `(b,d,h,L,k,alpha)` order, exact final and contact-point wall gaps, phase leaf counts, ambiguous cells, all group and paired transition counts, and the first lexicographic missed-stop tuple.

## Results

| k | alpha | Cases | Both contact | Both clear | Missed stop | Unresolved | Added through-stop contacts vs k=alpha=0 | Added vs alpha=0 at fixed k |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 54 | 38 | 16 | 0 | 0 | 0 | 0 |
| 0 | 1/2 | 54 | 38 | 16 | 0 | 0 | 0 | 0 |
| 1/32 | 0 | 54 | 38 | 10 | 6 | 0 | 6 | 0 |
| 1/32 | 1/2 | 54 | 38 | 10 | 6 | 0 | 6 | 0 |
| 1/16 | 0 | 54 | 38 | 0 | 16 | 0 | 16 | 0 |
| 1/16 | 1/2 | 54 | 38 | 0 | 16 | 0 | 16 | 0 |
| Total | | 324 | 228 | 52 | 44 | 0 | | |

The early rule classifies 96 cases clear and 228 contact. Continuous through-stop classifies 52 clear and 272 contact. The 44 missed stops are 44 of the 96 early clear cases. Every paired change against zero overshoot and zero coupling is clear to contact in the full rule, with the early rule unchanged. The full transition matrices (including unchanged cases) are in `evidence.json`.

First lexicographic missed stop `(−1/8,0,0,1/2,1/32,0)`. The sweep has a constant left gap 3/32 and right gap 11/32, and both final gaps are identical to these. At stop midpoint `v=1/2`, `t=1/32`, `cos=1023/1025`, `sin=64/1025`; the two wall gaps are exactly −957/32800 and 7243/32800. The interval search also archives an earlier exact contact point. The sweep/final sufficiency hypothesis fails. The hypothesis that coupling creates additional verdict changes is unsupported on this grid: no paired changes at fixed k. Coupling can still reduce the interior gap whenever z and t are positive, and other inputs could move a clearance across zero. Zero overshoot produced no misses in either alpha group. There is no empirical or peer conflict to resolve at this independent freeze.

There are 480 ambiguous sweep leaf records across all cases (including repeated cached sweeps) and 422 stop leaf records. These are numerical enclosure uncertainty about individual cells. All whole-case verdicts are decided by clearance certificates or contact witnesses. There is no physical probability estimate. The geometry, trajectory and loss function are hypothetical; measured stopping displacement, yaw trajectory, time-correlated loaded clearance loss, assembly/wear tolerances, vertical geometry, support continuity, actual contact forces and recovery are unresolved. A certified model contact cannot establish device-level contact or injury frequency.

## Hold and availability challenge

The eight traces in `evidence.json` use a paired held state for A starting in daily seating, A starting on the commode, B and C. Each trace sends, receives and acknowledges an alert once. A dispatcher acknowledgment is modeled separately from a physically available responder. Removing responder availability after acknowledgement during a hold prevents modeled assistance and recovery authorization in all four cases. With availability retained, all four can receive modeled help under the optimistic assumption that the responder can act immediately and effectively. Both branches retain the hold; neither verifies full recovery, safe duration, clothing, cleaning, return or reset. A daily start still requires a seating transfer, A commode start has unresolved daily seating suitability/return, B needs interrupted-seat support and C needs containment and service recovery. C external toilet docking is inapplicable. Responder reachability, action capability, hold endurance, independent power and communication reliability require evidence. Receipt and acknowledgment alone cannot justify a liveness guarantee. This stress test makes no assumptions about actual response latency or physical caregiver capacity.

## Reproduction and freeze

Run from the repository root with Node 20.19.6 and Python 3.12.3 (standard library only). Set `PYTHONDONTWRITEBYTECODE=1`.

```sh
node --single-threaded pilot.js > /tmp/poy-baseline.json
cmp results.json /tmp/poy-baseline.json
python3 -m unittest discover -s coordination -v
python3 research/ribeiro/E01-04/run.py > /tmp/poy-e0104.json
cmp research/ribeiro/E01-04/evidence.json /tmp/poy-e0104.json
```

E00 matched its archived 198 checks byte for byte. All seven report tests passed. Exact equality contact and aligned-gap fixtures passed. A clean replay copied only the baseline inputs and experiment implementation to a new temporary directory, reproduced E00 and reproduced the experiment byte for byte. Single CPU affinity was verified before starting. The individual experiment and replay had 500 CPU second limits each. Measured experiment CPU was 13.80 s, wall 13.93 s; clean experiment CPU 8.38 s, wall 8.44 s. Original and clean baseline CPU were 0.05 and 0.04 s. Scheduler accounts for aggregate resources. No GPU, external computation, or incremental spend. No retries were needed.

SHA-256 of reproduced files:

- `run.py` — `f77d5e04905a013805cfacb8ddfd7b31648d83dfdfc602981f7e63d023d5db57`
- `evidence.json` — `e1d0e42957fcaecbfc072815a998b006f4d2cf40de7dbfe238fe1c6565159577`
- baseline `results.json` — `b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37`

Opinion: reject sweep-plus-final authorization within this model; treat all architectures as inconclusive for physical progression. Independent peer review should compare the tuple-level certificates and investigate any discrepancy. Measurement of loaded motion and clearance through stop, and a separate recovery study, would discriminate the assumptions. Scheduler will attach tested revision and resource metadata to the report, then publish through the authorized workflow.
