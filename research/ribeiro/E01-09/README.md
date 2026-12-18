# E01-09 independent synthetic replay

Base: 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2.

Hypothesis before execution: extending cancellation through ordinary seating (b) and accumulating failures across restoration and return (c) may improve delivery for traces ending at stage 3. Falsifiers: a paired inclusion violation, or any residual final-stage-3 miss under c for the claim of complete closure. No architecture ranking is hypothesized.

The four routes are A daily, A commode, B jam, C full. G represents route restoration, including B jam support and C containment/exchange. R represents supported return, including both A starting-seat transfer contexts. S represents reset and L first-send loss. All gates are crossed identically for all routes, with no empirical frequencies. Start at verified support stage 2. D counts prior failed present ticks at stage 2. Stage updates precede alert actions. Absence is independently flagged when post-stage is below 4. The eight-tick horizon truncates retries.

The primary replay advances one tick at a time. The independent milestone calculation uses the ordered present ticks to derive restoration, return and reset, then selects failure ticks and admissible send times. Both produce full serialized rows and must agree byte for byte. The generator checks paired delivery inclusion and accounting. Rows are streamed in listed route order, then lexicographic P,D,G,R,S,L order (0 before 1, D=0 before 3). Each row contains 8 post-stage digits, the 8 absence flags, then trigger, send and delivery pulses for a, b, c in that order, all in tick order. ASCII LF terminates each row. No random seed is used.

Reproduce with Python 3.12, standard library only, from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 research/ribeiro/E01-09/replay.py --rows /tmp/E01-09.rows > /tmp/E01-09.json
diff -u research/ribeiro/E01-09/results.json /tmp/E01-09.json
sha256sum /tmp/E01-09.rows
```

E00 prerequisite: Node 20.19.6 pilot output matched archived results byte for byte (198 checks); all seven report unit tests passed. Local CPU only, no peer inspection, network, GPU or expenditure.

## Frozen findings

All 32,768 rows agree byte for byte between the tick model and independent milestone replay. A fresh copy of the generator in a temporary directory produced identical JSON and ASCII rows. SHA-256 of the regenerated rows:

`4113d45f06e4fa310b6199afb11f70dc1334c4d5acef9148846dfd6155a8382b`

Measured replay CPU time was approximately 1.9 seconds per invocation, including the oracle. Three invocations (including the clean reproduction) totaled under 6 CPU seconds; baseline and validation runs were also local and within the allocation. The scheduler supplies final aggregate accounting.

The full 48-cell table (policy × D × L × final stage) is in [results.json](results.json), along with paired gains, final-3 misses split by D, L, R, last-tick trigger and return opportunity, and full witness rows. Omitted split cells have zero traces. Counts are summed over the four equally crossed routes.

| Policy | Traces | Triggered | Sends | Delivered | Never triggered | Triggered undelivered | Final-3 delivered / 7,936 |
|---|---:|---:|---:|---:|---:|---:|---:|
| a | 32,768 | 21,024 | 28,944 | 18,432 | 11,744 | 2,592 | 2,656 |
| b | 32,768 | 21,024 | 30,528 | 20,016 | 11,744 | 1,008 | 3,728 |
| c | 32,768 | 23,632 | 34,160 | 22,344 | 9,136 | 1,288 | 6,056 |

Paired delivery inclusion a ⊆ b ⊆ c holds for every trace. There are 1,584 b-only gains over a (1,072 final 3, 396 final 4, 116 final 5), all with D=3,L=1. There are 2,328 c-only gains over b, all ending at stage 3 with D=0. The combined gain is 3,912. The increased send count and additional triggered-but-undelivered events under c remain relevant service costs.

## Boundary challenges and residual misses

Shortest paired differences are ordered by earliest successful delivery tick in the gaining policy, then fewest present ticks, then first enumerated row. All of these witnesses apply identically across routes.

- a→b: P=11110000, D=3,G=1,R=0,S=0,L=1. Tick 3 fails and triggers, dropping the first send. Tick 4 restores to stage 3. Policy a cancels before retry, while b delivers on tick 4. A stage-3 cancellation thus discards an otherwise available retry.
- b→c (also a→c): P=11110000, D=0,G=1,R=0,S=0,L=0. Tick 1 restores immediately, ticks 2–4 fail return. Policy c triggers and delivers on tick 4. Neither a nor b ever triggers.
- No return opportunity: P=00000001, D=0,G=1,R=1,S=0,L=0. Restoration occurs at tick 8; no later present tick permits return. Even c has no failure trigger. The same trace with R=0 cannot establish a blocked return.
- Blocked return with insufficient failures: P=00000011, D=0,G=1,R=0,S=0,L=0. Stage 3 begins at tick 7 and return fails once at tick 8. c never triggers.
- Service cutoff: P=00001111, D=0,G=1,R=0,S=0,L=1. Restoration at tick 5 and three failed returns trigger c at tick 8. Its first send drops and the retry falls outside the horizon.
- Absence retry: with P=11100000,D=3,G=1,L=1, the first trigger drops at tick 3; tick 4 is absent and remains at stage 2, so all policies deliver on tick 4. Absence does not reset the failure count or inhibit sending.

Of the 1,880 final-3 misses under c, all have D=0. 1,600 never trigger: 256 have no present return opportunity (128 each for R=0 and R=1), and 1,344 have at least one blocked return but fewer than three cumulative failures (R=0). The other 280 have R=0,L=1 and trigger at tick 8, so service is truncated after the first lost send. Further retries after tick 8 would deliver those 280 assuming the model's perfect feedback and single loss, provided ordinary seating has not been reached first. All R=1 final-3 traces lack a present return opportunity. The stage-2 misses are identical for all policies (3,584 never trigger and 1,008 trigger but miss delivery).

Extending cancellation through return eliminates the specific stage-3 cancellation loss in the model, but complete closure is falsified. Combined failure counting also leaves absence-driven and low-count failures. A separate absence flag is present in every row; it has no implied alert delivery or caregiver response. Stage 4 can hold indefinitely if S=0, and a final 4 or 5 can legitimately have no failure-triggered alert. No inference about real service availability, physical support, successful transfers, cleaning, containment, or response latency follows from these hypothetical gates. The routes have identical counts by construction. R should later be challenged with measured return opportunity and supported transfer constraints, G with actual jam recovery and containment/exchange constraints, and L with independently observed loss/feedback and retry availability. No physical phase is authorized.

No peer implementation was inspected. No disagreement occurred between replay methods. An initial witness-label formatting error consumed a generator during mask formatting; the serialized rows and their checksum were unaffected. The witness labels were corrected to directly join the presence bits, and the clean reproduction verified the final evidence. The complete-closure hypothesis is discarded, as is the hypothesis that extending cancellation alone catches failures after immediate restoration.
