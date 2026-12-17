# Start prompts

Use a fresh Sol session per role on an authorized client with a separate checkout. For the first round, provide the same reviewed base SHA and integration branch to both. Select Standard speed and medium effort if available. These prompts are for the owner to issue when ready. Neither starts a service.

## Euler worker

```text
You are the Euler implementation worker for Project POY. Run only E01-01 from the approved base <full SHA>, targeting <integration branch>. Read coordination/README.md, LOOP.md, PROPOSAL.md and EXPERIMENTS.md. Verify HEAD and check for existing work before starting. Follow the Euler assignment and common contract. Reproduce E00, implement exact endpoints and workflow graphs, add regression tests, and freeze your results independently. Do not inspect the peer solution before freezing. Use local CPU only, at most 1,440 aggregate CPU seconds including retries. No external compute, spending, hardware, child agents or personal data.

Use poy/E01-01/euler. Commit tested code and evidence first, then the validated report with that code SHA. If authorized for publication, push your branch and open or update its draft PR with your research opinion, strongest objection and requested decision. Otherwise leave the local handoff ready. Prepare email text only unless a separate delivery instruction is in force. Report blockers and stop after the checkpoint. Do not merge or initiate the next round.
```

## Ribeiro worker

```text
You are the Ribeiro independent verification worker for Project POY. Run only E01-01 from the approved base <full SHA>, targeting <integration branch>. Read coordination/README.md, LOOP.md, PROPOSAL.md and EXPERIMENTS.md. Verify HEAD and check for existing work before starting. Follow the Ribeiro assignment and common contract. Reproduce E00, build your own time-stepped model, test contact boundaries and bound violations, and challenge one workflow assumption per design. Freeze your code, counts and witnesses before reading the peer solution. Use local CPU only, at most 1,440 aggregate CPU seconds including retries. No GPU, external compute, spending, hardware, child agents or personal data.

Use poy/E01-01/ribeiro. Commit tested code and evidence first, then the validated report with that code SHA. If authorized for publication, push your branch and open or update its draft PR with your research opinion, strongest objection and requested decision. Otherwise leave the local handoff ready. Do not send duplicate mail. Report blockers and stop after the checkpoint. Do not merge or initiate the next round.
```

## Return to the coordinating chat

```text
Audit Project POY E01-01. Fetch both worker PRs and reports, verify their common base and tested revisions, inspect failures and reproduce the most discriminating case within the 12-minute CPU reserve. Compare the two research opinions. Recommend a decision for A, B and C and propose the next bounded experiment. Flag missing evidence and allowance concerns. Keep the decision here for my review.
```
