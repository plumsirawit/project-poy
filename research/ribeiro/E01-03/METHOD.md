# E01-03 Ribeiro independent checkpoint

Base: 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2.
Synthetic dimensionless straight channel. No random draws or seeds. The 162 inputs
are the director's Cartesian grid in ascending (b,d,h,L,e) order. E00 reproduced
byte-for-byte (198 checks) and all seven report helper tests passed. The E01-02
counts and workflow observations in the assignment are historical inputs to this
batch; this experiment neither reruns that batch nor accesses peer results.

## Hypothesis and method

Three-point positivity at 0, 1 and 1+L might imply positive clearance throughout.
An accepted path with any nonpositive intermediate gap falsifies that claim.
For each of the four corners (x,y) = (±1,±2), compute its lateral coordinate
b+du+x cos(yaw)-y sin(yaw). With t=tan(yaw/2),
cos(yaw)=(1-t²)/(1+t²), sin(yaw)=2t/(1+t²).
The minimum of the eight signed wall gaps includes erosion e on both walls.

Point tests use exact rational arithmetic, including equality. Independently
bound each corner over each interval by bounding its translation and sine and
cosine factors separately. On each phase t is nonnegative and at most 1/16;
include the quadratic vertex at u=1/2 when contained in the sweep interval.
Cosine is decreasing and sine increasing over this t range. Add signed interval
terms and take both wall gaps for each corner. The minimum of their lower bounds
and the minimum of their upper bounds enclose the minimum gap throughout the cell.
These bounds conservatively allow dependency between offset and rotation to vary.

Recursively bisect any cell whose bounds cannot certify strictly positive gap
or wholly nonpositive gap. Test both endpoints and midpoint exactly. Stop
subdivision at depth 16 per phase, including degenerate stop intervals of length
zero. A nonpositive sample certifies contact; an all-positive cover certifies
clearance; otherwise retain unresolved classification. If sweep is unresolved
and stop has contact, first phase is unresolved. Classify initial contact
separately; contact at u=1 belongs to sweep. A sample witness is not a certified
first contact time. Each mixed cell at final depth is retained with endpoints
and exact gap bounds even when another cell already proves case contact.

## Results

| Depth | Clear accepted | Accepted sweep contact | Rejected sweep contact | Rejected stop contact | Unresolved cases | Unresolved cells |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 63 | 24 | 57 | 6 | 12 | 134 |
| 4 | 69 | 24 | 57 | 12 | 0 | 203 |
| 8 | 69 | 24 | 57 | 12 | 0 | 185 |
| 12 | 69 | 24 | 57 | 12 | 0 | 205 |
| 16 | 69 | 24 | 57 | 12 | 0 | 205 |

Depth zero unresolved cases split six accepted and six rejected. At final depth
there are 81 first sweep contacts, 12 first stop contacts, zero initial
contacts, 69 clear paths. Three-point acceptance occurs in 93/162 cases,
including 24 false accepts (24/93 accepted), zero false refusals and 69 correct
refusals. No first-stop false accept was found on this grid. The lexicographic
first false acceptance is (-1/8,0,1/32,0,1/32). All three observed gaps are
3/32; at u=1/2 the exact gap is -957/32800. The evidence retains each case,
phase and earliest tested contact witness. All 205 unresolved cells belong
to cases with certified contact; their boundaries leave onset time uncertainty.
Cell counts are not monotone because the partition changes. Exact rational
arithmetic removes rounding ambiguity, while interval dependency and
finite subdivision limit onset localization.

## Bound challenge

Compare 81 matched paths under nominal erosion 1/32 and actual erosion 1/16.
Of 28 nominally continuously clear paths, six now contact during sweep and
two during stop. Twenty remain clear. Of eight nominal first-stop contacts, two stay stop contacts and six move
to first contact during sweep.

| Nominal first phase | Actual first phase | Count |
|---|---|---:|
| clear | clear | 20 |
| clear | sweep | 6 |
| clear | stop | 2 |
| stop | stop | 2 |
| stop | sweep | 6 |
| sweep | sweep | 45 |

Among 42 nominal three-point accepts, 22 actually contact (20 sweep, two stop).
All actual case classifications resolve, with 143 mixed cells preserved. The
first newly contacting nominally clear path is (-1/8,1/8,1/32,0,1/32).
With actual erosion 1/16 its gap at u=3/8 is -100697/16791616, despite
positive actual endpoints 1/16, 3/16, 3/16.

## Recovery challenge

The evidence contains explicit dependency chains for interrupted workflows.
These are minimal synthetic recovery abstractions, conditional on the preceding
task and an available helper. Both A starting-seat histories end with return to
daily seating and service reset. Removing return transfer leaves both stalled
after help. A commode start therefore still requires a transfer if the target
is ordinary daily seating. For B, help alone cannot confirm support; removing
confirmation during a jam leaves release and seating restoration unreachable
under the guarded chain. If release is allowed despite the missing confirmation,
support is unverified and its physical continuity remains unknown. For C,
removing collection removal prevents daily seating and reset in this chain.
With help but absent service, A and B reach their pre-reset states, C stalls
before collection removal. These optimistic chains assume successful clothing,
handling, transfer, containment, aid, cleaning and other prerequisite steps.
They expose a necessary transition, without measuring caregiver labor,
determining actual support truth or establishing full workflow feasibility.

## Interpretation and limits

Discarded hypotheses: three-point positivity guarantees passage; assumed
erosion remains protective if actual erosion doubles; available help alone
guarantees recovery. The zero-depth scans leave 12 cases ambiguous, resolved
by further subdivision. There is no observed conflict between exact sampled
gaps and rational interval bounds. Previous E01-02 counts concern a different
model and cannot be pooled. No peer result was inspected.

The rectangle, straight channel, prescribed path, yaw coupling, rigid shape
and spatially uniform erosion are model assumptions. Actual clearance would
require as-built geometry and loaded displacement observations across configurations,
time-aligned pose and residual motion observations, and independent support,
jam and containment evidence. These measurements must challenge the model
before any separate physical review. The most consequential sensitivity here
is unknown erosion and coupled yaw/offset. No architecture ranking follows.

## Reproduction and evidence

Python 3.12.3, Node 20.19.6, single CPU affinity, no dependencies, GPU, network
or spend. From repository root:

    node pilot.js > /tmp/poy-pilot-reproduced.json
    cmp results.json /tmp/poy-pilot-reproduced.json
    PYTHONDONTWRITEBYTECODE=1 python3 research/ribeiro/E01-03/experiment.py > /tmp/poy-e01-03-reproduced.json
    cmp research/ribeiro/E01-03/evidence.json /tmp/poy-e01-03-reproduced.json
    PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s coordination -v

Clean reproduction in a new temporary directory from copied source and frozen
baseline returned identical bytes for both experiments. The final scan took
5.63 seconds wall and 5.59 summed CPU seconds on replay. Three scans (including
the intermediate recovery-chain revision) consumed approximately 17 CPU seconds
in total, plus baseline, helper checks and ordinary shell activity. Resource
metadata is finalized by the scheduler. No Git changes were made to tracked
baseline files, branch or history.

SHA-256 ordered grid (compact JSON array of case arrays): 68ae973619d7939b29bf8616bc6feb7ffa5ab68d374d5d165371823f564236a7
SHA-256 experiment.py: 9b3935cf4ec70508d2ebb835a1feb06df3cc643f9f5a89baa6994d6b3565a674
SHA-256 evidence.json: 4ac2083a0fe1e4906f9acbe55850298f585e9856aa1b3dca2586f553021a0a3a
SHA-256 E00 results.json: b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37
