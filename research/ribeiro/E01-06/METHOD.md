# E01-06 independent event replay

Base 36c788933271e9a856bc4caba6b34736093b288b87d8b3ae1a840ee41e2053d2.

Preregistered hypothesis: permanent cancellation on first responder arrival can leave an interrupted cycle unattended. Falsifier within this domain: zero missing escalations during unattended holds for that rule. Compare against a previous-tick absence rule and a current-tick absence rule.

The deterministic domain is the Cartesian product of four routes in assignment order and nine binary inputs in lexicographic order (six presence bits, recovery, cleanup service, tick-4 fault). No seed or sampling distribution is used. All begin with an empty milestone history. The fault clears that history before the tick-4 event if seating is unconfirmed. A present responder can append at most one milestone. Absence clears an isolated support check and otherwise preserves milestones. Reset completion is absorbing.

Support, seating and reset remain unmet at stages below 2, 4 and 5 respectively. Escalation is evaluated after each transition at ticks 2–6. The two absence rules use the current stage. The stale rule uses previous presence and the first-arrival rule remembers every presence including the current tick. Trace counts count each trace once per category regardless of repetition. Shortest witnesses minimize the first violating tick, with ties resolved by archive order.

CSV records the six post-transition stages and separate six-bit unmet masks. The six alert outcome masks each have five bits corresponding to ticks 2 through 6. A 1 indicates the named outcome. Route labels give the distinct meaning of recovery while all routes share the same synthetic transition system.

CPU only, single affinity CPU, no external compute, deterministic Python standard library. Maximum aggregate allocation 1440 CPU seconds. The baseline is the checked-in E00 pilot and exact archived JSON comparison.
