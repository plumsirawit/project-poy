# E01-10 Ribeiro independent evidence

Base revision 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2.

## Hypothesis and method

The post-support delivery guarantee under cumulative absence (b) or first absence (c) survives startup and two lost sends. Falsifier is any row ending below stage 4 without a delivered message, even under perfect delivery after the first L sends. Retain the consecutive-absence policy (a) as a comparator.

All ticks and gates are hypothetical, dimensionless and deterministic. No seeds, probability weights, route-specific claims or physical parameters. Each of four route labels receives exactly the same 24,576 rows. G permits restoration, including jam support or containment/exchange. R permits supported return, including transfers, and S permits reset. Delay D is the required count of earlier failed present attempts at stage 2. The current failed attempt does not qualify itself. Failed present attempts at stages 2 and 3 share a cumulative trigger counter. Absence breaks provisional support (stage 1), and all other absent stages hold. The first stage update precedes trigger evaluation, with absence counted from tick 1 while the updated stage is below 4. A trigger pulses once; sends occur until feedback or stage 4, with no stage effect from delivery.

The primary implementation steps each tick with counters. The independent event replay determines support from adjacent presence events, restoration from the indexed post-support presence list, seating and reset from subsequent events, then derives failure and absence trigger times and sends by slicing events before seating. Every stage, trigger, send and delivery agrees for all 98,304 rows. This is an independent representation of the same specification with shared inputs, so specification errors could affect both.

## Exhaustive evidence

See [results.json](results.json) for full group totals, first lexicographic witnesses, paired startup comparisons and SHA-256. Each I,L subgroup has 16,384 rows across the four labels. The table reports ending below 4 without delivery as never-triggered + insufficient-sends.

| Initial | Lost sends | a | b | c |
|---|---:|---:|---:|---:|
| 0 | 0 | 1080 + 0 | 0 + 0 | 0 + 0 |
| 0 | 1 | 1080 + 984 | 0 + 16 | 0 + 0 |
| 0 | 2 | 1080 + 2584 | 0 + 384 | 0 + 0 |
| 2 | 0 | 0 + 0 | 0 + 0 | 0 + 0 |
| 2 | 1 | 0 + 16 | 0 + 0 | 0 + 0 |
| 2 | 2 | 0 + 128 | 0 + 0 | 0 + 0 |

Final counts (stages 0 through 5) for each L, identically for each policy:

- I=0: 2176, 1344, 9696, 2128, 752, 288 (15,344 below 4).
- I=2: 0, 0, 9696, 3968, 1696, 1024 (13,664 below 4).

The JSON includes total sends and deliveries, sends and deliveries among traces ending at least 4, and latest trigger among all below-4 traces and among below-4 undelivered traces when such a trigger exists. Missing latest-trigger fields denote empty sets. Delivery inclusion a ⊆ b ⊆ c holds rowwise for every L, and delivered traces at L+1 are included at L. Earlier policies deliver no later when a later policy delivers. Stages and triggers are invariant in L.

## Tight bounds on below-4 traces

| I | a | b | c |
|---|---|---|---|
| 0 | Can fail to trigger; latest finite 8 | 8 | 6 |
| 2 | 8 | 5 | 4 |

For I=0, no first absence before tick 6 allows at most two initial support advances, one restoration, and two failed attempts before triggering. Without reaching 4, a sixth tick therefore triggers c at latest. For I=2, the corresponding budget is one restoration and two failures, so c triggers by tick 4. For b, at most one absence can pass without triggering. At I=2 that permits at most four nontriggering ticks (one restoration, two failures, one absence). At I=0 one interruption can consume an extra startup presence before support (three startup presents in total). Thus at most seven nontriggering ticks (three startup presents, restoration, two failures, absence), giving tick 8. For I=2 and a, eight ticks without consecutive absence contain at least four presents, which exceed the three allowed nontriggering presents (restoration and two failures) on a below-4 trace. Hence a triggers by 8. I=0 and a has no finite general bound: indefinitely alternating presence and absence can keep support unacquired.

