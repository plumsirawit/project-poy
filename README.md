# Project POY

[หน้าครอบครัวภาษาไทย](https://plumsirawit.github.io/project-poy/) · [Family page in English](https://plumsirawit.github.io/project-poy/?lang=en) · [Propose a page update](WEBSITE.md)

Can an adult get from ordinary wheelchair use through toileting and back without a caregiver carrying their body weight? Can they stay on one seating system throughout?

[30-day proposal](PROPOSAL.md) · [First experiments](EXPERIMENTS.md) · [Research loop](LOOP.md) · [Two-worker protocol](coordination/README.md) · [Start prompts](coordination/START.md)

We compare a rolling commode over a toilet (A), a daily wheelchair with a configurable seat and external dock (B), and an onboard collection module (C). Each comparison includes clothing, cleanup, interruption and recovery.

**Computational research only.** The pilot uses invented dimensions and mathematical fixtures. It provides no evidence of suitability for a specific person. No prototype has been tested or cleared for fabrication or occupied use. Keep personal data, room scans, credentials and private logs outside this public repository.

## Reproduce the pilot

Run from the repository root with a modern Node.js runtime (18+). No dependencies, network access, hardware or GPU are needed.

```sh
node pilot.js > reproduced.json
diff -u results.json reproduced.json
```

The script aborts on any failed assertion. The archived [results](results.json) contain 198 deterministic checks including repeated numerical assertions. See [interpretation and limitations](EXPERIMENTS.md). The number of checks does not measure device reliability.
