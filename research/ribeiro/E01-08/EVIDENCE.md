# E01-08 Ribeiro — independent synthetic replay

Base `36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2`.

## Hypotheses and method

Test whether retry guarantees receipt after one dropped send during a stall, and whether three failed attempts rule out full recovery. Falsifiers are a triggered trace ending stalled without receipt, and a triggered trace ending at stage 5, respectively. Compare one send (a), failure-triggered retry (b), and tick-triggered retry while still stalled (c). All 16,384 cases are enumerated, with no sampling or seed. The four architecture/start labels carry identical abstract transitions and equal weight. Each D,L group has 4,096 cases (1,024 per label).

`replay.py` implements tick-by-tick state updates and independently reconstructs the same rows from consecutive-presence pairs, ordered attempt indices and milestone times. The replay separates physical events from transmission scheduling. Its fault partitions the eight ticks into two epochs when F=1, because before tick 4 stage cannot exceed 2. Only the later epoch can trigger in that case. Every row is compared byte-for-byte in effect by comparing all nine fields before encoding. No peer work was inspected. Stage 5 is absorbing. Failures accumulate through absences except for the specified fault clearing. Service is required for 4→5, with presence required for all advances. Absence alert is a separate mask, including ticks 2–8 with absence and post-stage below 4. Receipt feedback is instantaneous and perfect; the first send alone is lost if L=1.

## Alert results

Send attempts count all sends, including first losses. Deliveries count successful sends (at most one per trace per policy). Undelivered resolved means triggered, no receipt, final stage ≥3. Undelivered still stalled means triggered, no receipt, final stage 2. Every trigger is in exactly one of these categories or delivered.

| D | L | Triggers | Policy | Sends | Deliveries | Undelivered resolved | Undelivered still stalled |
|---|---:|---:|---|---:|---:|---:|---:|
| 3 | 0 | 632 | a/b/c each | 632 | 632 | 0 | 0 |
| 3 | 1 | 632 | a | 632 | 0 | 240 | 392 |
| 3 | 1 | 632 | b | 632 | 0 | 240 | 392 |
| 3 | 1 | 632 | c | 816 | 184 | 184 | 264 |
| ∞ | 0 | 632 | a/b/c each | 632 | 632 | 0 | 0 |
| ∞ | 1 | 632 | a | 632 | 0 | 0 | 632 |
| ∞ | 1 | 632 | b | 872 | 240 | 0 | 392 |
| ∞ | 1 | 632 | c | 1000 | 368 | 0 | 264 |

## Recovery results

Final milestones are cumulative (stage ≥2 support, ≥3 restored route, ≥4 ordinary seating, =5 reset). These counts apply separately to both L values and to every policy. They are model labels, with physical realization unresolved.

| D | L | Support | Restored | Seated | Reset | Triggered reaching reset | Absence traces | Absence ticks |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | each | 2824 | 240 | 64 | 4 | 4 | 4056 | 14328 |
| ∞ | each | 2824 | 0 | 0 | 0 | 0 | 4064 | 14336 |

Both D values have the same histories up to the third failed route attempt. The fourth route attempt, if present, restores for D=3 and fails for D=∞. This accounts for the 240 restored traces at D=3 and the 240 b deliveries at D=∞ with L=1. A further present tick seats, and another present tick with S=1 resets at D=3. The alert cutoff is restoration (stage 3), which can occur before seating and reset. Of the 184 c deliveries at D=3,L=1, 56 eventually restore and 128 end stalled, as follows from the counts of triggered restored and stalled traces. The four full-reset cases are one per architecture label, P=11111111, S=1, F=0, for each L.

## Exact conditions and counterexamples

Let T be the tick of the third failure. A trigger requires two consecutive present ticks to establish support after any fault, followed by at least three present attempt ticks, with intervening absences allowed. For all policies, L=0 delivers at T. For L=1:

- a never delivers.
- b delivers exactly when D=∞ and a later present tick exists through tick 8. D=3 leaves no subsequent failed attempt.
- c delivers exactly when T<8 and either D=∞ or P at T+1 is zero. With D=3 and presence at T+1 the fourth attempt restores before sending, closing the alert. The fault cannot occur after T because T≥5.

