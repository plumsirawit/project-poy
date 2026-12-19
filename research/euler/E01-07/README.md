# E01-07 Euler — synthetic recovery stalls

Assignment: PR #14 comment 7838406247. Base: 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2.

The test enumerates 12,288 traces (3,072 per route). All ticks are synthetic; no durations or probabilities are inferred. A stall flag is emitted only on a failed attempt. Current absence uses post-tick stage <4 from ticks 2–8, independently of stall flags. The fault reset before tick 4 clears the counters and the stage when below 4. The finite delay is measured in attempts within that fault epoch. A successful attempt ends the consecutive failure run. Actual attempts and cumulative failures survive ordinary absence.

## Results

Each route yields the same counts. Each delay has 1,024 traces per route. Cells below give flagged traces / flagged ticks.

| Flag | D=0 | D=2 | D=∞ | Missed D=∞ among 568 traces with failure |
|---|---:|---:|---:|---:|
| Absence | 968 / 3348 | 1008 / 3566 | 1016 / 3584 | 8 |
| Consecutive 1 | 0 / 0 | 568 / 916 | 568 / 1152 | 0 |
| Consecutive 2 | 0 / 0 | 212 / 212 | 248 / 386 | 320 |
| Consecutive 3 | 0 / 0 | 0 / 0 | 90 / 126 | 478 |
| Cumulative 1 | 0 / 0 | 568 / 916 | 568 / 1152 | 0 |
| Cumulative 2 | 0 / 0 | 324 / 324 | 324 / 560 | 244 |
| Cumulative 3 | 0 / 0 | 0 / 0 | 158 / 236 | 410 |

Final stage attainment, per route (support includes later stages).

| Delay | Support ≥2 | Restored ≥3 | Ordinary seating ≥4 | Reset =5 |
|---|---:|---:|---:|---:|
| 0 | 706 | 528 | 324 | 79 |
| 2 | 706 | 158 | 60 | 8 |
| ∞ | 706 | 0 | 0 | 0 |

For D=2, 158 traces end restored. All 158 emit threshold-1 and cumulative-2 stall warnings, 112 emit consecutive-2. Among the 568 threshold-1 alerted traces, 410 have insufficient follow-up to observe restoration. Consecutive-2 and cumulative-2 alert on 100 and 166 finite-delay traces respectively that finish unresolved. These counts classify alerts by the full-trace outcome, including traces interrupted by a fault reset. The finite delay model permits eventual restoration given sufficient attempts after the last fault. For D=∞ the absence-only rule misses 8 traces even among those with actual failed attempts.

## Shortest witnesses and limitations

With S=F=0, presence prefix 111 produces stages 122. The first failure can be either finite or permanent. Prefix 1111 gives 1222 for both delays, including the second failure. Prefix 11111 yields 12223 for D=2 and 12222 for D=∞. No observation of presence and stage through the first two failures distinguishes the delays. These prefixes are shortest since reaching stage 2 takes two present ticks. The exhaustive paired check covered 31,512 identical tick prefixes before a third attempt and 1,296 paired second-failure prefixes (across all routes).

Prefix 11101 yields 12222 for both delays: cumulative-2 alerts on the second failure at tick 5, while consecutive-2 is cleared by tick 4 absence. This is the shortest interrupted two-failure witness. Continuing presence provides the third attempt on tick 6. Prefix 11111 is the shortest threshold-3 permanent alert. A threshold of three has zero stall flags for D=2, but misses 478/568 (consecutive) or 410/568 (cumulative) permanent failed traces within the horizon. Full presence 00000111 gives 00000122; the lone failure occurs at tick 8, so longer follow-up is essential. Presence 01111111 yields 01222222 for D=∞ and misses absence flags altogether, since its sole absence is tick 1 outside the scoring window.

The counts distinguish finite delay from a modeled permanent block using known simulation inputs. Observations alone cannot identify permanence at the first two failures. Even a third failure only rejects the specific D=2 hypothesis; other finite delays were excluded. The alert is emission; delivery, acknowledgment and responder capability remain unmodeled. Perfect observation of presence and stage is assumed.

All route transitions were held identical. Missing dependencies include a supported return transfer for A daily, ordinary-seating suitability and return transfer for A commode, mechanical support during jam release for B, and containment/exchange capacity for C. These are unresolved physical assumptions. The shared model cannot rank concepts. Recommend a progress escalation based on observed failed attempts with a cumulative history and a separate absence signal. Treat escalation as a request for assistance; permanent blockage needs additional evidence. The next falsifier is a longer finite delay with limited follow-up or unreliable alert delivery.

## Reproduce and evidence

Submit research/euler/E01-07/replay.sh to Slurm with an existing private output directory. The script reproduces E00 byte for byte, executes seven protocol tests, enumerates the traces and checks stage/counter invariants, reconstructs alert counters from event history and compares paired observable prefixes. The ASCII canonical lines have 57 digits plus LF, in assigned route then lexicographic presence, D, S, F order.

- Canonical SHA-256: f48a98619618284f2b142d4c16cd9b077450053100a83b9d5d4f7b2eb314fa9a
- Summary stalls.txt SHA-256: 7ddc79d9b69dc2d5cb788270534bcf31609807289c67968163718e4bfb502d53
- E00 SHA-256: b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37
- Slurm 25257841 completed; 9 allocated CPU seconds, measured 2.554 CPU seconds. Node 22.4.0, Python 3.10.12. The run had a single CPU and a 600-second wall cap.
