---
name: resolve
description: Use before scholarly calls or for citation checks, literature, proofs or empirical probes. Skip direct lookups, pure preferences and post hoc justification.
metadata:
  event-kinds: [evidence-claim, formal-prediction, probe-episode]
  eligible-when: [independently-resolvable-verdict, preregistered-prediction]
  outcome-sources: [deterministic-fixture, field-observation, independent-adjudication]
  collection-mode: conditional
  sentinel-fixture: resolve-instrument-misfire.json
---

# resolve — which evidence would settle this question?

Start with the exact claim and the decision it affects. What observation,
counterexample or missing assumption would change the answer? Reuse current
evidence that covers it. Leave pure preference to the decision owner. If
asked to justify a predetermined answer, preserve contrary evidence.

## When a direct check is enough

Read the artifact that can answer the question. For several accounts, check
what each actually observed, when and from which source. Trace agreement
as well as disagreement. Two reports copied from one draft share an origin.

For example, read the manifest for the declared version. For a claim that
a fix shipped, inspect the relevant file in the exact distributed build.
Two builds can share a version but contain different files. Two different
archives can also contain identical copies of one file. If the target is
missing, report the narrower result. Checking a file cannot establish
whether a running host used it.

Stop there if the question is settled. Use Recon when a plan depends on
mapping unfamiliar territory. Use Did It Land for an unresolved question
about the effect at a consumer. Neither needs to repeat a suitable check.

## Select the least costly sufficient method

Choose by the remaining claim and the assurance needed. Read just the
applicable method. Before observing a result, state the condition that
would settle the question and follow that method's evidence requirements.

- **Derivation.** For correctness, complexity or a universal claim,
  identify the assumptions, proof obligation and possible counterexample.
  Follow [derivation](derivation/METHOD.md) for a focused argument or a
  standard or high-assurance `formal-rigor-record@2` with P1–P9 coverage.
  A few successful runs cannot establish a guarantee.
- **Literature.** For a scholarly premise, verification of a citation or
  before any scholarly connector call, follow [literature](literature/METHOD.md).
  Keep a metadata lookup bounded. For a claim, inspect the primary result,
  relevant corrections, notices and reception. Check whether different
  papers share the same study before counting independent support.
- **Probe.** When an empirical question is cheaper to settle by building
  a disposable test, follow [probe](probe/METHOD.md). Specify the question,
  expected observation and disposal plan before building. Retain the
  evidence and dispose of or archive the probe as agreed. A prototype
  neither proves production behavior nor licenses deploying it.

A counterexample can settle a universal claim. If a derivation depends on
a disputed empirical premise, check that premise and return to the argument.
Combine methods only while a material question remains.

## Return to the task

Briefly name the method used, the supported conclusion and its limits.
Preserve the evidence and any unresolved conflict. If the premise fails,
correct or withhold only the affected claim. Continue the remaining
authorized work. The decision owner retains any approval or verdict.

## Historical note

resolve consolidated the applying-formal-rigor, evidence-research, and
throwaway-prototyping skills (v4.0.0, 2026-08-04); their full methods are
the instrument METHOD.md files, with their reference material,
evals, and committed epoch results intact in each instrument's subtree
(evidence re-arms per `docs/policy/EVIDENCE-POLICY.md`).

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
Usage alone cannot prove task success.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"resolve","decision":"fired","discipline_engaged":"probe","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.
