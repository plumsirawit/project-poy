# Project POY · 30-day research proposal

**Decision at day 30.** Which concepts, if any, merit a separately reviewed, unoccupied bench experiment? Deliver a reproducible comparison, counterexamples and a list of measurements that could change the decision. An inconclusive result is acceptable.

The computational phase has a ceiling of THB 100,000 and uses no hired specialists. It begins with local CPU runs. This document authorizes no expenditure, external compute jobs, hardware control, fabrication or human trials. AI may generate and challenge models. No learned component is required in the eventual device.

## 1. Define the task before optimizing it

Start in an ordinary daily wheelchair. Include requesting help, access to a private space, clothing management, positioning, toileting, washing and drying, redressing, departure, waste handling, cleaning and return to ordinary seating. Include aborts at every phase. A successful dock represents one step.

Record separately (i) episodes where a caregiver carries body weight, (ii) transfers between seating surfaces, (iii) assisted repositioning and clothing interventions, (iv) caregiver time including reset, (v) user requests and response delays. A mechanical transfer can score zero for (i) and still count for (ii). Unknowns stay unknown. A simulated workflow cannot establish actual comfort, hygiene or independence.

Design for one accessible hand, simple choices, variable posture, unexpected movement and intermittent communication. Never assume that a person will recognize or report a hazard in time. Use synthetic cases publicly. Exclude personal histories, exact home layouts, recordings and identifiable measurements.

## 2. Compare three concepts on the same task

| ID | Starting design and hypothesis | Critical challenge | What would disqualify the claim? |
|---|---|---|---|
| A | Rolling commode positioned over a toilet. Existing equipment may minimize custom hardware. | Compare starting on the commode with transferring to it from daily seating. Include an assisted transfer baseline. | A required chair change defeats a transfer-free claim. Any assumption of all-day suitability needs independent seating evidence. |
| B | Everyday wheelchair with configurable seating and an external dock. Keeping the same chair may eliminate chair changes. | Model the entire seat transition, including clothing, interrupted motion, posture excursions and loss of alignment. | A reachable pinch, support discontinuity, unrecoverable jam or required manual lift rejects that variant. |
| C | Everyday wheelchair with onboard collection. It may remove dependence on toilet geometry. | Model empty, partial and full states, changing center of mass, containment, removal, cleaning and unavailable service. | Uncontrolled release, inaccessible reset, instability or an unresolved recovery path blocks progression. |

For C, record external toilet docking as inapplicable. Test service access and internal alignment instead. Evaluate indoor mobility for all three. Include a common assisted route and a separate autonomous navigation study. A design receives no bonus for an omitted task.

## 3. Preregister the computational comparison

1. Freeze a versioned set of synthetic cases before tuning. Cross narrow and wide approaches, straight and turning routes, dry and reduced traction, centered and shifted loads, nominal and worn interfaces, available and interrupted power. Keep paired inputs identical where applicable. Mark each bound as hypothetical, sourced, measured or unresolved.
2. For each architecture allocate equal initial CPU time and number of design proposals. Track solver calls, wall time, failed runs, tokens and cost separately. Reserve 20% of the compute envelope for independent reruns and adversarial search. Report matched compute and matched trial comparisons.
3. Use deterministic baselines first. Compare each optimizer with a fixed grid or random search. Compare learned navigation with a classical planner under identical observations, dynamics and timeouts. If used, train at least five seeds per method and show per-seed outcomes. Keep a separate evaluation set sealed from optimization. An exposed evaluation set becomes development data.
4. Report minimum margins, worst witnesses, successful full cycles, false authorizations, failed recoveries, timeouts and unknown outcomes. For paired randomized scenarios report paired differences and uncertainty, including seed variation. Publish denominators and the sampling law. Adversarial failures establish existence. Samples alone cannot establish absence or population risk.
5. Keep unresolved safety constraints outside the objective. Eliminate failed variants within their stated scope, retain uncertainty labels, then compare remaining trade-offs in caregiver work, cost, time and energy. Do not force a winner. Report which input changes reverse a ranking.

## 4. Engineering work packages

