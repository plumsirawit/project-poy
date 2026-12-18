# Results and independent opinion

Permanent cancellation fails the synthetic unattended-hold criterion. The table counts unique affected traces and affected ticks over 2,048 traces and 10,240 scored ticks.

| Escalation rule | Unattended without escalation, traces | Unattended without escalation, ticks | Escalation during presence, traces | Escalation during presence, ticks |
|---|---:|---:|---:|---:|
| First arrival | 1792 | 4072 | 0 | 0 |
| Previous absence | 1792 | 2512 | 1792 | 2512 |
| Current absence | 0 | 0 | 0 | 0 |

Each route contributes 512 traces and 2,560 scored ticks. Per route there are 488 traces with an unattended hold and 1,266 such ticks. Equal route outcomes follow from the shared model and are a consistency check.

| Route | Final support unmet | Final seating unmet | Final reset unmet | Final stage ≥4 | Final stage 5 |
|---|---:|---:|---:|---:|---:|
| A daily start | 244 | 478 | 506 | 34 | 6 |
| A commode start | 244 | 478 | 506 | 34 | 6 |
| B jam | 244 | 478 | 506 | 34 | 6 |
| C full | 244 | 478 | 506 | 34 | 6 |
| All | 976 | 1912 | 2024 | 136 | 24 |

The unmet categories overlap. Cleanup can remain incomplete after seating, as in 28 of the 34 seated traces per route. The current-absence rule intentionally ceases escalation after seating even if cleanup remains outstanding.

## Witnesses and discarded hypotheses

Shortest scored missed escalation for both first-arrival and previous-absence rules occurs at tick 2. The lexicographic witness has P=100000, R=S=F=0. Its stages are 1,0,0,0,0,0. The first arrival is followed by absence and the single check resets. The permanent rule stays inactive at ticks 2–6, while the previous-absence rule resumes at tick 3.

Shortest stale-rule escalation during presence is P=010000, R=S=F=0 at tick 2. Stages are 0,1,0,0,0,0. Prior absence produces an alert even as the first support check occurs.

A stronger late departure example with recovery and service available is P=110000, R=S=1, F=0. Stage 2 persists from tick 2 through tick 6. The permanent rule misses all four unattended ticks, and the stale rule misses tick 3. The current-absence rule covers each of these ticks.

The hypothesis that first arrival suffices is rejected. The hypothesis that previous-tick absence eliminates unattended misses is also rejected. The current-absence rule has neither scored misses nor presence alerts across this enumerated model, by construction. The equal affected-trace counts for the two failing rules coexist with different durations of missed escalation. No independent peer result was inspected, so comparison conflicts remain unassessed.

## Omitted dependencies

- A daily start requires an available, suitable assisted return-transfer path to the daily wheelchair, including support during the transfer.
- A commode start requires readiness of ordinary daily seating and a viable transfer from the commode.
- B jam requires access for recovery while continuous posture support is maintained during the jam and release.
- C full requires accessible containment and collection exchange with waste isolated throughout service.

Each dependency is compressed into a constant bit or milestone and needs separate evidence. An actual responder may be present yet unable to provide the required assistance. Observed presence, actual support, alert delivery and actual response are distinct. Synthetic ticks carry no physical duration or safe-hold interpretation. No probability, architecture ranking, physical safety or full workflow claim follows.

Opinion: reject permanent first-arrival cancellation within this contract. Retain current-absence escalation as a candidate for further computational study, with stale presence, alert delivery and cleanup obligations modeled separately. The owner should decide whether to refine those dependencies before any further experiment.

## Reproduction

Node 20.19.6 E00 output matched results.json byte-for-byte. Python 3.12.3 passed all seven coordination report tests. Replay assertions passed, including tick-4 fault ordering, late departure, stale presence, interrupted check, absorption and failed recovery. A clean temporary directory containing only replay.py reproduced both output files byte-for-byte.

From the repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 research/ribeiro/E01-06/replay.py <existing-empty-output-directory>
```

Compare outcomes.csv and summary.json with the archived versions. The archive contains 2,048 data rows plus a header. SHA-256:

- results.json (baseline) b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37
- replay.py 3418a0ed3cf97f93d45c7e4e2a87e0ed73ab4ec374c1f06058b2db41e49915d3
- outcomes.csv 4b527a247c21ad0dd022b9fef5d3c3d44d69fb11a1890063fbb2d79f2d62922b
- summary.json 744c9eaec016535489bcb72208970bdd4564d0fb412ea2090d292fb3e9687e74

Measured replay and clean replay each took 0.09 wall seconds and 0.08 user CPU seconds with 0.00 system seconds at displayed precision. E00 and report tests took 0.12 and 0.06 wall seconds respectively. Scheduler accounts for aggregate resources and assigns the tested revision. No GPU, external compute or spend was used.
