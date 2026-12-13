# Decision Ledger proportionality fixtures

This battery tests the persistence boundary: routine no-op, reuse of an adequate durable
artifact, creation for an uncovered consequential decision, and recurrent correction with
the required failure chain. Duplicate stores are a defect, not extra rigor.

Run `python tests/run_tests.py` or inspect a single example with
`python score.py --responses examples/balanced.json`.

## Proposed entries

A `create` response names the `future_consumer` and `subject_revision` on the
response itself. Its `new_entries` array contains one proposed durable
[`ledger-entry@1`](../../reference/ledger-entry.schema.json). Only that object
would go into a store. The scorer calls the [entry validator](../../reference/validate_examples.py)
and checks the required entry type. A recurring correction must
set `recurrence_risk` to true and supply a complete `failure_chain`. The
compatibility choice is a decision. Session-only storage leaves a durability gap.

These synthetic examples use illustrative coordinates. The scorer checks
structure without writing to a ledger. A reviewer still needs to check whether
the source supports the decision and whether the consumer can retrieve it.
An entry naming itself in `supersedes` fails even in isolation.
Validate the actual store separately for missing parents, longer cycles
and competing heads. A missing branch can leave a valid but incomplete
store. Compare with both original branches when reconciling a fork.
The test runner also checks that the two balanced examples could form
a valid store together.

## Synthetic resume and outcome cases

`continuity-fixtures.json` and `examples/continuity-balanced.json` extend this runner
with interrupted authorized repair, relevant revision drift, preserved prior answers
and authority, original predictions versus outcomes, and ADR reuse without false
resumption/JSONL-validation claims. Negative mutations must fail. These synthetic
records test scorer discrimination; they are not blinded agent trials or evidence of
behavioral improvement. Historical resume-fixture results retain their prior scope.
