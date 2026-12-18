# E01-05 Ribeiro independent evidence

Base `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`. All values are synthetic, dimensionless coefficients. The supplied E01-04 equations define the reconstruction. No previous worker implementation was consulted.

## Hypothesis and method

Clearance loss at alpha = 1/2 can lower the continuous first-contact threshold relative to alpha = 0, even with identical sampled contact verdicts. A certified positive lower bound on the paired threshold shift in an agreeing case establishes existence. A paired interval containing zero leaves a decrease unresolved. The competing claim that agreeing samples imply equal thresholds is rejected below.

For each of the 54 lexicographically ordered (b,d,h,L) paths, evaluate the supplied sweep and stop gap

`G = 7/32 - abs(b + d*u) - f(t) - alpha*z*t`, where `f(t) = (4*t - 2*t*t)/(1+t*t)`.

Sweep has `u` in [0,1], `t = 4*h*u*(1-u)` and zero loss. Stop has `v` in [0,1], `z = 4*v*(1-v)`, `u = 1+L*v`, `t = h*L*v+k*z`. At the final stop endpoint, z = 0 and t = h*L, so the final gap is independent of k and alpha. At v = 0, the stop starts at the sweep endpoint.

On a subinterval, enclose the affine offset by its endpoints, and the bump by its endpoint minimum and endpoint maximum or its exact peak at 1/2. Enclose t by independent interval addition of its nonnegative terms. On the sweep t <= 1/16, and on the stop t <= 1/8. The derivative of f is `(4-4*t-4*t*t)/(1+t*t)^2`, strictly positive on this domain. The loss term is nondecreasing separately in its nonnegative arguments. Thus the extrema over the independent (offset,t,z) box occur among its corners, also including zero offset for the absolute-value cusp if contained. This enclosure permits combinations that the path cannot realize and can therefore be conservative. All arithmetic uses exact rational fractions. Each evaluated endpoint and midpoint is checked against the enclosure as a regression.

A clear classification requires a cover of the entire parameter interval with positive lower bounds. A contact requires a direct rational point evaluation with gap <= 0. Subdivide only ambiguous boxes, to depth 24 or at most 20,000 boxes per classification. Exhaustion returns unknown. No sampled positive value serves as a continuous proof.

For fixed v, `dt/dk = z >= 0`, and `dG/dk = -z*(f'(t)+alpha*z) <= 0`. Hence any stop contact persists for larger k, and the continuous minimum gap is nonincreasing in k. Continuity and compactness give a least contact k when contact exists. For retained paths, classify k = 0 and k = 1/16 first; then bisect the certified clear/contact interval. If a midpoint is unresolved, try the quarter and three-quarter points before retaining an unknown bracket. The archived lower bound is strictly clear and the upper bound has a direct contact witness. For thresholds K0 and K1/2, subtract the opposing bracket endpoints to enclose `K0-K1/2`; alpha monotonicity permits clipping the lower shift at zero. All 32 brackets have width 1/8192.

## Results

- Of 54 paths, 30 have sweep contact, 8 additional paths have a clear sweep but nonpositive final stop gap, and 16 satisfy both strict filters. Every discarded path and its evidence is retained in `results.json`.
- All 16 retained paths have a positive certified threshold decrease. All 32 thresholds are bracketed within the domain. No unknown classification or threshold remained. The smallest paired bounds are [3/2048, 7/4096], for (0,-1/8,0,1/2). The largest observed lower shift bound is 53/8192, with upper 55/8192.
- As an explicit sampled comparator, check the 17 v points j/16 at each k = i/64 (i = 0,...,4). Thirteen of 16 pairs agree across all five sampled contact verdicts. The remaining three disagree and are retained in the archive. The director did not stipulate a sample grid; this grid is a declared illustrative choice.
- First agreeing witness (b,d,h,L) = (-1/8,0,0,1/2). Both sampled verdict vectors are [clear, clear, contact, contact, contact]. Alpha 0 has bracket (97/4096,195/8192], with upper witness v = 1/2 and G = -598053/2148700448. Alpha 1/2 has bracket (43/2048,173/8192], with upper witness v = 1/2 and G = -387779445/1100001984512. The paired shift is bounded by [21/8192,23/8192]. In particular, at k = 173/8192 the loss case has contact while the zero-loss case is clear by monotonicity of its certified lower k. Equal sampled verdicts conceal a continuous threshold difference.
- The maximum number of boxes used by any interior threshold probe was 215, well within the cap.

