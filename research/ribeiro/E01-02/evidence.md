# E01-02 Ribeiro evidence and opinion

Independent run from base 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2. No peer results were inspected. Scope is the owner's synthetic scalar fixture.

## Endpoint authorization rejected

Results per interface (external D=10 mm, internal D=2 mm each evaluated separately):

| Rule | Correct accept | False accept | Correct refuse | False refuse |
|---|---:|---:|---:|---:|
| Endpoint only | 115 | 135 | 375 | 0 |
| Exact samples n=4 | 115 | 0 | 510 | 0 |
| Exact samples n=7 | 115 | 20 | 490 | 0 |
| Exact samples n=16 | 115 | 0 | 510 | 0 |
| Exact samples n=64 | 115 | 0 | 510 | 0 |
| Conservative enclosure (any tested n) | 115 | 0 | 510 | 0 |

Each row is 625 cases per fixture. True sweep contact occurs in 490 cases, contact first after the sweep in 20, and clearance throughout in 115. Of the 135 false endpoint authorizations, 115 have first contact during the sweep and 20 after u=1. Positive normalization preserves classification, so the matching counts are a scale consistency check. Counts describe the synthetic enumeration only.

First lexicographic witnesses in (c,r,a,L) order:

| First contact | Tuple | u at minimum | Minimum g | D=10 mm | D=2 mm |
|---|---|---:|---:|---:|---:|
| Sweep | (0,0,1,0) | 1/2 | 0 | 0 mm | 0 mm |
| After sweep | (0,1/2,0,1) | 2 | 0 | 0 mm | 0 mm |

Sweep witness endpoints both equal D. After-sweep witness endpoints equal D and D/2. The global worst minimum is g=-2 at the first tuple (1,1,0,1), or -20 mm and -4 mm, respectively. Negative gap denotes overlap in the model.

## Refinement and conservative certification

| Subdivisions per segment | Certified clear | Certified contact | Unresolved (actual contact) | Maximum sample overestimate g | D=10 mm error | D=2 mm error |
|---|---:|---:|---:|---:|---:|---:|
| 4 | 115 | 510 | 0 | 1/16 | 5/8 mm | 1/8 mm |
| 7 | 115 | 490 | 20 | 1/49 | 10/49 mm | 2/49 mm |
| 16 | 115 | 510 | 0 | 1/256 | 5/128 mm | 1/128 mm |
| 64 | 115 | 510 | 0 | 1/12288 | 5/6144 mm | 1/6144 mm |

All unresolved cases are refused. No clear case is unresolved on this grid. At n=7 the first missed contact is the sweep witness above, with sample minimum 1/49 and exact enclosure [0,1/49]. Each of the twenty misses has first contact during the sweep. The higher sample count at n=7 misses the midpoint sampled by n=4. The grids are nonnested, and classification does not improve monotonically. The upper error decreases here. Zero sampled misses at n=4,16,64 are finite-grid negative results, and are insufficient to claim a general sampling guarantee. The chord enclosure remains valid for any nonnegative a within the stipulated polynomial and exact arithmetic. A zero lower bound is insufficient for acceptance.

## Numerical uncertainty and rejected hypotheses

The primary binary64 evaluation gives zero sample sign disagreements and zero case decision disagreements at every tested n for both fixtures. The expanded sweep expression also has zero sign disagreements in a supplemental replay of the same grid. This is a negative finding, in contrast to the E01-01 owner-reported binary64 disagreements on its different equation and grid.

A supplemental diagnostic uses the same first sweep witness but probes times adjacent to the exactly representable midpoint, outside the prescribed time subdivisions. At u=0x1.0000000000001p-1 (the next binary64 above 1/2), the exact value is 1/20282409603651670423947251286016; direct binary64 cancellation returns 0 while the equivalent square gives 4.930380657631324e-32. At the preceding binary64 time, the exact value is 1/81129638414606681695789005144064 while direct evaluation returns 1.1102230246251565e-16. The exact midpoint is contact in all representations. A floating point zero near tangency can conflate positive and zero clearance, and the error relative to true gap can be large. This probe changes no grid counts or continuous ground truth. The rational certificate avoids these arithmetic ambiguities. For nonrational or measured inputs, a separately validated outward-rounded enclosure would be needed.

Discarded hypotheses: endpoint positivity guarantees clearance through stopping (135 counterexamples); increasing sample count always removes misses (20 misses at n=7 following zero at n=4); binary64 agreement on the frozen grid guarantees agreement near tangency (adjacent-time counterexample). No peer conflicts can be assessed before independent publication.

