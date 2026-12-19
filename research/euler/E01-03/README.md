# E01-03 Euler · Coupled offset and yaw

Common base `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`. The director specified a 162-case synthetic dimensionless rectangle model in PR #7. E00 reproduced byte-for-byte before implementation. No peer implementation was examined before freezing.

## Exact clearance and sign certificate

For t = tan(yaw/2), the lateral projection of the rectangle is
\[
P(t)=\frac{1-t^2+4t}{1+t^2}.
\]
Over the specified domain 0 ≤ t ≤ 1/16, sine and cosine have nonnegative signs. With wall sign s = ±1 and center x=b+du, multiply the signed wall clearance by the positive denominator to obtain the rational polynomial
\[
p_s(u)=(5/4-e-s(b+du))(1+t^2)-(1-t^2+4t).
\]
A strictly positive value is required at both walls at every instant. Substituting the specified quadratic sweep or linear stop yields degree at most five or three respectively. At nonpositive endpoints a contact witness is immediate. Otherwise any real root in the open interval constitutes contact, including repeated roots. The Sturm sequence (polynomial, derivative, successive negated remainders) counts distinct roots by the difference in sign variations at the interval endpoints. Exact rational arithmetic avoids rounding ambiguity. The certificate bisects an interval while retaining a root count, or records an exact rational root. A certificate in a phase establishes contact existence in that phase, and does not necessarily locate the earliest root across the two walls.

The tests independently project all four corners using rational trigonometry at selected exact points. They include a repeated root at 1/3, contact at the endpoint and a zero polynomial, and compare dense samples with every certified positive case. There is no numerical unresolved case.

| Outcome | Count |
|---|---:|
| Completion | 69 |
| False acceptance, first contact sweep | 24 |
| False acceptance, first contact stop | 0 |
| Correct refusal, first contact sweep | 57 |
| Correct refusal, first contact stop | 12 |
| False refusal | 0 |
| Unresolved | 0 |

The lexicographically first false acceptance is (b,d,h,L,e)=(-1/8,0,1/32,0,1/32). Every checked endpoint gap is 3/32. The negative wall has a certified root in [2087/8192,4175/16384]; its midpoint-of-sweep clearance at u=1/2 is -957/32800. All gaps are dimensionless. No false acceptance first occurring after u=1 was found. Twelve cases are refused because they first contact in that phase. The first of these is (-1/8,1/8,1/32,1,1/32), whose last sampled gap is -957/32800.

The negative search after u=1 is specific to this grid. For t in [0,1/16], the derivative P'(t)=4(1-t-t²)/(1+t²)² satisfies 2 < P'(t) ≤ 4. Each wall clearance derivative during stopping is -sd-hP'(t). For h=0 it is constant. For h=1/32, a wall with -sd=1/8 is nondecreasing, and the other possibilities are nonincreasing. For h=1/16 all are decreasing. Every wall therefore achieves its minimum at an endpoint of that phase in this grid. More general pose or load trajectories may violate this property.

## Recovery and opinion

The four routes in recovery.json vary responder and service availability separately. With no responder, each stops at a hold whose support remains unproven. A requires a return transfer from both starting seats, and starts on a separate seat in the daily-chair route only after an initial transfer. B's jam requires a viable safe restoration or rescue path. C's full collection remains in a service hold with uncertain containment if service is unavailable, even with a responder. A and B may conditionally restore daily seating before service arrives, yet cleanup and reset remain blocked. All modeled successes explicitly depend on optimistic physical confirmation; no occupied or empirical evidence exists.

Reject three-point acceptance in this geometry. No architecture ranking follows from these normalized fixtures. A key model-form error is the prescribed smooth half-angle path and constant deduction e: an actual loaded joint can deform nonmonotonically, change contact or move abruptly, and the infinite channel omits vertical and finite-entry geometry. The next bounded computational test should couple a pose-dependent compliant support with a nonmonotone stopping trajectory, then challenge certified interval bounds against analytic fixtures and separately check recovery reachability with failed support and absent service.

## Reproduction and resources

Run `sbatch research/euler/E01-03/replay.sh <private-output-directory>` from the root, routing scheduler output privately. Node.js 22.4.0 and Python 3.10.12 ran four checkpoint tests and seven reporting tests successfully. E00 and the result files are compared byte-for-byte on replay. The initial worker pickup was blocked before a job was submitted. On the authorized corrective attempt both one-CPU jobs ran for five allocated wall seconds each and consumed 0.626 and 1.712 CPU seconds, respectively (total 2.338; requested ceiling 240). No GPU, paid compute or seeds.

- E00 SHA-256 b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37
- geometry.json SHA-256 2fc125f2d70eed3ebe15f4b47023fdb60147fc89684d029249aac829895a34ef
- recovery.json SHA-256 5aab83a5bc1bb32c12d6cadff7363075d5e6b49cd110e967b8cb4d7a86456be6
