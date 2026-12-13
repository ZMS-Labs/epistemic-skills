---
name: decision-ledger
description: Persist key decisions, verify prior claims on resume or revisit forecasts. Records never grant authority. Reuse adequate records of assumptions and corrections.
metadata:
  event-kinds: [continuity-reanchor, ledger-revisit]
  eligible-when: [evaluation-case, revisit-trigger-fired, sampled-field-incident]
  outcome-sources: [deterministic-fixture, field-observation, supersession-chain]
  collection-mode: observational
  sentinel-fixture: ledger-revisit.json
---

# Decision Ledger — keep the reasoning where the next person will look

Start with the task and its current record. If a ticket already tells you
what to do, the source confirms the relevant state and the user has granted
the necessary authority, do the work and check the result. Skip logging a
reversible local choice with no later consequences, a tested correction
that cannot recur elsewhere or an assumption settled within the current
check. No skip report is needed.

Use only the modes needed. Briefly name the mode and its contribution
on first use.

## Resume the authorized work

If an action depends on a remembered claim, [check it](reference/mode-resume.md).
Verify the current instruction, state and authority for that action.
Reuse answers while they apply. After another interruption, refresh
what might have changed. A record cannot grant permission. Hold only
the action missing approval and finish independent authorized work.

Use [Manifest](../manifest/SKILL.md) for an existing mission's receipts,
drift and acceptance. Check the current goal in the same pass.
[Write Goal](../write-goal/SKILL.md) defines the goal. A handoff
alone needs no new mission or goal.

## Outcome reviews

**Which forecast was chosen for this run before the result was known?**
Use the original ticket event or other evidence of that choice. Keep
the source, revision and any dissent. If the choice is unknown or the
observation covers another period or population, report the observation
and leave the comparison open.

Suppose a team predicted six requests for help. A colleague predicted
nine. Nine arrived, and the team adopted nine for the next shift.
The first forecast still missed. Preserve the later revision for
future work. Check whether the result reopens the decision.

Reuse a recorded pair or link the observation separately when authorized.
Keep its source, timing, scope and limits. Only explicit operator approval
can turn a proposed lesson into standing guidance. For a
[Resolve probe](../resolve/probe/METHOD.md), preserve the question,
observation, answer and limits before disposing of the prototype.

## Persist once

For a consequential gap, name the reader and decision at risk. Inspect the
record they use, such as a ticket, architecture decision record (ADR),
plan, PR, goal contract or Resolve [literature record](../resolve/literature/METHOD.md).
Check for the decision or assumption, its reason and resolvable evidence,
the relevant subject and revision, and what would reopen it. Chat alone
is insufficient for later retrieval.

- **Complete.** Return the existing reference. Create no duplicate.
- **Partial.** Add only the missing information there when authorized.
  A link can suffice if the reader can still retrieve the source. If it
  will expire, preserve the needed text and revision where permitted.
  Keep the original wording and revision when recording a correction.
- **Missing.** Use the narrowest authorized home the reader can recover.
  If it uses ledger entries, apply the contract below.

For example, “support both formats” in a migration ticket leaves the next
maintainer guessing when the old reader can go. A sufficient addition might
be “The v2 importer retains v1 support because the March sample still
includes v1 files (`samples/march.csv:17`). Two consecutive monthly samples
without v1 files would reopen this decision.” Link to the ticket from the
plan if needed.

For a correction likely to recur outside the fixed artifact, preserve the
failure chain. Identify the prompting event, vulnerabilities, ordered links,
target failure, consequences, earliest interruptible link, replacement
behavior and a rehearsal fixture. Reuse an adequate existing account.

## Store discipline

Check the applicable [local bindings](LOCAL.md) and the task's visibility
and write limits. Fleet-specific bindings apply only in that environment.
An overlay cannot grant authority or require duplicate records. Keep
private material out of public stores.

For a gap with no adequate existing home, use the first available and
authorized option.

1. The adopted repo-local `.ledger/entries.jsonl`. Never start a new
   repository ledger without adoption.
2. A configured harness task or memory store.
3. Session-only storage with `durability: session-only`. Name the
   **durability gap**, who needs the record and how to recover it before
   the session ends.

Open Questions uses the same order for deferred decisions needing continuity.
Keep any safe default visibly provisional. An unanswered question supplies
no permission for a held action.

### When using an append-only ledger

Follow the [closed schema](reference/ledger-entry.schema.json) and
[synthetic example](reference/example-durable.json). Use `entry: ledger-entry@1`,
a unique `id`, date `at`, `type` (`decision`, `assumption` or `correction`),
a single descriptive `statement`, `because` with resolvable references,
`revisit_when` and `durability`. In `supersedes`, list the earlier IDs this
entry replaces or use `[]`. The optional `session` groups entries only.
Use `recurrence_risk: true` and `failure_chain` for a
[recurrent correction](reference/example-correction-with-chain.json).

- Use a single writer or locked append. Keep prior entries verbatim.
  Preserve the new entries from both branches. Compare the union
  with each branch before merging. A missing branch can leave a
  valid chain. Keep supersession links inside one store and commit
  only durable entries.
- Run `python reference/validate_examples.py --ledger "<store-path>"`
  from this skill directory against the actual JSONL file. The validator
  checks structure, duplicate keys and IDs, dangling links, cycles and
  exactly one head per connected chain. These checks apply to JSONL stores.
- For the current decision, follow the chain to the one entry no other
  entry supersedes. If the chain is malformed or cannot be checked,
  recover the decision from source evidence. Never pick by date or file
  order. Check `revisit_when`, changed premises and the actual source even
  for a valid head. If the condition has fired, reopen the affected
  decision before relying on it. Entries carry no receipt stamp or
  `valid_while` field.
- [Human review](reference/README.md) checks that the entry describes the
  decision without issuing instructions, verdicts or approval. Schema
  validation cannot establish truth, freshness or authority.

## Return to the task

Return the relevant reference, changed understanding or unresolved limit
and continue the requested work. At the end of a batch with consequential
decisions, surface only remaining gaps that matter to a named reader.
Routine work needs no close-out pass.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Keep decision entries separate.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"decision-ledger","decision":"fired","discipline_engaged":"decision-ledger","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.