## Architecture challenges

All three concepts remain inconclusive. The scalar gap has no load path, tissue, clothing, body motion, angular pose, force, braking dynamics or service-state model. Even a strict positive certified margin only qualifies this equation. Actual compliance c, drift r, transient excursion a and normalized stopping duration L require independently measured loaded displacement, synchronized time/position traces, swept geometry and stop latency/residual travel. A single time normalization assumes comparable speed histories; identify the physical sweep duration as well. A different time law, support motion, hysteresis or jam could invalidate the curvature bound. Pose and load variation require held-out validation.

- **B, support continuity in a jam.** Consider a hypothetical transition from support by the original seat to support by a dock-supported replacement. At the beginning the original support is engaged, then it retracts while the replacement is still moving, then the replacement seats. A jam or power loss in the middle can freeze both supports unavailable while gap remains positive (e.g. c=r=a=0). Endpoint support and a stopped motor cannot certify continuous load-bearing capability. This is a logical countermodel, with no evidence that this specific sequence is reachable in a real B. Measure reaction force and support geometry continuously over the full stroke under asymmetric dummy loading, including jam and power loss; test recoverability with a retained load path and no required manual lift. Need the mechanism sequence, load-path capacity, allowable support envelope and independent means of assistance.
- **A, hidden service dependency.** An ordinary wheelchair start requires a change to the rolling commode. A start on the commode depends on independent all-day seating suitability and how clothing is managed before toileting. A successful alignment could hide caregiver weight-bearing when dressing or returning to daily seating. Record both starts and the whole cycle including aborted docking, redressing and cleanup; independently determine seating suitability and whether clothing manipulation forces a lift or repositioning. The scalar test cannot settle the transfer claim.
- **C, hidden capacity and service dependency.** A positive internal alignment gap can coexist with a full collection module and unavailable caregiver or waste service. A seated user could face an interrupted cycle without containment, independent removal, or safe reset. Track full, partial, empty and service-unavailable states, including abort and return, and measure filled-module mass/center of mass, containment during movement, access to remove and clean it, and responder availability. Need a bounded full-state recovery path and evidence it does not require a chair change or body-weight-bearing assistance.

Opinion: reject endpoint-only authorization in this model. Retain the conservative enclosure as a candidate scalar verification method subject to independently validated trajectory and curvature bounds. Keep architecture decisions inconclusive and recommend the next computational discriminator be a coupled swept geometry and persistent support/recovery state model within a separately approved batch.

## Reproduction

From repository root (Python 3.12.3 and Node 20.19.6; no packages, no randomness):

    export PYTHONDONTWRITEBYTECODE=1
    node pilot.js > /tmp/poy-pilot-replay.json
    diff -u results.json /tmp/poy-pilot-replay.json
    python3 -m unittest discover -s coordination -v
    python3 research/ribeiro/E01-02/sweep.py > /tmp/poy-sweep-replay.json
    diff -u research/ribeiro/E01-02/results.json /tmp/poy-sweep-replay.json
    python3 research/ribeiro/E01-02/float_probe.py > /tmp/poy-float-replay.json
    diff -u research/ribeiro/E01-02/float_results.json /tmp/poy-float-replay.json

E00 reproduced byte-for-byte (198 checks), seven coordination tests passed. The pilot and both analysis scripts reproduced byte-for-byte from a fresh temporary directory populated solely with baseline and independent source files. Every exact enclosure passed the continuous oracle containment assertion. No regression failed. The primary sweep took 1.80 s wall and the clean replay 1.78 s wall; supplemental probes took 0.53 s and 0.55 s wall. Local CPU affinity comprised one logical CPU. Scheduler records cumulative resources, tested revision and publication.

SHA-256:

- baseline pilot.js: 0db5eae1cefc94242ce52e85286b6b4089d68e9907ed5d0220ba16fbdb8f62a4
- baseline results.json: b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37
- method.md: d632ac7b04c7cb0ba35853918d6274a0bb33cced99afe91a983cc4ac4c674672
- sweep.py: 618fb951220a91e20848b18cf96caf9f1ec0897346e9762b4a2e11249951dbba
- results.json: 4ddf95a30828e8216a885a57a245ca8be905cffb85074c2a7190e6bceaa94c6a
- float_probe.py: f4fc692717557f8a3825221da08c8038a365ef47c0f4bb28abbe6420087a2f54
- float_results.json: 4274dda8443dfadb36415fcd3c07c5bc6233dabdeab86a8f31acf0efcb8e640e
