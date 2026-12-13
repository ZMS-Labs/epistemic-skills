---
name: metacognate
description: Reflect on request or when an approach, premise, confidence or success measure is in doubt. Skip routine checks and settled choices unless their basis changes.
metadata:
  hands-to: []
  event-kinds: [routing-decision]
  eligible-when: [evaluation-case, sampled-field-incident]
  outcome-sources: [deterministic-fixture, field-observation]
  collection-mode: observational
  sentinel-fixture: metacognate-over-under.json
---

# Metacognate

Can this approach answer the user's question? Examine it on request,
when evidence conflicts, a decisive premise is uncertain, confidence
outruns support or a proxy stands in for success.

Read existing criteria and decisions first. Without a request for
reflection, skip questions settled by lookup or existing evidence and
[routine work](reference/routine-fast-path.md).
A restart or high stakes alone do not warrant another review. Reopen a
user choice only if its basis changes or the user asks.

## Method

1. Name the user's outcome. Preserve their values. If a goal or constraint
   is missing, leave it open and label any hypothetical example.
2. Identify the premise whose failure would change the action. Separate
   observations from inferences and missing evidence.
3. Ask whether perfect measurement would settle the question. Then test
   whether the actual check exercises the claim. What observation would
   overturn it? Source alone cannot show runtime effect. A receipt alone
   cannot show acceptance.
4. Adjust only what failed. State remaining uncertainty. Reuse current
   evidence. Use Perspective only for a distinct concern that needs its
   procedure. Continue authorized work wherever the gap does not matter.

## Output: the declared outcome

On `no-fire`, stay silent about the method, omit examination fields
and continue. On `examine`, briefly acknowledge Metacognate, give the
outcome (`outcome_named`), premise (`decisive_assumption`), test
(`discriminating_observation`) and one `verdict`. Use the first match.

| Condition | Verdict |
|---|---|
| Even perfect measurement could miss the goal. Change the question or criterion. | `question-reframed` |
| The criterion works but evidence contradicts a premise or the check cannot establish it. Fix the approach. | `approach-corrected` |
| The approach stands and some support survives but confidence exceeds it. Qualify the claim. | `confidence-recalibrated` |
| The approach and confidence survive scrutiny. Keep them. | `approach-retained` |

If the user needs each order billed correctly, a matching total can hide
swapped charges. Replace a total-only criterion. If the rule already
requires the right amount per order, fix the query. If the user asks
only for the total, report it directly.

One sentence can suffice. “Metacognate (`approach-corrected`) found that
our on-time delivery check assumes dispatch means arrival, so I'll compare
recorded arrivals with promised dates.” Use separate keys only when required.

## Evidence and authority

Honor task-specific custody, authorization and acceptance rules. The user
can designate the implementer as reviewer. Report actual reviewer identity,
shared context and evidence limits. Changing roles cannot make a self-check
independent or blind. Do not impose another reviewer or model family by
default. Reflection grants no new authority.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Usage alone cannot prove task success.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"metacognate","decision":"fired","discipline_engaged":"metacognate","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.

## Local overlay

If `LOCAL.md` exists alongside this file, read applicable local guidance. Resolve
conflicts using the host's instruction hierarchy and the user's current scope;
a local overlay does not create higher authority or negate explicit decisions.
