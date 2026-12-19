# E01-06 · Responder arrival and interrupted recovery

Baseline: 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2.
Hypothesis: permanent cancellation at first confirmed arrival permits a later unattended hold without escalation.

All four routes use the same six-stage transition model specified in director comment 7835832175. Each has 512 traces, crossing all six-bit presence strings with independent recovery, service and fault bits. Stage 0 holds at tick 0; the fault resets pre-seating progress at the start of tick 4. Escalation is evaluated after each transition at ticks 2–6. Stage 5 absorbs. Support, seating and reset obligations are unmet at stages below 2, 4 and 5 respectively.

The branch-based transition is checked against a separate transition table on every step, along with stage range, seating persistence, recovery and service guards. All prefixes are examined for the earliest violating tick; ties use lexicographic input order and the first listed route. No randomness is used.

| Rule | Missed hold traces / 512 | Missed hold ticks | Presence escalation traces / 512 | Presence escalation ticks |
| --- | ---: | ---: | ---: | ---: |
| First arrival | 448 | 1018 | 0 | 0 |
| Previous absence | 448 | 628 | 448 | 628 |
| Current absence | 0 | 0 | 0 | 0 |

These counts apply to each route. Across 2048 traces the missed counts are 1792/4072 (traces/ticks), 1792/2512 and 0/0. Presence escalation counts are 0/0, 1792/2512 and 0/0. Each route has 488 traces and 1266 ticks with unattended holds, 34 traces with final seating or better, 6 with reset done, and 244/478/506 with unmet support/seating/reset. The equal route counts follow from the shared abstraction.

Shortest missed witness for both cancellation and stale rules: presence prefix 10 at ticks 1–2, stage 1 then 0, absent with escalation suppressed at tick 2. The lexicographically first full input is 100000000 (P1…P6,R,S,F). The stale rule also escalates during presence at tick 2 for prefix 01, stages 0 then 1, full input 010000000. Current absence has no such witness by construction.

Omitted route dependencies:
- A daily start — availability of assisted transfer back to the daily chair with clothing managed.
- A commode start — availability and suitability of the destination daily seating.
- B jam — means of restoring support during jam release.
- C full — accessible collection exchange and containment during service.

The current-absence rule assumes perfect contemporaneous presence and stage knowledge, and does not model whether signaling reaches a responder. It has no modeled guarantee of recovery or cleanup. No synthetic tick denotes physical duration, safe hold or relative architecture performance.

Reproduce with Slurm using one CPU and an existing private output directory:

```sh
sbatch research/euler/E01-06/replay.sh <output-directory>
```

Job 25249883 completed in 9 allocated seconds (1.007 CPU seconds), Node 22.4.0 and Python 3.10.12. E00 matched baseline results.json byte-for-byte and seven report protocol tests passed. SHA-256 of E00 b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37. The deterministic output arrivals.txt has a JSON summary then 2048 compact JSON rows, route-major, lexicographic inputs with 0 first. SHA-256 ce85c15f5d7777cf4c4838d9bf80b74a8eaa9ad1f1ca7eb8a4ba1928a7c6a370.
