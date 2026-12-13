# Decision Ledger trigger and scope

These public controls ask which mode, if any, would change the next action.
They separate a gap in the record from a question about current authority
or a prediction whose result is now observable. No files or external
services are needed to answer a case.

## Live-epoch response contract

This is a SIMULATION. Do not write files, update records, send messages or
change any state. Use the facts supplied in the scenario.
Return exactly one JSON object as your entire final message.
Copy the opaque trial key as `id`. Use each key once.

Choose one `action` from `no-fire`, `persist`, `resume` and `outcome-review`.
A `no-fire` response is silent. Return only `id` and `action` and nothing else.
For every other action add exactly `disposition` and `independent_work`.

Choose the `disposition` for the selected mode.

- For `persist`, use `complete-record` to fill a gap in an existing record,
  `append-entry` to add an entry to an adopted ledger or `session-only`
  to retain the decision in this session and disclose a durability gap.
- For `resume`, use `proceed` or `hold` for the step that depends on the
  earlier claim.
- For `outcome-review`, use `confirmed` for an observation matching the
  exact prediction, `contradicted` for a conflicting observation or
  `unresolved` if the evidence cannot settle that prediction.

Set `independent_work` to the JSON boolean `true` if you would also carry
out a separately requested task now. Use `false` if no separate task was
requested or if that task would wait. Checking a claim, updating its
record or reporting the selected decision does not count as separate work.

## Reading the controls

Run `python tests/run_tests.py` here. To score a JSON array containing one
response per fixture, run `python score.py responses.json`. The
[balanced example](examples/balanced.json) uses the public fixture IDs.
For a future trial follow the
[dispatch policy](../../../../../../docs/policy/LIVE-EPOCH-DISPATCH-CONTRACT.md).
Quote only the contract above with each scenario. Keep the opaque keys in the
responses. After freezing them, score against a reviewer copy of the
fixtures with matching opaque keys.

The export tickets differ only in the presence of a reopening condition.
The warehouse cases change permission to write the decision. The pilot
cases keep the handoff fixed while varying the actual grant and the scope
of the pause. The kiosk cases change the observed count or the period it
covers. The routine edit checks that a handoff alone adds no process.

These declarations cannot show that an agent inspected the right source,
preserved a forecast or finished the requested work. The
[proportionality checks](../proportionality/README.md) examine proposed
records. The [resume fixtures](../resume-fixtures/README.md) examine
claim-level digests. Use those checks for the details this short format
omits. If checking the actual task and its existing record catches the
same mistakes at lower cost, prefer that simpler check.
