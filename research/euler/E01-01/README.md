# E01-01 · Euler reference and evidence

The frozen E00 baseline is `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`. E00 reproduced byte-for-byte before E01 implementation. Node.js 22.4.0 ran the 198 pilot checks. Python 3.10.12 ran four E01 tests and seven reporting utility tests. All inputs are deterministic and there are no seeds.

## Scalar results

For normalized elapsed time \(s \in [0,t]\), the clearance is \(d_0(1-c-rs)\). Its minimum is at the end for nonnegative \(r\), including the constant case. The exact start and end also agree with grids of 1, 4 and 16 time increments for every case at both rate domains. Integer comparisons with denominator 16 independently check the fraction-based counts. Given \(r \le 1\) and \(t \ge 0\), \(1-c-t \le 1-c-rt\). Strict positivity of the lower bound implies feasibility throughout the interval for the continuous linear model.

The table applies **per interface**. The external A/B fixture starts at 10 mm and the internal C fixture starts at 2 mm. The signs coincide because each start gap is positive and only scales the normalized result.

| Domain | Rule | Scalar completions | False acceptances | False refusals | Correct refusals |
|---|---|---:|---:|---:|---:|
| 125 grid cases | Stale | 79 | 46 | 0 | 0 |
| 125 grid cases | Interval | 50 | 0 | 29 | 46 |
| 25 rate-violation cases | Stale | 6 | 19 | 0 | 0 |
| 25 rate-violation cases | Interval | 6 | 4 | 0 | 15 |

- The first interaction in lexicographic order is \((c,r,t)=(1/4,3/4,1)\). Compliance and drift alone leave normalized gaps of \(3/4\) and \(1/4\). Together they reach exactly zero. There are 17 cases with zero minimum in the grid and three in the challenge.
- With actual \(r=2\), the first interval false acceptance occurs at \((0,2,1/2)\). The predicted lower bound is \(d_0/2\) while the true endpoint is contact. The violation also produces strict interference at \((0,2,3/4)\), where the true minimum is \(-d_0/2\) and the guard predicts \(d_0/4\).
- At \((0,0,1)\) the gap stays at \(d_0\) throughout, but the interval guard refuses. A retry strategy needs its own progress analysis.
- The worst grid minima are −10 mm external and −2 mm internal. The challenge minima are −20 mm and −4 mm, respectively. These are synthetic signed gaps.

## Workflow requirements

[Executable graphs](workflows.py) specify each phase's actor and open requirements. Graph tests check reachability, ordered nominal phases, transfer obligations, and abort-to-hold edges at every nonterminal phase. The edges out of holds require human review and verified safe reentry to the interrupted phase. Availability of that transition, safe stop, independent alert delivery, acknowledgement and assistance all remain unresolved. An unavailable responder may leave a permanent hold. The graphs assume sequential work and record the nominal sequence as a hypothesis. Concurrent clothing, positioning, and restoral need separate review.

| Route | Open assistance and hidden work to test |
|---|---|
| A, start in daily wheelchair | Requires a change to the commode and a return transfer. Caregiver weight-bearing and repositioning are unknown for both transfers. |
| A, start on commode | Starts outside the daily-seating comparison and still includes the return transfer. Determine who performed the prior transfer or whether all-day commode seating is a credible separate assumption. |
| B, start in daily wheelchair | Determine whether clothing can clear the mechanism with one hand and whether support persists at every interrupted seat position. Include a potential emergency transfer or manual lift in the recovery model. |
| C, start in daily wheelchair | External toilet docking is inapplicable. Treat internal alignment, sealing, service access, full collection and unavailable service as distinct conditions. Service and cleaning can shift assistance and time to reset. |

Caregiver load, transfers, assisted interventions, caregiver time and response delays need separate accounting in a full workflow model. Here only modeled seating-surface transfers are counted structurally. Assistance effort and response times remain unknown.

## Research decision

Reject the stale rule within the scalar assumptions. Keep A, B and C inconclusive for advancement. For A, the stated daily-chair route already defeats a transfer-free claim. For B and C, a shared scalar result cannot distinguish support continuity from containment and service risk. The strongest objection to the proposal is that matched compute and trial counts can give a precise comparison without a common validated task or evidence that the chosen uncertainty bounds cover actual failures. In this fixture, the same normalized rate represents five times the physical gap loss per unit normalized time externally as internally. Likewise, completing a motion subtask says little about fallback labor and recovery.

The model gives hypothetical quantities to bound. Measure as-built, loaded minimum gap over the path for \(d_0\), displacement versus load and pose for the compliance component \(c d_0\), and time-synchronized relative motion and sensor-to-stop latency for the rate and time terms. Define physical time units and include motion through stop and residual travel. A static compliance offset misses sudden load changes, and a rate cap on rigid translation would miss pose-dependent clearance and abrupt support movement. The scalar fixtures are illustrative until each term maps to a design and a testable bound.

For the next computational checkpoint, freeze a coupled swept-gap and compliance test with offset, yaw, changing support and delayed stop. Challenge the linear bound with an interior minimum and a sudden support change. Require a separate interruption reachability test per architecture with unavailable assistance or service, and record transfer and caregiver obligations along the recovery path. A candidate fails the modeled guard if any accepted trajectory reaches contact before rest.

## Reproduction and accounting

From the root on Euler, supply a private directory for outputs and scheduler logs.

```sh
run_dir=$(mktemp -d -p "$PWD")
sbatch --output="$run_dir/%j.log" research/euler/E01-01/replay.sh "$run_dir"
```

The replay regenerates [the scalar results](scalar.json) and graph JSON, checks the E00 reference and matches the archived scalar result. SHA-256 values from the E01 run follow.

| Output | SHA-256 |
|---|---|
| E00 reproduced JSON | `b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37` |
| Scalar JSON | `51ac35cde562b8e712f60ec0f83adc39b4be891de9222728ce3f304a788c78f1` |
| Workflow JSON | `d18a6d6eb99f0ba9f55f9277333efcf976984b1f1f793c6452fdea9ab2f53049` |

The one-core runs used 3, 8 and 7 seconds of allocated wall time. Slurm reported 0.015, 0.631 and 0.753 CPU seconds, including the failed initial E00 shell launch. Total measured batch CPU was 1.399 seconds. Two rejected requests never allocated resources. Total requested capacity for the three jobs was 360 CPU seconds. No GPU or paid compute was used.
