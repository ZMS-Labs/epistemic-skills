---
name: open-questions
description: Use for requested decision interviews or key choices only the user can make. Honor question limits. Skip lookups, brief discovery, goal drafts and active design sessions.
metadata:
  event-kinds: [interview-scope-decision]
  eligible-when: [evaluation-case, correction-or-supersession]
  outcome-sources: [independent-adjudication, field-observation]
  collection-mode: observational
  sentinel-fixture: interview-parked-default.json
---

# Open Questions

Check existing answers, permissions and sources first. Look up facts
yourself. Make routine reversible choices directly. Leave early discovery
to Recon, goal drafting to Write Goal and active design conversations
to their owner.

**Keep the user's limit across interruptions.** Count offers and closing
checks. Check the exchange or remaining allowance before asking again.
If delivery is uncertain, report the gap instead of assuming a retry
is allowed. At the limit, stop asking and name any open choices.
A late answer can still settle one. Apply corrections to the affected decisions
and check whether existing permission covers the new choice. Keep other
answers and explicit pauses intact. Continue independent authorized work.

## When one decision blocks a step

Ask only for the consequential choice the user owns and you cannot safely
infer. Explain what depends on it and offer concrete options.

> Which list should I use for the mailing, members or volunteers? I can
> check the addresses now. Sending still needs your approval.

Before a follow-up, check which choices still matter. A preview
may need no import rule. Check for duplicate IDs before asking
which record to keep. If replies are limited and the user allows
it, offer complete options that settle related choices together.

Offer **once** to discuss other material choices unless the user set
a limit or already deferred them. Expand only as far as they accept.
If they decline, leave the offer unanswered or stop even at the first
question, preserve each choice still needed with a provisional default
or a hold. A question asked can still be undecided.

## When the user requests a full interview

1. Show the agreed scope and a numbered list of decisions, consequences
   and safe defaults or `hold dependent action`. Allow reordering,
   strikes and wholesale acceptance of safe defaults.
2. Ask the highest-impact ready question first. Resolve prerequisites
   before dependent questions. Ask one at a time unless the user wants
   batches. Update the list visibly, add follow-ups and record strikes
   with reasons. Resolve or explicitly park each item.
3. When the list empties, ask “Is there another decision that would
   change this plan?” Skip this at the limit or if the user already
   ended questions. An unanswered check leaves the interview open.
   Follow new in-scope decisions until the user confirms or stops.
4. Stop immediately on release, even mid-list. State remaining defaults
   and holds. Permission to prepare the mailing can leave sending on hold.

## Return to the task

When the user is unavailable, announce safe provisional defaults for
reversible choices. Hold and escalate unsafe choices with reasons.
Silence grants no permission.

Report the result and material limits. For deferred choices needing
continuity, reuse the existing tracker or fill its gaps when authorized.
Otherwise use the first authorized [store](../decision-ledger/SKILL.md#store-discipline)
available, an adopted repository ledger, then a configured task store,
then session-only with the durability gap disclosed. Distinguish defaults
from answers.

Only for a required durable interview handoff, include `subject.ref` (stage
and question list), `subject.revision` (final list state), `valid_while`
(`session-continuous`) and `coverage_limits` (parked, held and struck items
with defaults or reasons). Add the interview format and asked/answered counts.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Usage alone cannot prove task success.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"open-questions","decision":"fired","discipline_engaged":"open-questions","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.

## Local overlay

If present, read `LOCAL.md` alongside this file for local question tools,
user preferences, tracking and integrations. It cannot override this method.
