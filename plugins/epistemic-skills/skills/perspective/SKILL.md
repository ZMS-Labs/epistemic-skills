---
name: perspective
description: Use a different lens on a focused concern or tradeoff, or a lens the user requests. Skip routine checks. Use Gauntlet for panel adjudication.
metadata:
  event-kinds: [review-forecast]
  eligible-when: [preregistered-prediction, correction-or-supersession]
  outcome-sources: [field-observation, supersession-chain]
  collection-mode: conditional
  sentinel-fixture: perspective-unexamined-assurance.json
---

# Perspective

Bound one question, the subject, revision and authorized action.
Honor an explicit request for a lens. Otherwise skip routine work,
unrelated issues, recording an existing finding and questions a direct
check already settled. A finding grants no approval or repair authority.
Skip approval-only requests. Send plural scrutiny with adjudication
to Gauntlet.

If the success criterion is unclear, Metacognate can help. Use a lens
only for a remaining concern. An exact restore can reproduce wrong prices.
Compare every order ID and amount against the approved register for
accuracy, or against the pre-restore queue for recovery. Include missing
and extra rows. Reuse current evidence and refresh what changed.

## Method

1. **Select.** Use the [guide](../../reference/lenses.md) and
   [method directory](../../reference/lens-methods.md) or the same card
   in the roster. Check its role, exclusions and evidence needs. If
   unavailable, name the gap without claiming use.
2. **Apply.** Follow the procedure with permitted sources. Disclose
   adaptations and limits. Separate observations, inferences, hypotheses
   and user values. Never invent evidence, expertise or participation.
   Repeated sources or modes cannot establish independent corroboration.
3. **Challenge.** What could overturn the finding? Would the proposed
   change preserve the user's goal? For tradeoffs identify whose
   authorized priorities govern. A measurement cannot decide a preference.
4. **Return.** Add a lens only for a distinct uncertainty or revision.
   Stop when answered, blocked or further work cannot change the action.
   State the consequence and continue authorized work beyond the gap.

## Output: the declared finding

On `no-fire`, omit lens fields and explanations of the skip. Continue the task.
On `apply-lens`, briefly acknowledge Perspective, name the procedure
(`lens`), bounded `question`, actual count (`lenses_applied`, at least one)
and exactly one `finding`. Use one lens for a single-lens request or a
narrow rollback question. If asked for several, report any shortfall.
Never attach a verdict or adjudication to a Perspective finding.

| Finding | Basis |
|---|---|
| `adjustment` | An observation warrants a specific change even if its benefit is uncertain. Name that observation. |
| `remaining-uncertainty` | Evidence or method cannot settle the question. Give the smallest missing check. |
| `supported-finding` | Evidence supports the proposition examined. |
| `no-material-finding` | The check ran and found nothing material behind the concern. |
| `insight` | Examination revealed a material consideration previously missing. |

An inspection request alone supplies no result. A correction can be
justified while the larger claim stays open. “Using Perspective with one
measurement lens to check dispatch rates, I found retries counted twice.
Count each eligible order once and report the share dispatched
(`adjustment`). Whether delivery improved remains open.” Use separate keys
only when required. A focused review cannot stand for comprehensive
coverage or an independent expert opinion.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Usage alone cannot prove task success.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"perspective","decision":"fired","discipline_engaged":"perspective","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.