`results.json` contains all path filters, lexicographically ordered threshold records by (b,d,h,L,alpha), clear lower-gap certificates, direct contact witness coordinates and gaps, all intermediate probes, paired shift bounds and sampled verdicts. Rational strings are exact. `null` indicates an unavailable endpoint or never-delivered acknowledgment, as appropriate.

## Recovery event replay

The four starts/faults are A from daily seating, A from the commode, B jam and C full. Each has nine combinations of old and current acknowledgment delivery (1, 2, never), replayed for each of three rules. Both acknowledgments at a tick are processed before the end-of-tick-2 deadline. Old is processed first for coincident arrivals; cancellation is absorbing in these rules, so order has no effect. A new current alert is issued at tick 0 and nobody arrives.

| Rule | Suppressed escalations per scenario (out of 9) | Total (out of 36) |
|---|---:|---:|
| Cancel on any acknowledgment | 8 | 32 |
| Cancel on current ID acknowledgment | 6 | 24 |
| Cancel on confirmed arrival | 0 | 0 |

Stale counterexample for every scenario: old acknowledgment at tick 1, current never, nobody arrives, escalation suppressed under the any-ack rule. Current counterexample: old never, current acknowledgment at tick 2, nobody arrives, escalation suppressed under both acknowledgment rules. The arrival rule escalates in all cases. The archive includes 108 direct traces and the replay asserts the independent Boolean counts against each trace. Acknowledgment processing and escalation do not establish actual help or physical recovery.

| Scenario | Support obligation | Seating obligation | Reset obligation |
|---|---|---|---|
| A daily start | Maintain support during any assisted transfer, positioning and abort | Return to ordinary seating, demonstrate any transfers and assistance | Restore commode, clean and make daily chair available |
| A commode start | Maintain support on commode and during onward transfer | Establish ordinary daily seating or independently validate all-day seating suitability, including return | Clean commode, restore accessible configuration and readiness |
| B jam | Maintain support through jam and isolated recovery motion | Establish usable daily seat configuration, count any required manual lift or transfer | Clear jam under independently verified support and stop conditions, restore interlocks |
| C full | Maintain support and stability during full-container hold and service | Preserve ordinary seating or record required relocation and assistance | Resolve containment, empty/clean and verify service readiness |

These are open obligations, not verified transitions. Alert delivery, responder availability, confirmation integrity, support under load, seating, clothing and cleanup remain unmodeled. No architecture is qualified for human use by the scalar fixture or the acknowledgment replay.

## Reproduction and scope

Python 3.12.3, Node 20.19.6, no packages, deterministic exact fractions, no random seeds. Use one allowed CPU affinity (replace CPU with an allowed index). The two geometry runs each measured 0.87 user CPU seconds, with 0.01 and 0.00 system CPU seconds respectively; scheduler accounts aggregate use including regression runs. Each geometry process had a 300 CPU-second limit. Baseline regression commands had a 60 CPU-second limit initially. No GPU, external compute or payment. Clean reproduction used a temporary extraction of the exact Git base plus the frozen run.py. Both E00 replays exactly matched results.json (198 checks); both report-helper test runs passed seven tests. The batch rerun matched byte-for-byte. The generic Node launcher failed to locate Node, then the supplied installed runtime worked. No computation regression failed.

```sh
export PYTHONDONTWRITEBYTECODE=1
# CPU is an allowed affinity index; Node is the installed Node 20 executable.
taskset -c "$CPU" "$Node" --single-threaded --v8-pool-size=1 pilot.js > /tmp/e00-repro.json
cmp results.json /tmp/e00-repro.json
taskset -c "$CPU" python3 -m unittest discover -s coordination -v
taskset -c "$CPU" python3 research/ribeiro/E01-05/run.py > /tmp/e0105-repro.json
cmp research/ribeiro/E01-05/results.json /tmp/e0105-repro.json
```

SHA-256, respectively baseline results.json, run.py (including parameter grid), E01-05/results.json:

- `b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37`
- `cbfed50cec36a159efeb8687340fbf7c278ba5339f094c96eb71120c06bd76cd`
- `8aadc713c8610fe907092298acb06bcde690a71bb37a1b52751323bcd375d6bd`

Opinion: reject sampled-verdict equivalence as a threshold-preservation criterion and acknowledgment-only escalation cancellation within these synthetic assumptions. The corner enclosure may be conservative but no unknown remained at this resolution. The modeled clearance loss coefficient and stop residual motion are hypothetical. Independently measured loaded clearance, time-resolved residual motion, and loss-versus-motion observations would challenge the threshold model; independently observed responder arrival, support, seating and reset would challenge the recovery abstraction. Keep architecture decisions inconclusive pending those measurements and separate review. No peer results were inspected; comparison remains for the coordinator after independent publication.
