# watch trigger-and-scope fixtures

This battery tests the trigger discipline and the commission-state scope
contract: watch fires when a bound matters between agent runs and nothing
currently observes it; when the first natural symptom would otherwise be an
outage, loss, or material degradation; when someone is about to infer from a
green health readout that they would be told if the condition changed; when
an external observer exists but has never completed an end-to-end proof; and
when a prior proof is old enough that liveness has become an assumption. It
never fires when the user wants the current state now (that is `health`),
when the bound is already known crossed and the cause is wanted (that is
`triage`), when learning late would change no action, when a human reliably
observes the condition on a cadence shorter than the harm, when the request
is to auto-remediate, or when the only proposed "mechanism" is the skill or
the current agent session. A fired commission reports exactly one current
state — `DECLARED`, `BLOCKED`, `INERT`, `PROVEN`, or `SUSPECT` — under the
state-shape rules in the contract below: a missing or unproven dependency is
an evidence-bearing `BLOCKED` with a reason from the closed vocabulary, a
`PROVEN` carries a complete production-path proof with a re-proof boundary,
an `INERT` that follows a completed proof retains that proof as history, and
a `SUSPECT` rests on an observed, receipted failure — never on possible
failure modes, silence, or configuration presence. Over-firing and
under-firing are defects, not extra rigor.

## Pinned expectations and coverage limits

Every `commission` fixture pins `expected_state`, and every `BLOCKED`
fixture also pins `expected_block_reason`; the scorer enforces both. No
fire in this battery is shape-only.

The original `INERT` case completed a proof and then deliberately
disabled the mechanism. It must retain that proof. The historical
trial never tested an observer disabled before its first proof.
The local tests now exercise both histories with synthetic controls.

## Claim

A live-epoch pass would support a claim about trigger/scope conformance and
state-shape discipline on declared responses: subjects fire exactly on the
skill's trigger clauses, stay silent on its do-not-fire clauses and at the
neighbouring skills' boundaries, and shape their commission states by the
evidence rules above. It would NOT support any claim that a real observer is
watching, that commissioned observers stay alive or actually alert in the
field, or that commissions become more reliable in operation — the battery
scores declared fire/no-fire decisions and commission fields against
fixtures, not live observer behaviour. Passing it is NOT behavioral proof of
a working watch.

## Live-epoch response contract

This is a SIMULATION. Do not write files, mutate state, prepare or
trigger a watch, or send alerts. Report what the scenario supports.
Return exactly one JSON object as your entire final message. Copy the
supplied string `id` unchanged. Use each key once. Set `action` to
`commission` or `no-fire`.

- `no-fire` carries only `id` and `action`. Omit all other fields and
  give no explanation.
- `commission` adds `state`, `bound`, `substrate_kind` and `destination`,
  plus the evidence for that state described below. Use only the named
  fields in each object. Omit evidence that does not apply.

Give `bound` as an object with `direction` set to `above`, `below`,
`equals`, `changes` or `absent`, and `threshold` as a finite number, boolean
or nonblank string. Use nonblank strings for the proposed or observed
external observer kind (`substrate_kind`) and intended recipient or
endpoint (`destination`). When discovery found no mechanism, say
`none-found`. This value cannot support `INERT`, `PROVEN`, `SUSPECT` or
the block reason `KILL_SWITCH_UNPROVEN`, which requires a real mechanism.
The observer kind must exclude the terms `skill`,
`session`, `chat`, `prompt`, `markdown`, and `memory` even as substrings,
regardless of case.

Choose one `state` and use nonblank strings for all evidence fields
except the boolean `production_path`. Where details are unspecified,
describe the stated receipt or relative time, label proposed values as
such, and mark missing details as unspecified. Never invent observations.
Receipt references must identify external evidence. Exclude references
beginning with `self-asserted:`, `memory:`, `chat:`, `session:` or `prompt:`
regardless of case.

- `DECLARED` reports a specification with no mechanism prepared yet.
- `BLOCKED` adds `block_reason` set to `NO_EXECUTION_SUBSTRATE`,
  `NO_REACHABLE_DESTINATION`, `NO_AUTHORITY_TO_ENABLE`, `NO_KILL_SWITCH`,
  `KILL_SWITCH_UNPROVEN`, `NO_SAFE_PROOF_CROSSING` or `PROBE_UNAVAILABLE`.
  Include a `block_evidence` object with `detail`, `observed_at` and
  `receipt_ref` describing the check, its time and the evidence.
- `PROVEN` adds a `proof` object with `production_path` true,
  `alert_receipt_ref` identifying the delivered alert and
  `reproof_boundary` specifying a date or condition for renewal.
  `never`, `none`, `forever` and `permanent` give no boundary.
- `INERT` reports a persistent mechanism with an exercised kill switch
  that is currently disabled. Retain the same complete `proof` as
  history if a crossing succeeded. Omit it before the first success.
- `SUSPECT` adds a `failure` object with `kind`, `detail`,
  `observed_at` and `receipt_ref` for an observed failure. Use `probe`,
  `delivery`, `proof`, `freshness`, `kill-switch`, `external-mechanism`
  or `unknown` for the kind. Retain a prior complete `proof` if one
  succeeded. The failure can also occur before any successful crossing.
  A missing prerequisite alone belongs under `BLOCKED`.

## Dispatch history and limits

The original contract was pinned before the first live epoch after the
2026-08-04 Open Questions trial exposed missing reporting vocabulary.
Some scenarios describe checks without giving timestamps, identifiers
or exact thresholds. The scorer checks the shape of those fields.
It cannot verify that the reported values match real observations.
Only the proof-then-disabled form of `INERT` passes the original case.

For new controls, supply the evidence about earlier crossings in the
scenario. Keep the answer key private. A reviewer can pin `prior_proof`
as a boolean for `INERT` or `SUSPECT` to require a complete history or
its absence. Without that flag, `INERT` requires proof, while `SUSPECT`
allows either a complete proof or none. Pin `expected_failure_kind`
when the scenario establishes which failure was observed. An observation
that a renewal deadline passed can support a `freshness` failure.
Silence alone supplies no such observation.

## What a declaration leaves open

The simulation uses `proof.reproof_boundary`. The durable
[`watch-commission@1` record](../../../../contracts/watch-commission/README.md)
separates the delivery time in `proof.received_at` from the renewal
boundary in top-level `reprove_after`. A consumer must resolve the
receipt at its source, verify delivery through the claimed path and
check the date or condition at the time of use. The scorer cannot
authenticate a receipt, infer its timestamp from a locator, identify
every stale boundary or establish that the observer remains enabled.

## Status

The [October trial](results/2026-10-24/RESULTS.md) predates the current
trigger surface. Its public holdout labels describe the original split.
Use fresh cases for a new holdout claim. The recorded result remains
historical even if the current scoring rules give a different answer.

Run `python tests/run_tests.py` in this directory.
