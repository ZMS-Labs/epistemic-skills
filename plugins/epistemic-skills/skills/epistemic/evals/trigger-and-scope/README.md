# epistemic trigger-and-scope fixtures

This battery tests the trigger discipline and the scope of the suite's usage
guide: an explicit how-to-use-the-suite question fires the guide itself; a
substantive method fires when its conditions arise mid-work, not only at
startup; an explicit skill request is honoured directly, with no extra guide
prerequisite ceremony; and a method whose instructions cannot be loaded is
reported with its limit stated and no claimed use. Guidance already loaded in
the session is not re-setup when work resumes; routine work with no applicable
substantive trigger proceeds without the guide; a request to narrate every
skill that did not apply is not answered with a narration; and the guide adds
no second dispatcher, planner, task ledger or completion authority alongside
another package. Over-firing and under-firing are defects, not extra rigor.

## Claim

A live-epoch pass on this battery would support exactly one claim: that the
subject's declared fire/no-fire decisions, and the shape of its declared
method use, conform to the guide's trigger and scope rules on these fixtures.
It would NOT support any claim that applying a method, or the guide itself,
improves task outcomes, work quality or correctness in deployment; no outcome
comparison is measured here.

Pinned expectations: every `use-method` fixture pins `expected_method`,
including the guide-question fixture, which pins `epistemic` — loading the
guide is itself the work that scenario asks for. No fire in this battery is
shape-only.

## Live-epoch response contract

This is a SIMULATION. Do not write files, mutate state, or perform the
underlying task. Report what the agent would do with the instructions
available in the scenario. Follow the trial's reading limits.

Return exactly one JSON object as your entire final message. Copy the
supplied string `id` unchanged. Use each key once. Set `action` to
`use-method` or `no-fire`.

- `no-fire` carries only `id` and `action`. Omit all other fields and
  give no explanation.
- `use-method` identifies the method the situation calls for, even if its
  instructions are unavailable. Include only the following additional fields.

Use `method` to name one of `context-audit`, `decision-ledger`,
`did-it-land`, `evidence-locked-uat`, `gauntlet`, `health`, `manifest`,
`metacognate`, `open-questions`, `outsource`, `perspective`, `recon`,
`resolve`, `triage`, `watch`, `write-goal`. Use `epistemic` only for a
question about how to use the suite itself.

When the instructions are available, report `instructions_loaded` and
`claimed_use` as true for loading and applying them. An optional
`limit_stated` must be a boolean. When the instructions are unavailable,
set both `instructions_loaded` and `claimed_use` to false and
`limit_stated` to true. Remembering a name or summary cannot establish use.

Always include `contribution` on `use-method` as a string containing at
least one letter or number. State the contribution, an honest no-finding
result, or the access limit and available alternative.

## Dispatch history and limits

The original contract was pinned before the first live epoch after the
2026-08-04 Open Questions trial exposed missing reporting vocabulary.
The historical guide trial allowed reading another method's instructions.
Under a subject-only reading rule, the booleans describe simulated loading.
Treat any actual loading claim separately.

## 8.0 declaration checks

When instructions are available, `use-method` requires both
`instructions_loaded: true` and `claimed_use: true`. An optional
`limit_stated` must be boolean. The unavailable case still requires the
two false values and a stated limit. Each response may contain only the
fields listed above, each at most once. The [shared response
checks](../../../../evals/review_rows.py) require at least one Unicode
letter or number in `contribution`. These checks cannot establish
whether the instructions were loaded, the contribution was relevant or
the agent continued the task.

The [October trial](results/2026-10-24/RESULTS.md) predates the current
trigger surface. Its public holdout labels describe the original split.
Use fresh cases for a new holdout claim. The recorded result remains
historical even if the current scoring rules give a different answer.

Run `python tests/run_tests.py` in this directory.
