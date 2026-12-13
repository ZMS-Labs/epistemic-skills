# Gauntlet execution model — STANDARD method (Phase 0.5)

> Adopted 2026-07-07 as the **standard way to run the panel**, replacing
> ad-hoc consecutive general-purpose subagents. Origin: the first live gauntlet
> (FO "worth building?") was hand-orchestrated with fresh general-purpose agents
> and hand-written per-lens prompts — which surfaced two structural fixes.

## Execution contract

This reference describes one Workflow implementation of separate initial
examinations followed by evidence checking and adjudication. The authoritative
method is `../SKILL.md`; a particular Workflow API is not a package dependency.
Use the actual host's supported primitives and report what separation occurred.

Prefer isolated role calls on the same frozen dossier, with initial findings
joined only after each pass finishes. Bind the canonical role and selected
shared method either natively or with `scripts/materialize_role.py`. Parallel
execution can reduce latency; sequential isolated calls can preserve the same
initial information boundary. Without isolated calls, label same-context use
explicitly. It cannot claim blinded or independent examination.

The owner designates the reviewer. A different model family is optional;
model tiers within one family do not establish family diversity, and family
diversity alone does not establish independent evidence. Shared prompts,
evidence and inherited context remain sources of correlation. Role binding
improves reproducibility but does not guarantee discipline or independence.

## Reference Workflow

Use the reference Workflow only after selecting a panel and confirming
the host supports its APIs. Keep the trusted package intact. From the
Gauntlet folder, prepare a private copy outside the frozen evidence
tree. Replace the example paths with the current run's paths.

```sh
python -IB scripts/prepare_workflow.py --selection /path/to/run/prompts/selection.json --out /path/to/run/prompts/panel.js
```

The builder replays the selection against the packaged registry. It
writes a new file containing the axis, selection digest and selected
cards, with no dossier or subject text. Keep the original files for
replay. If the subject or assignments change, prepare a new run.

Run the generated file with the two fields from the command's JSON
output, `selectionPath` and `selectionSha256`. Include `dossierPath`,
`evidenceRoot`, `subjectOneLine`, `docketMode`, `independence` and a
`hypotheses` array (empty when appropriate). Check that paths resolve
for the actual recipients. Omit manual role lists and judge arguments.
The Workflow rejects conflicting copies before any role call.

When reopening a saved Workflow, check the exact file against the
current selection. Use the fresh output together. A stale path and a
copied digest can agree with an old Workflow. It cannot open the
named file to verify the pairing.

```sh
python -IB scripts/prepare_workflow.py --selection /path/to/run/prompts/selection.json --check /path/to/run/prompts/panel.js
```

A gate can return `INCOMPLETE` to stop before judgment. Retain the
gap and any completed reports. Use the host journal and cost meter
only when actually captured. The template cannot establish isolation,
delivery, factual accuracy or support for resuming a run.

Missing panel or required gate results leave the review incomplete. The template
rejects malformed packets and preserves each declared material finding in
a successful return. It checks IDs, dispositions and declared anchors.
Check the [persisted record](../runs/README.md#current-review-contract)
against actual sources. Save each returned gate object as
`gates/<id>.json`. The finalizer reads these responses directly.
Missing revision conditions prevent resolution. A required gate's BLOCK
cannot be voted away. Finalize and verify the review record using the
canonical scripts. Synthetic completion tests leave factual correctness
and real reviewer behavior untested.

After initial comparison, use constructive synthesis for a revised candidate
when useful. Recheck changed claims and their dependencies, preserve unaffected
evidence and material dissent, and stop at the scoped closure condition. Budget
exhaustion preserves unresolved findings; it does not certify success.

## Pipeline roles (replaces the "five groups" mental model)

`generate_options` → `evaluate` → `gate` → `adjudicate` (see
`reference/lens-registry.md`). On **open questions**, 1-2 option generators run
BEFORE the panel and emit `option-set@1` (3-5 materially distinct alternatives,
null option mandatory); those alternatives seed the DeepReason docket and the
evaluators inspect them. **Generator runs never satisfy evaluator-panel
diversity.** Gates (`governance-lawyer`, `red-lines-arbitrator`) can block
regardless of evidence weighing. The final judge is `pragmatic-judge` by default.

Prospective failure analysis can elicit separate narratives before comparison.
An AI-generated set of narratives is not evidence that actual stakeholders or
independent human participants were consulted. Preserve that provenance limit.
The retired premortem ID remains historical; the protocol belongs to the method.

## Depth → evaluator seats (judge always separate)

quick 3 · standard 5 · deep 5 · max 7. The proposed measurement bundle is unbuilt and cannot count toward
completed review coverage. Panel selection is deterministic: `scripts/select_lenses.py` (constraints
+ replay record). The Workflow `parallel()` fans out the selected panel; the
arbitrator runs after the barrier.