The following witnesses are lexicographically first for their named conditions with L=1 and architecture A daily. Each generalizes to all four labels. S=0 and F=0 unless specified. Tick positions are 1-based. Full rows and witness metadata are in `results.json`.

| P | D | Stage digits | Trigger tick | Outcome |
|---|---|---|---:|---|
| 00011111 | 3 or ∞ | 00012222 | 8 | All first sends lost. Still stalled at horizon, no eligible later tick. |
| 00111111 | 3 | 00122223 | 7 | Restoration at 8 closes alert before retry. All policies have zero receipts. |
| 00111111 | ∞ | 00122222 | 7 | Fourth attempt fails at 8. b and c deliver, a remains lost. |
| 00111110 | 3 or ∞ | 00122222 | 7 | Absence at 8. Only c delivers. Absence mask marks tick 8 separately. |
| 11111111 | 3 | 12222345 | 5 | S=1. All first sends lost, restored at 6, seated at 7, reset at 8. |

Discarded hypotheses: retry alone guarantees receipt within the bounded trace, a third failure implies irrecoverability, and a delivered stall alert implies recovery. The last proposition fails on D=∞ with L=0, or with either retry policy delivering after loss. The observed advantage of tick retry depends on a later eligible tick and perfect feedback. A horizon ending at stage 2 supplies no evidence about unobserved future ticks. In this domain the two representations agree; there is no observed implementation conflict. The retry objective (receipt before restoration) and physical progress objective diverge when recovery closes the alert before a retry.

## Architecture limits and opinion

A daily omits the initial transfer to commode and return transfer to ordinary daily seating. A commode omits return transfer and evidence of all-day seating suitability. B jam assumes preserved support at stage 2, without modeling discontinuity, jam release or manual lift. C full omits containment, full-module exchange, waste handling and cleanup. The shared stage progression cannot rank these architectures. Independent evidence would need to establish A transfer assistance, B support under a jam, and C containment and exchange completion. Receipt is an abstract communication event; caregiver response, assistance, timing, power availability, radio behavior and multiple losses are unmodeled. No real time, rates, probability, physical performance or safety inference follows.

Opinion: reject unconditional delivery and irrecoverability claims within the enumerated model. Retain c as a conditional computational improvement over b after loss. All architecture-level decisions remain inconclusive. Request owner review of whether alert persistence beyond restoration or additional bounded receipt/response fault cases should be separately authorized.

## Reproduction and frozen evidence

From repository root, Python 3.12.3, no third-party dependencies:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 research/ribeiro/E01-08/replay.py /tmp/e0108-rows.txt > /tmp/e0108-results.json
cmp research/ribeiro/E01-08/results.json /tmp/e0108-results.json
sha256sum /tmp/e0108-rows.txt
```

Each 73-byte ASCII row has eight post-stage digits and eight masks in order absence, trigger, a send, a receipt, b send, b receipt, c send, c receipt; LF termination. Order is A daily, A commode, B jam, C full, then lexicographic P,D,S,F,L, with D=3 preceding ∞ and binary zero first. SHA-256 of 16,384 rows (1,196,032 bytes):

`b44dd62e06a5bc81486c0fad3868e8fd03f4a6325e437d4403bba0c506d8b9b7`

Implementation SHA-256 `3b063258214fc49674559e9d0be6eefd51de928425cd8bab03a91b086eb9440d`.
Results JSON SHA-256 `9f4af465f43fbb3b4e580d5b082a772c37bc76607c97f2503ff9907e27d0ddf9`.

E00 pilot reproduced with Node 20.19.6, exact match to archived results (198 assertions). All seven coordination unit tests passed. Clean reproduction copied only the implementation into an empty temporary directory and regenerated rows and JSON. Both files matched byte-for-byte. One batch with independent replay and required clean reproduction; no other assignments or external compute. Host process affinity was one CPU. Measured CPU for pilot, coordination tests, initial enumeration and clean repro totaled about 1.47 seconds (rounded timing); enumeration wall times 0.69 and 0.70 seconds. Per-process CPU cap 30 seconds for those runs, well below the 1,440-second aggregate allocation. Scheduler supplies authoritative aggregate resource metadata and tested commit.
