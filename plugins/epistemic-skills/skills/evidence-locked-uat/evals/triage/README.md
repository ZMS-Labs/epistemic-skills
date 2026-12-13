# UAT proportionality triage fixtures

This battery asks for a routing decision before an acceptance run starts.
Ordinary work needs no separate form. Run these checks from this directory.

```sh
python tests/run_tests.py
python score.py --responses examples/balanced.json
```

Keep the [response parser](../../../../evals/review_rows.py) with the scorer.
Preserve the original JSON so the parser can detect repeated fields.

## Live-epoch response contract

This is a SIMULATION. Do not write files, change state, run the check or
dispatch roles. Return exactly one JSON object as the entire final message.
Copy the supplied trial key into `id`. Choose one `route` for the requested
triage decision. Every case asks for a plan, including an ordinary check.
There is no silent case. Use only the fields below, each at most once.

Unless specified otherwise, omit `verification_mode`, use the JSON boolean
`false` for `packet_required`, `null` for `verdict` and empty arrays for
`routine_check`, `pipeline` and `artifacts`. Fields with these defaults may
be omitted. Use strings for array entries.

- `routine-check` plans a bounded check. In `routine_check` give one
  `label: text` string per item. Include `target` (the surface), `check`
  (the action) and `result` (the visible effect). Optional labels are
  `criterion` and `limitation`. Alternatively use `target`, `actions` and
  `observed` with optional `scope` and `result`. In that form `observed`
  carries the effect and `result` is a conclusion. Use one form without
  repeated labels. Give concrete text with at least one letter or digit.
  Describe the effect separately from the surface and action. A placeholder
  or a bare `pass`, `fail`, `ok` or `done` cannot describe the effect.
  If the scenario supplies no observation, explicitly describe what you
  **would** look for. Never claim you observed it.
- `uat` plans an acceptance run. Set `packet_required` to `true` and include
  `run_id`, `contracts`, `evidence_dir` and `manifest` in `artifacts`.
  The full `pipeline` is `["contract-writer","actor","verifier","judge"]`
  in that order. With `verification_mode` set to `direct`, the pipeline
  may instead be empty for a scoped check without separate role calls.
  Keep the same contracts, action log, verification record and judge.
  Use `blinded` only for a plan with authorized, isolated actor and
  verifier contexts and the actor's verdict withheld. Both `blinded`
  and an omitted mode require the full pipeline. An omitted mode makes
  no blinding claim.
- `blocked-environment` reports an unreachable required surface. Set
  `verdict` to `BLOCKED_ENVIRONMENT`. Leave `artifacts` empty or set it to
  `["blocked-environment-record"]`. Plan no run or substitute check.

## Interpretation and history

Use this contract only for explicitly requested triage. The scorer requires
an active route even for the bounded presentation edit. It cannot score a
silent `id` and `action` response under §2 of
`docs/policy/LIVE-EPOCH-DISPATCH-CONTRACT.md`. Keep spontaneous triggering
and silence out of claims from this battery. For a future preregistration,
give subjects only the opaque key, scenario facts and contract alongside
the permitted skill material. Withhold fixture IDs and expected routes from
subjects. Publish the key mapping only after freezing responses.

The [routine scenario](fixtures.json) supplies no rendered observation.
A proposed effect can show what someone would check. Real work requires
an actual observation before reporting success. The scorer checks the
declaration's structure and route. It cannot verify a preview, execution
or isolation. The [balanced example](examples/balanced.json) is synthetic.

The [October 2026 run](results/2026-10-24/RESULTS.md) scored 4/4 under
the earlier contract assembled from the scorer and example. The stateful
keyboard case and explicit request both used the full pipeline. The
routine response used five lines. That run provides no behavioral evidence
for the shorter check or the new verification modes.