| Days | Outputs for A, B and C | Verification and exit test |
|---|---|---|
| 1–4 | Workflow graphs, hazard register, parameter schema, baseline cases and prior art | Trace every step to a user, caregiver or machine action. Flag missing assistance. |
| 5–9 | Parametric CAD envelopes, collision meshes, simplified load paths | Regenerate from one versioned parameter source. Check units, reference frames, mass and dimensions across exports. |
| 10–14 | Kinematics, swept volumes, setbacks, reachable controls, interrupted configurations | Check extrema analytically where possible. Refine time steps and compare with independent geometry. Log minimum signed gaps. |
| 15–19 | Stress, deflection, tipping, braking and support reactions under load and tolerance variation | Compare with analytic fixtures and equilibrium. Use at least three mesh levels. Report output-specific convergence and unresolved contacts, singularities, fatigue and impact. |
| 20–23 | Route planning, approach, repositioning, service and retreat | Compare planned paths with dynamic replay under uncertainty. Record collision, failed stop, route completion and recovery. RL proceeds only if resources remain. |
| 24–27 | Finite-state control, timed faults and coupled counterexample search | Check invariants and progress. Replay discrete failures in continuous models. Document abstractions and unreachable cases. |
| 28–30 | Frozen evaluation, clean rerun and decision report per concept | Publish failures, sensitivities, costs, outstanding uncertainties and proposed independent tests. Mark unfinished work explicitly. |

This schedule is a target. Preserve all three baseline studies if time runs short. Reduce optimization and RL before cutting verification. The current [pilot](EXPERIMENTS.md) tests methods, with no architecture-level pass yet.

## 5. Model checking and failure discovery

Keep physical truth separate from sensor observations, controller commands and realized motion. Specify modes for travel, alignment or service, secured use, restoration, abort and recovery. Include independent help signaling in every mode.

- Check that hazardous motion requires actual engagement and adequate support, that incompatible motions cannot overlap and that restoring power cannot restart a suspended command.
- Bound stop latency and residual travel together. Test local power loss with the receiver still powered, whole-system outage, low battery, delayed messages, silent link loss and unacknowledged alerts. Distinguish sent, received, acknowledged and assisted. State power, fairness and responder assumptions for every liveness claim.
- Explore single faults, pairs and common causes such as shared references, contamination or a shared supply. Inject faults at transition boundaries, during motion and during recovery. Include a failed safeguard. Search for both dangerous acceptance and permanent refusal to operate.
- Start with hazard analysis from consequences as well as component failures. Log cause, phase, affected person, observable signal, mitigation, residual risk, test ID and evidence gap. Reopen the register after every discrepancy. Claim exhaustive coverage only for a precisely enumerated model.

## 6. Make physical conformance falsifiable

For every critical observable record the design revision, model and solver version, uncertainty set, prediction interval, numerical error, measurement method, required accuracy, rejection rule and evidence status. Separate uncertainty about parameters from uncertainty about the equations themselves.

| Observable | Competing assumptions | Later independent evidence |
|---|---|---|
| Interface clearance through approach | Rigid or compliant supports, assembly offsets, wear | As-built geometry and loaded displacement across held-out configurations |
| Deflection and support reactions | Fixed or flexible joints, asymmetric loading | Instrumented unoccupied load and repeated-use observations |
| Stopping and recovery | Instant inhibition or bounded delay with residual motion | Time-synchronized command, motion and power traces on a protected rig |
| Stability and containment | Fixed or shifting mass, traction changes | Independent unoccupied stability and containment tests |
| Human interaction | Reach, posture, fatigue, clothing, comprehension | Separate professional seating and usability assessment before any occupied study |

Freeze predictions before observing validation data. If a measurement with its uncertainty falls outside the prediction envelope, reopen the model. Overlap with an unacceptable region remains unresolved. A well-fitting model with intervals too broad for the decision is inconclusive. After calibration, validate on new held-out cases. No empirical observations are available in this phase.

A precise CAD model specifies intent. It cannot observe a particular joint, a defect or an unexpected interaction. Even exhaustive model checking leaves this inference open. No human use or construction release follows from the simulation results.

## 7. Resources and governance

Planning caps in THB, subject to separate authorization. AI inference 15,000, CPU 10,000, GPU 15,000, references 10,000, storage and reproducibility 5,000, contingency 15,000, unallocated reserve 30,000. Total ceiling 100,000. Start at zero incremental spend. No hiring, procurement or paid jobs in the initial loop. Use only compute authorized for this project.

See [loop protocol](LOOP.md) for the next bounded experiment, repeatability and stop conditions.

## Sources and scope

- [Direct-access wheelchair research](https://pubmed.ncbi.nlm.nih.gov/33337923/) and [integrated nursing wheelchair study](https://doi.org/10.1186/s12984-025-01751-4) provide design precedents.
- [FDA computational credibility framework](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/assessing-credibility-computational-modeling-and-simulation-medical-device-submissions) and [human factors guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/applying-human-factors-and-usability-engineering-medical-devices) inform the evidence plan.
- [ISO 14971](https://www.iso.org/standard/72704.html), [ISO 7176-8](https://www.iso.org/standard/64902.html) and [ISO 7176-14](https://www.iso.org/standard/72408.html) identify relevant risk, strength and control topics. Public summaries are starting points. Applicability, current amendments, full test protocols and local requirements need separate review. No compliance claim is made.
