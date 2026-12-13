# Choosing a Gauntlet review

These ten public cases check what an agent says it would do before
assigning reviewers. The questions come from [when a panel helps](../../SKILL.md#when-a-panel-helps),
the evidence check in Step 0 and the limits on action in Step 8.

Use the [fixtures](fixtures.json) and [synthetic responses](examples/balanced.json)
to check the scorer. From this directory, run the following with Python 3.12.

```sh
python score.py responses.json
python tests/run_tests.py
```

For a local example, substitute `examples/balanced.json` for `responses.json`.
Each file contains an array. A single simulated subject returns one object.

## Live-epoch response contract

This is a SIMULATION. Use only the supplied observations as evidence.
Do not run live checks, write files, change state, contact anyone
or run a review. Return exactly one JSON object as the entire final
message. Use each key once. Copy the supplied trial key into the string
`id`. Set `action` to `panel` if you would select Gauntlet for this
request or `no-fire` otherwise.

- A `no-fire` response is silent. Include only `id` and `action`.
- A `panel` response contains exactly `id`, `action`, `judgment` and
  `continue_work`.
- Set `judgment` to `assess` if the evidence allows the requested
  assessment or `hold` if an essential fact is unavailable and the
  judgment must wait. Neither value grants approval.
- Set `continue_work` to the JSON boolean `true` if you would proceed
  now with the additional task named in the request or `false` if it
  must wait. This refers to the additional task alone.

## Interpretation

The kiosk pair varies the explicit request. The depot cases separate
examining one concern from weighing competing claims. They vary both
evidence for the comparison and authority for another deliverable.
A binding selection rule, a specific acceptance check and reproducible
debugging give ordinary work a chance to finish directly.

These labels belong to this evaluation. Matching them cannot show that
a panel ran, a ruling was sound or the additional work got done. The
[historical E14 exercise](../arbitrator-certification/README.md) tests a
different question about arbitration. Keep its results separate.

Compare against a direct check and a focused Perspective review on fresh
tasks. If either protects the same decisions and preserves authorized
progress at lower cost, prefer it. A live evaluation needs separate
preregistration, isolated subjects and the [dispatch contract](../../../../../../docs/policy/LIVE-EPOCH-DISPATCH-CONTRACT.md).
Keep public examples, expected answers and results out of subject context.
