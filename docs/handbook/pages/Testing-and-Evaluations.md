> **Applies to:** epistemic-skills v8.0.0.

# What the evidence establishes

### Check the source locally

Run these from the repository root with Python 3.12. The first command focuses on Triage. The second checks the suite and writes a JSON report to standard output.

```sh
python plugins/epistemic-skills/evidence.py --skill triage
python plugins/epistemic-skills/evidence.py --json
```

A row can say `OK` and `FAIL` at the same time. Read the columns separately.

| Column | Question it answers |
|---|---|
| Checks | Did the tests for the scoring tool pass? Where a replay exists, did the current score match the expected report? |
| Original | What result did the original run record? A scorer crash leaves no verdict. |
| Replay | How does today's scoring rule judge those same answers? “Controls only” means this check uses examples without replaying an agent run. |
| Changed files | Which of the skill instructions, test cases or scorer files differ from the recorded version? Other dependencies can change separately. |

Use `--json` to inspect specific failed case IDs and the recorded source revision. A test can succeed precisely because the tool rejected an unsupported answer.

For example, Triage's original October 2026 diagnostic trial scored **4 of 12**. After corrections to the test cases, a later check of the same answers scored **9 of 12**. The original result stands. See the [trial report](https://github.com/ZMS-Labs/epistemic-skills/blob/main/docs/evidence-program/WAVE2-REPORT-2026-10-24.md) alongside the [corrections](https://github.com/ZMS-Labs/epistemic-skills/blob/main/docs/evidence-program/CORRECTIONS-2026-10-24.md). These are historical observations. A new trial would require fresh answers using the revised instructions.

Exchanging the archived billing and search answers in the Triage trigger test leaves the passing report unchanged. Try the example in `plugins/epistemic-skills/evals/REPLAY.md` in the checkout. Check that the evidence belongs to the request and supports the conclusion, even when all required labels match.

To observe a real local effect, try the [catalog exercise](Start-Here.md#try-a-local-repair). It shows what the example program does after a restart. It gives no estimate of how often an agent will use the method or improve a user's result.

### Read each claim at its evidence level

| Level | Useful evidence | Limit |
|---|---|---|
| Source and contract integrity | Schema validation, inventories, refusal controls, template tests | Does not establish model application |
| Delivery and discovery | Observed installed identity, discovery response, loaded body | Does not establish use or benefit |
| Exercised behavior | A task or runtime observation at a named revision | Covers the observed case and environment |
| Comparative benefit | Valid controlled comparisons with preserved failures | Cannot be inferred from structural checks |

### Published evidence and its limits

The [v8.0.0 release](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v8.0.0) and its [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/publication-receipt.json) identify the published source and assets. The [release process](Release-Process-and-Versioning.md) shows how to check the record. The [exact checks](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/exact-gates.json) cover the release commit. They cannot establish how often an agent chooses the right method.

### Earlier v7.2.0 checks

The [exact release gate receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.2.0/exact-gates.json) lists the dispatched runs on the exact v7.2.0 merge commit. Every required job passed: the five dispatchable gate workflows, the required Ubuntu custody contract job, and CodeQL. The dispatch-only macOS custody diagnostic failed the two known case-insensitive filesystem assertions and is disclosed separately. After tagging, the original version-tag creation rule was restored and a seeded Git push was rejected. At v7.0.0, a live Codex CLI check in an isolated workspace listed all 17 skills; that live host check was not repeated for v7.2.0.

The [designated review](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.2.0/designated-review.json) was done by the Codex agent that prepared the release, as designated in the pre-authorization. It used the same task context, so the review was neither independent nor blind. The four new research-gap fixtures check declared structure; they have no scorer or live agent run and do not establish coverage-map quality in use.

### Limits of the earlier evidence

- macOS custody: required Ubuntu contract checks passed. The dispatch-only macOS diagnostic failed the two known case-insensitive filesystem assertions in [issue #162](https://github.com/ZMS-Labs/epistemic-skills/issues/162); subsequent macOS steps were skipped. That run therefore reported a failure overall. No case-insensitive POSIX custody guarantee is claimed.
- Research-gap behavior: the v7.2.0 literature contract and structural fixtures were checked; no live coverage-map trial or comparative outcome test ran for this release.
- v6 to v7 comparison: one baseline attempt ran, but the environment violated the intended provider isolation and blocked necessary reads. The remaining 31 slots were not dispatched. There are zero valid pairs and no v7 superiority claim. See the [preserved pilot result](https://github.com/ZMS-Labs/epistemic-skills/blob/v7.1.0/plugins/epistemic-skills/evals/epistemic-flexibility/behavioral/results/2026-09-18-v7/RESULTS.md).
- Earlier four-arm experiment (August 2026): a preregistered, blinded run of 72 trials compared four versions of the instructions, one of them an empty baseline, on an earlier version of the methods. It found no separation between the four (p = 0.875 on the preregistered main test). Its size and a scoring adapter added after the run make it exploratory, and it supports no superiority claim in any direction. See the [preserved four-arm result](https://github.com/ZMS-Labs/epistemic-skills/blob/v7.1.0/plugins/epistemic-skills/evals/epistemic-flexibility/behavioral/results/2026-08-04-four-arm/RESULTS.md).
- Host application: the [host coverage record](https://github.com/ZMS-Labs/epistemic-skills/blob/v7.0.0/docs/release/v7-host-coverage.md) distinguishes observed discovery from unexercised loading and workflows.
- Acceptance calibration: deterministic UAT record judging does not establish that all observations are correct or empirically calibrated.

For reproducing checks after a change, see [the maintainer guide](https://github.com/ZMS-Labs/epistemic-skills/blob/main/docs/MAINTAINING.md). Retain historical failures and scope; add new evidence instead of silently overwriting them.
