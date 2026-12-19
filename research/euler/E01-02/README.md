# Euler E01-02 · Swept clearance through stopping

Baseline: `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`. Specification: [director assignment](https://github.com/plumsirawit/project-poy/pull/4). Independent results were frozen before examining any peer implementation. E00 reproduced byte-for-byte before implementation and in the regression run.

## Exact oracle

On the sweep interval the normalized gap equals

\[
g(u)=4au^2-(r+4a)u+1-c.
\]

For nonnegative curvature coefficient a, the minimum occurs at an endpoint or at the stationary point (r+4a)/(8a) if a is positive and the point is strictly interior. When a is zero the gap is linear. Beyond u=1 the slope is -r, so the minimum through stopping is the smaller of the sweep minimum and 1-c-r(1+L). Equality counts as contact. All arithmetic uses exact fractions. An independent completed-square formula and exact samples at 1/16 intervals check the oracle for all 625 tuples. The normalized results scale by positive initial gap D (10 or 2 mm).

| Per interface | Count |
|---|---:|
| Scalar completion | 115 |
| First contact during sweep after positive endpoints | 115 |
| First contact after sweep through stopping | 20 |
| False refusal | 0 |
| Correct refusal | 375 |
| All trials | 625 |

- Earliest sweep witness in (c,r,a,L) order is (0,0,1,0). Both endpoint gaps equal D. At u=1/2 the physical gap is exactly 0 mm.
- Earliest stopping witness is (0,1/2,0,1). The sweep ends at D/2, then reaches 0 mm at u=2.
- The minimum over every trial is -2D, or -20 mm external and -4 mm internal, at (1,1,0,1). This worst case is correctly refused by the endpoint rule.
- No false refusal is possible when feasibility requires strict positivity over the entire interval including both endpoints. Grid proportions are mathematical fixture counts.

## Recovery requirements

The [recovery graph and paths](recovery.json) trace the interrupted cycle for A from daily seating, A from commode seating, B following support loss, and C when service is unavailable. All four conditionally reach return, cleanup and reset with help and service available and optimistic physical confirmation. All four remain blocked at hold if help is unavailable. For C, available help combined with unavailable service reaches a service hold. For A and B, unavailable reset service blocks at restored daily seating. Even the optimistic graph therefore has noncompletion witnesses.

The hold transitions assume a stop and alert can be executed, and human assistance available is a Boolean input. Physical support, containment, response time, safe egress and actual transfer load remain unresolved. A needs a return seating transfer in both routes and an initial transfer from daily seating. B may require a rescue transfer or lift if the support path fails. C needs a containment envelope during waiting and an alternate service strategy. Personal cleanup, clothing and equipment reset remain explicit obligations. The graphs contain no guarantee that any nominally enabled physical transition can be realized or that a responder arrives eventually.

## Research judgment

Reject endpoint-only clearance as a sufficient guard within this challenge. The biggest uncertainty is evidence for the trajectory itself: the polynomial sag coefficient and stopping continuation are invented, while a real mechanism can have changing yaw, load-dependent deflection, velocity direction and discontinuities. Exact arithmetic removes rounding error in this oracle. It cannot quantify model-form error, and endpoint agreements do not constrain a possible interior minimum. Identical normalized counts provide no basis for ranking architectures.

Next, freeze a swept rigid-geometry model tied to hypothetical coupled pose, support and stopping limits. Compare a conservative interval or analytic minimum with dense sampling and challenge the bounds with a nonmonotone path. Specify which as-built loaded gap, displacement-versus-load and sensor-to-rest time observations could falsify the assumed envelope. Explicitly model recovery without an available caregiver or waste service and distinguish safe waiting from actual return and reset.

## Replay

From the repository root on Euler, supply a private output directory to `sbatch research/euler/E01-02/replay.sh <directory>` and route scheduler output to that directory. Node 22.4.0 and Python 3.10.12 passed four E01-02 and seven reporting tests. Two one-CPU jobs allocated 5 and 6 wall seconds and used 0.640 and 1.466 aggregate CPU seconds respectively (total 2.106; requested maximum 240). No seeds, GPU or paid compute.

| Artifact | SHA-256 |
|---|---|
| E00 JSON | b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37 |
| sweep.json | 7cbe739648990430caf074d83f93ae9ea76c10840cde55af8526de68312a8131 |
| recovery.json | ca2901c376ff3f8de8ff53eee3af09f4047d557cedeb4ab19362983307b505f3 |
