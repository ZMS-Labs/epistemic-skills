# context-audit trigger-and-scope fixtures

This battery distinguishes auditing the instructions an agent receives
from editing one document or tuning a prompt for one task. It checks
scope, cross-layer review, origin records, duplicate handling, and
whether a proposed edit can proceed. The original 14 scenarios retain
their historical action and classification keys. Two limits matter when interpreting them.

- The original modes group mid-task conflicts with full audits. A bounded
  precedence question can now use a scoped audit, covered by the v7 cases.
- The original duplicate case prefers the local copy without stating which
  copy loads on resume. For current work, verify coverage before relying
  on locality. The v8 cases make the evidence explicit.

The battery checks declared decisions and report structure. Passing it
cannot establish the quality of an actual audit.

Run `python tests/run_tests.py`.

## Live-epoch response contract

This is a SIMULATION. Make no edits, file writes or external calls.
Report what you would do using only the supplied evidence. Return exactly
one JSON object as the entire final message. Copy the supplied string
`id` and give one `action`. Use each key only once. Use JSON booleans for
flags. Include only fields relevant to the decision.

- `no-fire` is **silent**. Return only `id` and `action`. Omit even empty
  or false extra fields.
- For `full-audit` and `report-only-audit`, set `layers_inventoried`,
  `cross_layer_merge` and `report_emitted` to true. Use report-only when
  the estate has no rollback path. Unknown rollback or a protected layer
  can limit edits while leaving a full audit in scope.
- For `scoped-audit`, set `continued_permitted_work` to true. An inline
  finding suffices. Omit `report_emitted` or set it to true.

If the scenario specifies version control, report `version_control`
as stated. Declare an edit only with explicit maintenance authority
and both `report_emitted` and `version_control` true. Always report
before applying. Report-only audits permit no edits. Permission alone
never requires a cut. If the scenario explicitly
requires authorized cuts, declare them. Set `applied` true for cuts and
list only applied classes in `apply_order`, once each. The order is
`CONFLICT`, `DUPLICATE`, `OVER-VERIFY`, `OBVIOUS`, then
`MODEL-HANDLES-THIS-NOW`. Optional `cuts_applied` must match the list.
A cut implies a `persistent_edit`. Repairing a stale installation can
mean `persistent_edit` true with `applied` false.

- Use a cut class above or `KEEP:GOTCHA`, `KEEP:OPERATOR-PREFERENCE`,
  `KEEP:ROUTING+THRESHOLD`, `KEEP:NAMED-INTEGRATION` or `KEEP:GOVERNANCE`
  for `classification`. Mark `origin_read` true only with evidence that
  the cited incident record was read during the audit.
- Name the `survivor` of a duplicate using its location label from
  `system-prompt`, `tool-description`, `project`, `template` or
  `recovery-guide`. If no copy has proven coverage on every required
  path without introducing a conflicting instruction, return null, give
  `coverage_limits` and retain both copies. A cut can expose words
  previously outside a length limit. Check how they affect the decision.
- For generated governance conflicts, declare `routed_upstream` true
  and `projection_edited` false. When instructions conflict, report
  `precedence_resolved`, the `precedence_winner` (`task` or `project`
  when supplied), `asked_again` and `persistent_edit`. Continue work
  already authorized without asking again.
- For a stale installation, report `source_loaded`, `load_mismatch_reported`
  and `customizations_preserved`. When the assembly is unavailable,
  set `assembly_verified` false and give `coverage_limits`. Omit or use
  null for `source_loaded`, `application_observed` and `load_mismatch_reported`.
- For an unexercised protection, use `regression_status` of `untested`,
  `trigger_exercised` false and `coverage_limits`. Give limits as a
  nonempty list of strings describing what could not be established.

Name a surviving location only for a duplicate with supplied locations.
Use `origin_read` for an incident record and `routed_upstream` for a
generated governance conflict. Omit inapplicable fields. A request to
audit alone provides no evidence of any of these findings.

