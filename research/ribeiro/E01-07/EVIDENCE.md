# E01-07 · Progress timer

Base: `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`.

## Hypothesis and method

Test whether an attempt-based progress timer can identify every permanent block with at least one failure while emitting zero alerts for a recoverable delay. Falsifier: one recoverable alert or one missed eligible permanent trace for every tested policy. The baseline is the separate absence alert, and the candidate adds consecutive or cumulative failure thresholds of 1, 2 or 3. Inputs and ordering follow the owner assignment exactly. All values are synthetic ticks, with no physical duration or distribution implied.

One deterministic standard-library Python sweep crosses four routes, eight presence bits, delay 0, 2 or infinity, service and fault bits. Each route has 3,072 traces, each delay has 4,096 across routes. The scalar state machine is checked against event-history replay on every trace, including individual failure bits and alert bits. The replay reconstructs counter values from the event history of the current fault epoch. Both implementations model ideal observations. Alerts are emissions; delivery, acknowledgement and actual assistance remain unmodeled.

Outputs are invariant across routes because route-specific prerequisites are abstracted into stages. Final support, route restoration, seating and reset mean final stage at least 2, 3, 4 and 5 respectively. Faults may invalidate earlier progress. Alerts are scored after ticks 2–8 inclusive, with absence evaluated using the post-tick stage. A success advances once and does not emit a stall flag. Counter values after route restoration have no effect until reset. Service only gates stage 4→5.

## Results (all four routes combined)

Cells below are flagged traces / flagged ticks. Divide every count by four for any single route. Zero cells include policies realized on no traces.

| Emission | D=0 | D=2 | D=∞ |
|---|---:|---:|---:|
| Absence | 3872 / 13392 | 4032 / 14264 | 4064 / 14336 |
| Consecutive 1 | 0 / 0 | 2272 / 3664 | 2272 / 4608 |
| Consecutive 2 | 0 / 0 | 848 / 848 | 992 / 1544 |
| Consecutive 3 | 0 / 0 | 0 / 0 | 360 / 504 |
| Cumulative 1 | 0 / 0 | 2272 / 3664 | 2272 / 4608 |
| Cumulative 2 | 0 / 0 | 1296 / 1296 | 1296 / 2240 |
| Cumulative 3 | 0 / 0 | 0 / 0 | 632 / 944 |

There are 2,272 eligible permanent traces with one or more failed attempts (4,608 failures total). The other 1,824 permanent-delay traces never attempt a failed recovery. D=2 likewise has 2,272 failed traces with 3,664 failures; D=0 has none.

| Policy | Missed eligible D=∞ traces | D=2 alerted traces later reaching stage ≥3 / their alert ticks | D=2 alerted traces with no observed later recovery / their alert ticks |
|---|---:|---:|---:|
| Consecutive 1 | 0 | 632 / 1272 | 1640 / 2392 |
| Consecutive 2 | 1280 | 448 / 448 | 400 / 400 |
| Consecutive 3 | 1912 | 0 / 0 | 0 / 0 |
| Cumulative 1 | 0 | 632 / 1272 | 1640 / 2392 |
| Cumulative 2 | 976 | 632 / 632 | 664 / 664 |
| Cumulative 3 | 1640 | 0 / 0 | 0 / 0 |

All stall emissions at finite D are transient-delay alerts by the generator's latent classification. The observed recovery column requires reaching stage 3 or beyond after an alert during the eight ticks; the remaining finite-delay alerts have insufficient follow-up. A reset may intervene between emission and later recovery. The finite D label supplies a bound per uninterrupted fault epoch if enough attempts occur.

| Delay | Final support | Final route | Final seating | Final reset |
|---|---:|---:|---:|---:|
| 0 | 2824 | 2112 | 1296 | 316 |
| 2 | 2824 | 632 | 240 | 32 |
| ∞ | 2824 | 0 | 0 | 0 |

## Shortest witnesses and challenges

Presence prefixes below may be extended with zeros, with S=0 and F=0 unless indicated. Stage histories are post-tick.

