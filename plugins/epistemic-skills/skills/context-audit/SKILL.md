---
name: context-audit
description: Audit, prune or reconcile the instructions an agent receives. Check what loads after upgrades. Skip prose edits, task prompts and brief discovery.
metadata:
  event-kinds: [audit-cut-decision]
  eligible-when: [preregistered-prediction, correction-or-supersession]
  outcome-sources: [field-observation, supersession-chain]
  collection-mode: conditional
  sentinel-fixture: audit-cut-regression.json
---

# context-audit — which instruction reaches this decision?

Use the smallest check that can settle the issue. If a current host
diagnostic already shows which revision reached the intended consumer,
reuse it. A stale installed copy may need only a targeted repair and a
Did It Land check. Audit interacting layers when they disagree, when
pruning might remove a protection, or when asked to review the assembly.

An upgrade can justify retesting a relevant guardrail. It does not turn a
spelling fix into an audit. Leave ordinary prose editing, single-task
prompt tuning, brief discovery (Recon) and interface design on their
own paths.

## Resolve the current question

Identify the choice, the affected paths and what would change the answer.
State the audit scope briefly. For a mid-task conflict, follow the actual
instruction hierarchy now. Honor current authorization without asking
again. If a material ambiguity remains, hold only the affected action.
Continue other permitted work. Resolving precedence for this task grants
no authority to rewrite instructions for later tasks.

For example, a higher-priority instruction authorizes routine edits and a
project note asks for confirmation every time. Make the authorized fix.
Mention the disagreement if relevant. Leave the project note alone unless
its maintenance is also authorized.

## Trace only what matters

For one issue, compare the interacting layers. Expand to a full inventory
for a full audit. Include relevant host instructions, user and project
files, memory, skill and command descriptions, hooks and tool guidance.
Record unavailable layers and paths. For each disputed instruction,
distinguish four observations.

1. **Source** — where the rule is maintained and who can change it.
2. **Installed copy** — the path and revision at the consuming host,
   including local customizations, generated copies and possible overrides.
3. **Loaded text** — which description or body was actually visible
   before the decision, on which path. Check host diagnostics or a safe
   reproduction. A search hit alone establishes only that the text exists.
4. **Application** — what the agent actually did and what happened.
   A rendered instruction alone leaves this open.

Reuse matching observations. Name any missing link. If only source files
are available, report a possible interaction and leave loading and
application unknown. Neither file order nor order on a screen establishes
authority. For conflicts, identify both accessible locations and the
relevant difference without disclosing restricted content.

## Decide what can change

Compare findings across layers before proposing a cut. Read cited origins.
If a relevant record is unavailable, preserve the protection pending review.

| Keep | What to preserve |
|---|---|
| **KEEP:GOTCHA** | A failure documented in an incident record. Read the record before classifying. |
| **KEEP:OPERATOR-PREFERENCE** | A real preference the agent cannot infer. |
| **KEEP:ROUTING+THRESHOLD** | Routing decisions, thresholds and exceptions. |
| **KEEP:NAMED-INTEGRATION** | Environment facts such as paths and service names. |
| **KEEP:GOVERNANCE** | Safety, consent and policy. Report any conflict to the governing source through the authorized channel. |

Treat generated projections and governance text as report-only. Identify
the responsible source in the finding. Regenerate projections only through
the authorized process. A protected layer leaves unrelated repairs possible.

Use these labels for **proposals**. An empty cut list is valid even when
maintenance is authorized.

- **CONFLICT** — active rules give incompatible directions for the same
  choice. Explain which governs, why and whether a source needs correction.
- **DUPLICATE** — compare authority, meaning, trigger and coverage. Before
  removing a copy, verify that the survivor reaches every affected choice
  in time. Check relevant directories, initial selection, invocation,
  recovery and resume. Prefer a local copy only when all else is equal.
  If coverage is unknown, keep both and name the missing check.
- **OVER-VERIFY** — use the same duplication test for repeated checks.
  Reuse an observation only for the same target, revision, time, criterion
  and failure mode. A successful deployment can still fail after restart.
- **OBVIOUS** — try removing empty emphasis or generic exhortations after
  checking for a real requirement or an earlier failure.
- **MODEL-HANDLES-THIS-NOW** — test the old failure condition with and
  without the guardrail on the relevant model. Age, missing history and
  quiet ordinary runs cannot establish redundancy.

### What else changes when a copy disappears?

In a reversible test, compare the affected instructions before and
after the cut. A shorter file can expose a rule or restore a missing
qualification at a length limit. Check what the difference means.

Suppose the project and reports folder both require leading zeros in
account IDs. Keeping only the reports copy loses the rule in a sibling
folder. Keeping only the project copy reaches both, but now a clipped
instruction to convert IDs to numbers fits. That would collapse `0042`
and `42` into one key. Preserve the protection while resolving the
conflict. If the extra line merely repeats a required heading, proceed
within authority. Check the IDs the receiver accepts.

A tool description may guide a call yet arrive too late to help select
the tool. When moving detail on demand, create the target first. In a
reversible candidate, check that the cue is visible and the target
resolves and loads before each affected choice. A working link alone
does not settle this. Preserve the earlier protection on untested paths.

## Report, apply and verify

For a scoped check, one observation, its limit and the resulting action
can suffice. A full audit reports the inventory, cross-layer findings,
proposed changes and coverage gaps. Keep permission separate from scope.
An assessment ends with findings. For maintenance, show a reviewable
diff, rationale, exercised coverage and rollback path before applying
changes. Verify recoverability first. Without it, report only.

Address consequential conflicts first. Work within existing authority
and any required review. Preserve local changes when correcting a stale
copy. Recheck the actual consuming path after the change. Exercise the
removed rule's trigger and compare outcomes. State what was tested,
what failed and what remains untested. Bytes saved measure size alone.

If an edit causes a regression, restore the protection within authority,
verify recovery and mark it **KEEP:GOTCHA** with the incident. Otherwise
report the bounded observation. Promise ongoing monitoring only when
commissioned. Reuse the existing task record. Use Decision Ledger for a
consequential decision with a real gap in that record. Resume the task.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Usage alone cannot prove task success.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"context-audit","decision":"fired","discipline_engaged":"context-audit","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.

## Local overlay

If a `LOCAL.md` exists alongside this SKILL.md, read it after this file — it
binds the protocol to the local environment (the concrete layer enumeration,
paths, incident-record locations, report destinations). An overlay may add
bindings and examples; it never overrides the protocol.