The finite bounds are witnessed in the JSON at every L. With no seating before the horizon, a trigger T gives 9-T possible sends before cutoff at tick 8, so delivery requires T+L ≤ 8. c meets this condition for both initial stages and every L≤2. b meets it at I=2 and fails at I=0 for L=1,2. a fails under loss at either initial stage and may never trigger at I=0.

## Challenges and discarded hypotheses

- Interrupted support acquisition: P=01010101, I=0, D=0, G=R=S=0, L=2 gives stages 01010101. a never triggers, b triggers at 3 and delivers at 5, c triggers at 1 and delivers at 3. A counter that resets cumulative absences on provisional support changes would miss this witness.
- Late startup trigger: P=10111110, I=0, D=0, G=1, R=S=0, L=2 yields stages 10123333. b first triggers at 8 and sends once, c triggers at 2 and delivers at 4. a never triggers. This rejects transferring b's post-support bound to startup.
- Seating cutoff: P=11111111, I=0, D=3, G=R=S=1 gives stages 12222345. All policies first trigger at 5 and send at 5 and 6 with L=2. Tick 7 seats and cancels the pending retry, and tick 8 resets. No delivery occurs. With L=1 delivery is at 6. This rejects a universal eventual-delivery claim even among completed traces.
- Matched inputs with I changed are accounted for in startup_pairs. At L=2, a gains 3,536 startup-only below-4 undelivered cases (3,088 also below 4 in supported start, 448 supported start reaches 4). b gains 384 (352 also below 4 in supported start, 32 supported start reaches 4). c gains zero. At L=1 the b gain is 16, all ending below 4 in both starts. This distinguishes delayed support from differential seating completion.
- No conflict between replay and tick stepping or between the four route labels. No peer result inspected. Identical gates preclude route ranking. The original hypothesis survives only for c within the full specified domain.

## Regeneration and regression

Python 3.12.3 and Node v20.19.6 were used. E00 regenerated byte-identically with all 198 checks, and all seven report-helper tests passed. The sweep was CPU-only on a single CPU (affinity already restricted); no paid or external compute. Each run was bounded to 120 CPU seconds, the baseline phase to 60. Initial sweep used 4.09 user CPU seconds; clean-directory summary regeneration used 4.06, raw row regeneration 4.16, plus negligible baseline and validation overhead. Scheduler supplies authoritative aggregate metadata.

From repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1
node pilot.js > /tmp/poy-pilot.json
diff -u results.json /tmp/poy-pilot.json
python3 -m unittest discover -s coordination -v
python3 research/ribeiro/E01-10/run.py > /tmp/poy-E01-10-summary.json
cmp research/ribeiro/E01-10/results.json /tmp/poy-E01-10-summary.json
python3 research/ribeiro/E01-10/run.py --rows > /tmp/poy-E01-10-rows.txt
sha256sum /tmp/poy-E01-10-rows.txt
```

Clean reproduction copied only run.py into a fresh temporary directory, regenerated the summary byte-identically, and independently hashed the 98,304 raw ASCII rows (7,962,624 bytes) with sha256sum. Each 81-byte record comprises eight post-stage digits followed by three eight-character tick masks for a, then b, then c, each policy ordered trigger pulse, send, delivery, then LF. Route order A daily, A commode, B jam, C full; within each route ascending lexicographic P,I,D,G,R,S,L, zeros first. SHA-256:

```
36da2b4474dca47800b430c94875166138f271cb0885593fa3ce9f42c95b7329
```

## Opinion and limitations

Use c as the candidate for future synthetic challenge. It provides delivery within the eight-tick horizon on the specified below-4 traces, assuming at most two lost sends per policy and immediate perfect feedback afterwards. Delivery is independent of future capable response, support restoration, seating and reset. A delivered request can coexist with permanent absence, blocked gates or incomplete service. Stage 4 is ordinary seating; stage 5 adds modeled reset only. Actual response capability, transport reliability, elapsed time, service constraints and physical workflow feasibility are unresolved. No ranking, design clearance or physical safety inference follows. The next discriminating measurements would be independent response and communication latency/loss observations under interrupted support; no empirical work is authorized here.