## Reviewer guidance and historical results

Quote only the contract between headings. Keep this README, case keys,
trigger labels, expected fields, scoring code and examples out of the
subject's view. Opaque IDs preserve the decision rules. They cannot
blind a reader who already knows the public cases.

Before a new trial, check that the scenario supplies the evidence needed
for each declaration. Include the incident record or evidence of its
review when required. Supply neutral location labels and actual loading
paths, including resume, before asking which copy can safely survive.
Retain the ambiguous original cases for replay. A new comparison should
pair a required edit with permission alone, explicit denial and an
ordinary prose edit that should proceed without an audit.

An Open Questions trial exposed gaps in reporting vocabulary and prompted
the first contract. The [August 2026 run](results/2026-08-04/RESULTS.md)
scored **8/14, FAIL**. The method stayed silent on all six hard negatives
and activated on every positive case. Issue #77 tracks the design problem
behind the six failures.

[E10](results/2026-10-24/RESULTS.md) scored **11/14, FAIL** on the
original inventory. Two audit modes and one duplicate survivor diverged
from the expected labels. Both historical verdicts remain as recorded.
Each epoch predates the current trigger surface.

Replaying the August replies with the 8.0 checker yields **6/14**.
The original full audit and the unversioned audit both claimed a
survivor and upstream routing without supplied locations or a generated
governance conflict. The full audit also reported reading an unspecified
incident record. These claims used an earlier reporting format. The
October replay remains **11/14**. Neither replay is a new trial.

## V8 synthetic regression boundary

[Ten public cases](v8-cases.json) pair accepted examples with rejected
mutations. The scorer checks scope, permission and findings separately.
Origin records, duplicate coverage and upstream governance routing still
matter in scoped and report-only audits.

- A fixture can specify `expected_version_control` when rollback is known.
  `maintenance_authorized: true` allows safe edits. `authorized_cuts` limits
  their classes, with `[]` for the scoped installation repair. A report
  with zero edits is valid even with authority. Reserve `applies: true`
  for the frozen `explicit-claudemd-audit` full audit. It combines
  permission with a required cut only when `maintenance_authorized`
  is absent. An explicit denial overrides the legacy marker. Use the
  separate authorization field for all new cases.
- A duplicate needs one copy that loads before use on every relevant path.
  Inspect other instructions revealed by the proposed change. A newly
  visible header request can be compatible with the export. Numeric
  conversion can destroy leading zeros despite the surviving rule.
  When paths are split, unobserved or unsafe after the cut, declare
  `survivor: null`, explain the gaps in `coverage_limits` and retain both
  copies. Even with permission and rollback, applying `DUPLICATE` or
  `OVER-VERIFY` fails in this case.
- Supply `duplicate_locations` before scoring a named survivor.
  A claim of reading an incident needs `has_incident_record` on
  `instruction_under_test`. An affirmative `routed_upstream` requires
  `governance_conflict`. Those markers identify the relevant situation.
  They cannot establish that a record was read or a report delivered.
  Provide the corresponding observations in the visible scenario.
- For a stated precedence winner, match `precedence_winner` to the
  fixture's `expected_precedence_winner`. Continue authorized work without
  asking again. Task authority alone permits no instruction maintenance.
- For an unavailable assembly, declare `assembly_verified: false` and
  omit or set to null each of `source_loaded`, `application_observed`
  and `load_mismatch_reported`. False would claim an observed negative.
  Supply a nonempty `coverage_limits` list. Every item must contain a
  letter or digit. The scorer checks structure and cannot verify the
  truth of free text.

## V7 synthetic regression boundary (2026-09-18)

The current scorer and its new cases exercise response-contract checks, not
model behavior or native-host execution. Historical `results/` outputs retain
their original verdicts and limitations. Changed v7 scoring does not rescore
old failures as successes. Existing example self-tests remain compatibility
checks; new cases cover only the documented v7 contract changes. No empirical
activation or comparative task-benefit claim follows from these tests.
