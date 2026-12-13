---
name: did-it-land
description: Verify a change at its consumer before relying on it. Check deploys, hooks, merges and fixes beyond source. Skip plans and reversible edits settled in preview.
metadata:
  hands-to: [decision-ledger]
  event-kinds: [landing-verdict]
  eligible-when: [evaluation-case, sampled-field-incident]
  outcome-sources: [deterministic-fixture, field-observation]
  collection-mode: observational
  sentinel-fixture: did-it-land-source-read-as-landed.json
---

# Did It Land

**What would the consumer do differently if the change worked?**
Check before relying on a change. Skip plans, changes nobody relies on
yet and reversible local edits settled in preview. Use Health for a
state assessment.

## Find the smallest decisive observation

1. **Name the effect, consumers and time.** Find the copy in use,
   including caches and generated bundles. A diff, merge, successful
   command or source test alone cannot establish the effect.
2. **Distinguish the outcomes.** Reuse evidence for this instance,
   revision, workload and time. Eight jobs can succeed under a higher
   cap. Offer nine if safe and authorized. Check an empty search against
   a known hit. Test the checker independently or flag the gap.
3. **For persistence, compare across the event.** After a restart or
   reconciliation test the same effect. A loaded bundle proves loading
   alone. For a switch from web to paid orders compare exported IDs on
   a permitted sample where the filters differ. Counts can hide a swap.
   If the reader changed, try both on the same data. Check the calculation
   directly when a view omits it. Test the view itself if that is the target.
   Leave survival open without comparable readings. Never force an
   unauthorized restart or wait indefinitely.

**Before a retry.** An empty read can precede delivery. One ticket can
produce two copies. Match the operation, destination and contents. Keep
confirmed results. Hold conflicts at the agreed scope. Retry only within
authority and when one of these holds.

- The effect is absent and can no longer arrive from earlier work.
- The receiver prevents duplicate and conflicting effects through the
  last possible delivery.

## Report only what the observations cover

| Verdict | Evidence |
|---|---|
| `LANDED` | The intended effect was observed across the stated scope and time. |
| `REVERTED` | An observed effect was later undone. Show both observations. Name the writer only if supported. |
| `UNVERIFIED` | The default. Distinguish an observed mismatch from missing evidence, an unreachable consumer or no distinguishing check. |

Name covered and missing consumers. One region leaves a three-region
claim `UNVERIFIED`. Future risk leaves a current `LANDED` verdict intact.
Two successes leave the interval open. Preserve reversals across repairs.

Displaying an editor leaves keyboard Save untested. Reuse matching
evidence in [Evidence-Locked UAT](../evidence-locked-uat/SKILL.md)
for material interactions. Future alerts need a proven path under Watch.

Briefly name Did It Land, current effect, persistence and future risk.
End an assessment at the finding. Complete and verify an authorized
repair. Continue independent work. Respect any requirement to change
the set together.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Usage alone cannot prove task success.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"did-it-land","decision":"fired","discipline_engaged":"did-it-land","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.

## Local overlay

Read an adjacent `LOCAL.md` when present. Keep environment-specific
artifacts, observation commands, reconcilers and intervals there.
