---
name: write-goal
description: Use for explicit requests to draft, refine or start a goal or define success. Start a native goal or loop only on explicit request. Budgets are opt-in.
metadata:
  hands-to: [evidence-locked-uat, gauntlet]
  event-kinds: [goal-proof]
  eligible-when: [independently-resolvable-verdict]
  outcome-sources: [field-observation, supersession-chain]
  collection-mode: conditional
  sentinel-fixture: goal-regression.json
---

# Write Goal

Help the user define what counts as done. Start a goal only on an
explicit request to activate it. Acknowledge first use briefly.

## What did the user ask for?

- **Draft, refine or define done.** Return a usable objective. Approval
  of wording alone leaves a draft. Skip host discovery unless a specific
  format or capability matters.
- **Start a goal or loop.** For “approved, start it” with a complete
  contract, go straight to [the native start](#start-through-the-host).
  Reuse agreed terms. Conservative implementation details within scope
  need no second approval.
- **Ordinary work.** Carry out the request. A long project, “the goal
  is to fix this test,” a ticket template or a reminder gives no
  permission to start a goal.

**Honor interruptions immediately.** A new pause, stop or change of
direction controls the affected work. Halt submissions and retries.
If a request may have reached the host, check what happened and follow
the [interruption procedure](reference/harness-contract.md#interruptions).
Preserve other goals and existing pauses unless the change is authorized.

## Shape only the missing terms

Start with the user's outcome, existing tests, answers and constraints.
Retrieve the approved draft. If unavailable, recover essential terms
including thresholds, deadlines and permissions. Identify any
reconstruction as such.

If materially different outcomes remain, ask the smallest question
that distinguishes the known alternatives. Propose a draft when terms
still need judgment. Resolve them before starting. Continue independent
authorized work unless the user paused it.

Identify the user's priority, the signal used to track it, how that
signal could improve while the outcome worsens, and acceptable cost.
Cover scope, exclusions and protected state. Do not infer permission
to spend or publish.

**Performance goal.** Name the observable end state, who can verify it
and what evidence would disprove success.

**Learning-first goal.** For an uncertain method, name the decision
the investigation will unlock, competing explanations, a bounded
check that distinguishes them and the decision rule. Return evidence,
counterevidence and remaining uncertainty. Inconclusive results can
complete an agreed investigation while the product goal remains open.
Convert a supported choice into a performance goal only with authority.

### What would prove it?

Could every check pass while the user still has the problem? Cover
all three layers in plain language. One observation can cover several.

1. **Primary proof.** Observe the result at the intended consumer.
2. **Integrity.** Include a check for a misleading pass, such as a known
   failure, control input or protected behavior that must still work.
3. **Scope and provenance.** Tie evidence to the intended input,
   identity, revision, environment or change set as applicable.

Reuse an existing test or example when it exercises the claim. Explain
any inapplicable layer. Resolve material proof gaps before starting.

### How should the executor stop?

Turn “keep improving” into a useful deliverable with an observable
finish. Separate optional follow-ups from conditions for success.
For example, a verified local repair can be complete while a rollout
still needs approval. If the user requested rollout too, keep it open.

At start, on resume and after changes, check the latest terms. Inspect
current state, act within scope and verify the effect. Fix a failed
condition and recheck what depends on it. Once the agreed conditions
hold, finish. Reopen only for changed requirements, new evidence or a
material gap in the check.

For queues, define eligibility, cutoff, progress, safe retries and how
to verify none remain. Check every required scheduled slot. A manual
retry cannot fill a gap. Name material assumptions and safe fallbacks.
Preserve proof and permission. Honor interruptions and the host's
blocked rules. Time or budget spent cannot establish success.

## Example

Suppose the user wants a draft for missing rows in a local import.
The sample and permissions here are illustrative.

> Repair the local importer so every valid row in the supplied March
> sample survives a save and reopen. Preserve the public format and source
> files. Work only in the local checkout and a temporary output directory.
>
> Reproduce the loss, make the smallest repair and reopen the saved result.
> Compare each valid row's ID, values and multiplicity with the source.
> A matching count can hide a duplicate replacing a missing row. Check
> that a malformed control row still produces a visible error. Record
> the sample and tested revision.
>
> Finish only when all checks pass. Stop before any necessary format
> change and surface the decision. Honor any pause, stop or redirect.

For a diagnostic goal, compare the same rows after parsing and again
after reopening. Report the first point of loss or the uncertainty
that remains. Leave files unchanged if the user asked only for diagnosis.

## Start through the host

Follow the [native harness contract](reference/harness-contract.md).
Check current permission and available state. Reuse a matching active
goal only when the stored terms still agree. An unchanged ID alone
cannot establish that.

**Match the operation to the permission.** “Start if empty” and “replace
the version I reviewed” require different checks at the moment of
writing. Use a supported conditional operation when needed. A prior
read leaves room for a change. If the host cannot preserve a required
condition, hold the write and identify the gap.

A Codex thread may expose only `set_goal`. This can replace or resume
work. Never use a setter to inspect state. Check authority for each
effect. Omit optional budgets such as `token_budget` unless requested
and supported.

Submit once when authorized and supported. Verify what the host
stored if possible. On a definite conflict, check the existing job
before deciding again. After a timeout, even an empty read can precede
a late write. Resolve the earlier attempt before another submission.

Report what was acknowledged, read back or left uncertain. Return
the contract even when activation is unavailable. A missing scheduler
blocks a start conditional on daily runs after the session. A separately
requested one-time start can still proceed.

The native executor owns repetition. Avoid duplicate work and finish
other authorized tasks. Neither a start nor a terminal status proves
the result. Check the outcome directly when sufficient. Existing
mission duties still apply. Use Evidence-Locked UAT for material
user journeys or Gauntlet for competing reviews only when needed.

## Basis and limits

Adapted from Kimi Code's `builtin://write-goal`. The [design evidence](reference/evidence-basis.md)
records counterevidence and limits on scholarly verification. It cannot
establish one best format or the capabilities of an installation.
Consult applicable `LOCAL.md` bindings. They cannot expand permission,
opt into a budget or weaken the completion contract.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Verify activation and completion separately.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"write-goal","decision":"fired","discipline_engaged":"write-goal","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.
