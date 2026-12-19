# Ribeiro E01-01 protocol and workflow challenges

Baseline is `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`.
E00 must match the archived output byte for byte before running E01.
Start each channel at the absolute offset bound with yaw, shrink and growth
zero. Per E00 the external A/B gap is 10 mm and the internal C gap is 2 mm.

The hypothesis is that an observation of positive initial gap can authorize
contact, while the interval rule prevents that within its declared rate bound.
A false acceptance of the interval rule within the bound falsifies the second
claim. Hold the controller rules, initial gaps and compliance loss fixed
between the common grid and the bound-fault test. Change only the actual rate
to 2 in the latter, keeping the assumed rate at 1. Compare paired stale and
interval decisions with the same mechanical truth. Exact zero counts as
contact, and each feasible accepted trial counts as scalar completion.

Step forward from the post-compliance gap with constant normalized derivative
`-r`. Sample time zero and the requested endpoint. Compare rational stepping
at maximum steps 1/4, 1/7, 1/16 and 1/64 against a separately evaluated endpoint
expression. Nonnegative rates make the gap nonincreasing. Exact agreement is
expected for this differential equation. Compare first sampled contact time
against its analytic crossing time. Replay with binary64 accumulation and
record where a raw strict sign changes feasibility, without introducing a
tolerance into the common contract.

Keep input-grid effects separate from timestep effects. Supplement the
contract with eighth and sixteenth input grids and a three-point probe near
contact at observation age 3/4, with offsets of ±1/1024. Record counts,
sampled witnesses and the interval guard's worst accepted actual gap. These
deterministic grids and the outside-bound fault are hypothetical challenge
sets with no sampling law for population inference. No tuning or random seeds.

## Workflow challenges

In these abbreviated directed paths, the user requests assistance at any
stage, the machine must halt incompatible motion on interruption, and a
caregiver may provide assistance or reset. From each active stage, interruption
leads to hold and request help → assess actual support/containment and available
assistance → recover, return and reset, or remain blocked. Successful delivery
of help, safe holding and recovery are unresolved in all three concepts.

- **A, rolling commode.** Daily wheelchair → seat transfer → clothing
  preparation → approach and dock → use → wash and dry → redress → undock →
  return transfer to daily seating → caregiver cleaning and reset. For a
  commode start, enter at clothing preparation and retain return to daily
  seating unless the same commode qualifies as daily seating. Counterexample
  to a transfer-free workflow is a daily-chair start with two distinct
  required seating surfaces. Even a mechanically assisted transfer still
  changes seating surfaces. Record seat identity at the true start and finish,
  transfer count, load carried by a caregiver, clothing assistance and reset
  labor. Independent seating evidence would be needed for a commode-as-daily
  assumption.
- **B, configurable chair and external dock.** Daily seating → clothing
  preparation → approach and secure dock → transition support → use →
  wash and dry → restore seating → redress → depart in daily mode → clean and
  reset dock. A clear external channel can coexist with a support segment
  withdrawn before its replacement takes load. Interrupting motion in that
  interval can leave support unavailable during recovery. Test support
  reaction versus seat configuration, posture and interruption timing,
  including clothing intrusion, independent engagement, and residual travel
  after inhibition.
- **C, onboard collection.** Daily seating → clothing preparation → verify
  internal alignment and capacity → use → wash and dry → restore daily
  seating and redress → service, clean and reset. External toilet docking is
  inapplicable. A collector can align internally and complete one cycle but
  remain full or sealed in place when the service side is inaccessible. Travel
  in daily seating can resume while the next cycle is blocked. Check empty,
  partial and full mass and center of mass, containment during interruption,
  available service envelope, removal access and required labor. Model an
  unavailable service path explicitly.

For both scalar fixtures, map the starting gap to loaded signed clearance at
the actual observation and a stated pose. Map compliance to bounded loaded
displacement, drift to the maximum rate toward contact including residual
travel, and age to time from sampling through motion and stop. The normalized
clock needs a physical scale and synchronized observation, command and achieved
motion timestamps. No such mapping or empirical bound is available. The
scalar fixture is illustrative. The workflow challenges are logical
counterexamples under stated conditions and have no device-specific numerical
validation.

The next computational study should pair swept geometry with time-varying
support and service states. Start with B's interrupted support handoff, retain
A's full-cycle transfer accounting and C's unavailable-service fault, and
check a reachable recovery state separately from clearance.

## Results and reproduction

From the repository root, run `node pilot.js > /tmp/poy-e00.json` and
`cmp results.json /tmp/poy-e00.json`. Node 20.19.6 completed all 198
assertions and reproduced SHA-256
`b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37`.
The host launcher failed initially. The unchanged pilot matched under Deno
1.46.3 and again with the installed Node binary.

Run `python3 research/ribeiro/step.py > /tmp/poy-e01.json` and
`cmp research/ribeiro/evidence.json /tmp/poy-e01.json`. The frozen run used
Python 3.12.3. Its parameter grids are declared in the script. Both fixtures
have the same classifications on each grid because normalization preserves
the gap sign.

| Domain per interface | Rule | Completion | False acceptance | False refusal | Correct refusal |
| --- | --- | ---: | ---: | ---: | ---: |
| Common (125) | Stale | 79 | 46 | 0 | 0 |
| Common (125) | Interval | 50 | 0 | 29 | 46 |
| Rate fault (25) | Stale | 6 | 19 | 0 | 0 |
| Rate fault (25) | Interval | 6 | 4 | 0 | 15 |

The first common-grid interaction occurs at (1/4, 3/4, 1). Each loss in
isolation leaves positive gap and their sum produces contact at the included
endpoint. The first interval false acceptance under the rate fault is
(0, 2, 1/2). The assumed normalized gap is 1/2 and the actual gap is zero.
At (0, 2, 3/4) the assumed gap is 1/4 and the actual gap is −1/2,
equivalent to −5 mm external and −1 mm internal. Conversely, (0, 0, 1)
is feasible with the full initial gap and the interval rule refuses it.

Exact stepping agreed with the endpoint oracle throughout. The maximum
common-grid delay from analytic crossing to detection at a sample was
1/6, 3/28, 1/24 and 1/96, in normalized time for steps 1/4, 1/7, 1/16 and
1/64 respectively. At step 1/7, raw binary64 feasibility disagreed in
8 common-grid and 2 rate-fault cases per fixture. The first common-grid
case (0, 1, 1) has a computed float gap of about +2.22e-16 at exact contact.
The tested binary step sizes had zero classification disagreements in those
domains. That result is specific to the inputs and schemes tested.

The eighth and sixteenth input grids each found smaller positive compliance
in the first interaction witness, 1/8 and 1/16 respectively. This follows the
continuous family (c, 1 − c, 1) for 0 < c < 1. Worst accepted in-bound
normalized gap falls from 1/4 on the common grid to 1/8 and 1/16 on the refined
grids, and to 1/1024 in the age probe. Both refined grids found zero interval
false acceptances. They give no positive uniform margin as accepted inputs
approach the strict decision boundary.

The strongest objection to a workflow claim is that the interval rule only
bounds one scalar displacement under assumed inputs. The rate fault defeats
that authorization, and even exact clearance leaves the transfer, support
handoff and service conditions free to fail. Retain all three concepts as
inconclusive, and require an explicit interrupted recovery path before
claiming successful full cycles.
