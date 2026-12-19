# E01-08 · Stall alert delivery and recovery

Base 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2. Director assignment PR #16 comment 7841065573. Enumerated all 16,384 synthetic traces in the specified route and lexicographic order. The canonical row digest is b44dd62e06a5bc81486c0fad3868e8fd03f4a6325e437d4403bba0c506d8b9b7. The aggregate and witnesses are in retry.txt (SHA-256 fc4e8b8b7e75ef59cebfafd0dda99c92210a324bdf2057fbb85cf8a91bd8cb4d). Each outcome counts traces across the four equally modeled routes. Support, restoration, seating and reset counts are cumulative final-stage thresholds.

| D | L | Triggers | Support | Restored | Seated | Reset | Triggered reset |
|---|---|---:|---:|---:|---:|---:|---:|
| 3 | 0 or 1 (each) | 632 | 2824 | 240 | 64 | 4 | 4 |
| ∞ | 0 or 1 (each) | 632 | 2824 | 0 | 0 | 0 | 0 |

Each stratum comprises 4096 traces. Without loss all three policies send and deliver 632 alerts per stratum, with zero undelivered alerts. With first-send loss:

| D | Policy | Sends | Delivered | Undelivered restored | Undelivered still stalled |
|---|---|---:|---:|---:|---:|
| 3 | a | 632 | 0 | 240 | 392 |
| 3 | b | 632 | 0 | 240 | 392 |
| 3 | c | 816 | 184 | 184 | 264 |
| ∞ | a | 632 | 0 | 0 | 632 |
| ∞ | b | 872 | 240 | 0 | 392 |
| ∞ | c | 1000 | 368 | 0 | 264 |

After loss policy a cannot deliver. Policy b delivers exactly when a later failed attempt occurs within the horizon before restoration. Policy c delivers exactly when the tick immediately following the trigger exists and its post-stage is 2. Receipt stops sending. For finite D=3 the fourth attempt restores, so b never retries. For infinite D it fails and b can retry. Both delay cases share prefix 11111 with stages 12222 through the third failed attempt (F=0); with the sixth presence they diverge to 122223 and 122222. With D=3, P=11111111, S=1, F=0, L=1 the trace reaches reset while all policies miss delivery because recovery precedes retry eligibility. This is the earliest possible reset with three failures. With P=11111000 and loss, a and b miss delivery despite a continuing stall, while c delivers on tick 6. With P=00011111 the third failure is at tick 8, so even c has no retry opportunity. This cutoff gives no evidence about subsequent recovery or delivery. A fault at tick 4 cannot follow a third failure, whose earliest tick is 5.

The state exploration checks stage bounds, failure conditions, trigger uniqueness and loss-independent stages/absence. An independent eligible-event oracle checks send and receipt masks against each simulated history. Evidence retains minimal witnesses ordered by trigger tick, number of presences and lexicographic input. Absence is separately indicated on ticks 2–8 with absent presence and post-stage below 4.

Replay on existing Euler CPU allocation with Slurm using research/euler/E01-08/replay.sh and an existing private output directory. Job 25268707 completed with one CPU, 10 allocated seconds, 1.970 measured CPU seconds. Node 22.4.0 and Python 3.10.12. E00 reproduced byte-for-byte (SHA-256 b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37); seven coordination tests passed.

Opinion: use a separate stall escalation and acknowledge delivery; retries independent of failed attempts improve delivery opportunities under the specified loss model. Even the tick-based policy cannot guarantee delivery before restoration or horizon cutoff. Perfect receipt feedback and exactly one lost send are restrictive assumptions. Shared dynamics cannot rank A/B/C. A still lacks supported return transfer, B jam support, and C containment/exchange. All stages and ticks are synthetic; no elapsed-time, probability, physical safety or architecture ranking follows.