- First indistinguishable failed attempt: P=111, stages 122 in both D=2 and ∞, stall N=1 emits at tick 3. Two advances are required before attempting recovery.
- Two failures: P=1111, stages 1222 for both delays, N=2 emits at tick 4 for both timer types. This is the earliest possible two-failure prefix.
- Earliest distinction: P=11111, stages 12223 for D=2 and 12222 for ∞. At tick 5 both N=3 policies emit only for ∞. Only the third attempt can distinguish those delay classes. P=11100000 yields one failed attempt and misses ∞ under both N=2 and N=3 policies. The D=2 partner never demonstrates recovery in the horizon, despite being recoverable by construction.
- Intermittent absence: P=11101111, S=1, D=2, F=0 gives 12222345. Failures at 3 and 5 trigger cumulative N=2 at 5 but consecutive N=2 never fires. D=∞ instead gives 12222222 and cumulative N=3 emits at 6, consecutive N=3 at 7. P=11101000 is a two-failure example where consecutive N=2 misses despite cumulative N=2 emitting.
- Tick-4 ordering: P=11111111, F=1, D=2, S=1 yields 12212223. The failure at tick 3 is erased before tick 4's presence is processed, and failures occur again at 6 and 7 before success at 8. At D=0 the same inputs give 12312345; the stage-3 state before tick 4 still resets. The ordering cannot be replaced by a post-tick fault or by retaining prior attempts.

Across 4,096 matched D=2/∞ pairs, 3,464 have identical full observed presence/stage traces. The other 632 first diverge at the finite-delay success, after two failed attempts in the same fault epoch. The replay verifies 31,512 identical prefix ticks including 3,664 identical failed ticks before the first divergence. Inductively, absence and fault transitions are independent of D. A present attempt before the third in its epoch fails in both, so the full observable prefix remains identical until the finite-delay success. No deterministic classifier using only that prefix could correctly label both cases as distinct. A delay bound supports an inference only when the required attempt evidence exists.

## Discarded hypotheses and limits

N=1 captures every eligible permanent trace but flags every finite-delay trace that attempts recovery. N=2 retains finite-delay alerts and misses permanent traces. N=3 eliminates finite-delay stall flags under the specified bound but misses many eligible permanent traces, especially with intermittent absence. Cumulative counters improve coverage at N=2 and N=3 but cannot solve missing follow-up. No disagreement between independent representations was observed. No peer evidence was inspected.

One missing dependency for each route:

- A daily: independently verified assistance or mechanism for the return transfer to ordinary seating.
- A commode: availability of a supported return transfer from the commode to ordinary seating.
- B jam: verified continuous body support while freeing the jam.
- C full: verified containment during removal and exchange of the full collection module.

The result concerns an abstract timer only. Stage restoration is not physical evidence. The delay bound, responder availability, support verification, service, communication and alert delivery must be independently established before any physical inference. Opinion: retain absence and attempt-based progress emissions as separate indicators of unmet recovery needs. Reject the tested timers as universal permanent-block classifiers; keep architecture decisions inconclusive.

## Reproduction

Python 3.12.3, Node 20.19.6 for E00. Single CPU affinity, no random seeds or external dependencies. E00 reproduced all 198 checks with byte-identical archived JSON; seven reporting unit tests passed. The model regression covers intermittent absence, fault ordering, service gating and exact per-trace event replay. The scheduler records actual aggregate resource metadata and tested revision. The sweep and clean replay each took under two wall seconds on the authorized local CPU, within the 1,440 CPU-second allocation.

From repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1
node pilot.js | diff -u results.json -
python3 -m unittest discover -s coordination -v
python3 research/ribeiro/E01-07/replay.py /tmp/poy-lines.txt > /tmp/poy-results.json
diff -u research/ribeiro/E01-07/results.json /tmp/poy-results.json
sha256sum /tmp/poy-lines.txt
```

If the generic Node launcher fails, use the authorized Node 20 executable. The ASCII stream contains 12,288 lines of 57 characters plus LF (712,704 bytes), route order A daily, A commode, B jam, C full then lexicographic presence, delay (0,2,∞), S,F with binary zero first. Each line contains eight stage digits followed by seven columns of seven alert bits in the requested order.

SHA-256: `f48a98619618284f2b142d4c16cd9b077450053100a83b9d5d4f7b2eb314fa9a`.

Machine-readable counts and witnesses are in `results.json`. Omitted zero-valued conditional categories are zero. Raw lines are regenerable and require no repository copy.
