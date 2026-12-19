# E01-05 Euler checkpoint

Hypothesis: pose-dependent clearance loss can lower the first stop-contact threshold even when the coarse grid verdicts agree. All quantities are dimensionless synthetic challenges. The falsifier is a retained path whose paired threshold bounds establish no reduction or establish a reversal.

For each phase multiply each wall gap by the strictly positive denominator 1+t². The smaller wall gap equals G. The two numerator polynomials are (7/32 ± (b+du) − E)(1+t²) − 4t + 2t². Both must remain strictly positive for clearance. Endpoint evaluation and exact rational Sturm counts detect every zero, including tangencies. A nonpositive endpoint or a root interval is a contact certificate. A positive lower endpoint and absence of roots certifies a clear wall.

At every v, t=hLv+kz is nondecreasing in k since z≥0. Throughout the domain 0≤t≤1/8. The projection loss derivative is (4−4t−4t²)/(1+t²)²>0 there. E=αzt is nondecreasing in k and α. Thus G is nonincreasing in both, and stop contact is monotone in k. The endpoint at v=1 is independent of k and α. Continuity yields a first contact threshold when contact occurs within the cap. Bisection retains a certified strictly clear lower endpoint and a contact upper endpoint. Each paired shift lies between lower(α=0)−upper(α=1/2) and upper(α=0)−lower(α=1/2), with the lower bound clipped at zero.

Of 54 paths, 16 satisfy continuous strict sweep and final clearance. All 32 threshold brackets have width 1/8192. All 16 paired shifts have positive lower bounds. For (-1/8,0,0,1/2), α=0 gives (194/8192,195/8192], α=1/2 gives (172/8192,173/8192]; the shift is bounded by 21/8192 and 23/8192. No unknown threshold remains in this grid. The exact witness root intervals are for stop phase v at the reported upper k. Rows are ordered numerically by b,d,h,L,α.

Recovery explores each of nine independently timed old/current acknowledgment pairs for each of four interrupted routes and three cancellation rules. Both acknowledgments are processed before the deadline. Nobody arrives. Across 36 cases per rule, any acknowledgment suppresses 32 escalations, current ID suppresses 24, confirmed arrival suppresses zero. Old tick 1 and current never gives a stale cancellation under any-ack; old never and current tick 2 gives cancellation under both acknowledgment rules. The model leaves support, daily seating and reset obligations outstanding regardless of escalation. It does not establish that escalation results in assistance. A daily-start requires transfer support and return transfer; A commode-start still requires support and seating suitability or transfer; B requires jam support and restored daily seat configuration; C requires support, containment and service/reset.

Reproduce from the repository root via research/euler/E01-05/replay.sh in one CPU Slurm job with an existing private output directory. Job 25242408 completed in 8 allocated CPU seconds, 2.102 measured CPU seconds, zero GPU. Node v22.4.0 and Python 3.10.12. E00 matched byte-for-byte, three checkpoint and seven reporting tests passed. No randomness or external data. Output hashes:

- E00 b9341101c48da9e8a34ea91dea9bcb67205a3627d57e5bee5726dcf5432cfb37
- thresholds.json 65d08edbd583df319ab8a00e5244cab9985a90280c6a8ae53909f0bf0bf687b3
- recovery.json a589dced218d893d25b81e9b05fee6cd06fb8eaed8355194bf9f9646bd4d2f13

Reject coarse stop sampling as a basis for inferring insensitivity. A/B/C remain unranked. The modeled profiles, clearance loss, support and response assumptions require independent evidence before physical interpretation.
