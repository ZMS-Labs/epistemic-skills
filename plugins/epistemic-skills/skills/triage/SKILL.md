---
name: triage
description: Diagnose a specific unexplained failure or unexpected behavior. Diagnosis grants no repair authority. Reuse a sound diagnosis to apply an authorized fix.
metadata:
  hands-to: [decision-ledger]
  event-kinds: [cause-verdict]
  eligible-when: [evaluation-case, sampled-field-incident]
  outcome-sources: [deterministic-fixture, field-observation]
  collection-mode: observational
  sentinel-fixture: triage-plausible-not-observed.json
---

# Triage a specific failure

**What does this observation rule out, and what safe check would
separate the remaining causes?** Ask in the current investigation of
a failure or discrepancy.

Skip diagnosis for a proposal alone or when the cause is clear and
still fits this revision and environment. Apply and verify an authorized
remedy. Use Health for general state and Did It Land for a change's effect.

## One investigation

Load and use **Superpowers systematic-debugging** when available and
applicable. Otherwise use [standalone debugging](reference/standalone-debugging.md).
Name the method actually used. Reopen only missing, stale or contradicted
parts of an earlier investigation.

1. **Locate the failure.** What failed, when, on which input, revision
   and environment? Check what a suspect readout covers. Distinguish
   inherited evidence from your own checks. Without a readout, make
   the smallest useful safe probe and label the result self-probed.
2. **Test a difference.** Check that the observation covers the moment
   that matters. For each explanation you eliminate, say what it predicted
   here and what you saw instead. A repeated symptom may fit them all.
   If the cause stays open, name the cheapest safe check and how it
   could change the verdict. Run it when available, proportionate and
   authorized. Otherwise state the limit. Stop when the evidence settles it.
3. **Give one current verdict** with its basis. Limit a finding on a
   copy to that replay until evidence links it to the original failure.

| Verdict | What the evidence supports |
|---|---|
| `UNKNOWN` | The symptom is known. Nothing has eliminated a credible candidate. |
| `NARROWED` | An observation rules out a named candidate. The cause is still open. |
| `CAUSE` | A specific cause is distinguished from the remaining credible alternatives. Name it and why the observation settles it. |
| `NOT-BROKEN` | A direct check of the reported behavior under the relevant conditions shows the report was wrong and the subject was within bounds. Name no cause. |

## When a check falls short

- A failed probe alone gives `UNKNOWN` with the access limit, such as
  “unreachable”. Keep earlier supported eliminations unless something
  undermines them. A timeout does not locate the fault.
- Say when you cannot reproduce the failure. A clean repeat rules out
  a persistent fault only if the conditions match and that fault would
  always fail there. A later success cannot erase the original incident.
- Use a safe, authorized alternative to a destructive experiment.
  Hold the destructive step without permission. Before injecting a
  fault, consider who else it could affect. Prefer an isolated copy
  when it answers the question. Confirm the actual change, the path
  taken and the intended failure before drawing a conclusion. Revert
  only changes you can still attribute to the probe. Preserve later
  decisions even if the value looks unchanged. Verify cleanup and
  report anything unresolved.

**Example.** A receipt fails to save. Its trace rules out a direct
call to the indexer (`NARROWED`). The indexer or a batch job could
still block the write. Matching snapshots can hide a handoff. A complete
log shows the indexer held the only writer slot on that file when
the save failed to acquire it (`CAUSE`). If a retry fails, check
who held the slot then.

## Return to the task

For diagnosis alone, stop at the finding. Use existing permission for
the smallest supported fix. Preserve unrelated work. A lost reply can
hide a completed or pending action. Before repeating a write, check
that it cannot duplicate an effect or overwrite someone else's work.
Exercise the original failure and a control. Report what changed, what
the consumer saw and any limits. Continue independent authorized work.
Keep small answers brief. Record reasoning only when called for.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Usage alone cannot prove task success.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"triage","decision":"fired","discipline_engaged":"triage","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.

## Local overlay

If a `LOCAL.md` exists alongside this file, read it after this one. It binds
site-specific fault catalogues, known-failure patterns, and probe commands. This
file must stay free of them: the moment a hostname, share path, or credential
name appears here, the skill stops being portable and becomes one site's runbook.
