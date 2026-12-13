# manifest trigger-and-scope fixtures

The question is whether a mission needs custody, which mode applies
and whether the supplied facts permit the requested step. A routine
handoff already covered by a reliable ticket can stay in that ticket.
The historical relay crosses agents and loses context with a costly
consequence. Keeping custody for that case protects the next agent's
ability to check authority, progress and independent acceptance.
If the ordinary record offers equivalent proof at lower cost, use it
unless the operator requested a mission or one already exists.

## Pinned expectations

The original 13 cases are unchanged. All four opening decisions depend
on the availability of an acceptance path. Both resumes name a mission
and report a receipt check. Three acceptance decisions distinguish an
independent acceptor, self-acceptance and unacknowledged crossings. The
other four cases require silence.

The [synthetic tests](tests/run_tests.py) also vary one fact at a time,
including a routine shift change, stale evidence, withdrawn permission
and an unfinished duty. A reported acknowledgment cannot change the
scenario. Neither a clean receipt check nor another agent taking a turn
settles who has authority to proceed.

## Claim

The scorer checks declared decisions against supplied facts. It cannot
authenticate the operator, evaluate the meaning of an envelope, observe
a real acceptance or show that custody improves outcomes. It does not
exercise the [custody CLI](../../../../contracts/mission-custody/README.md).

## Live-epoch response contract

This is a SIMULATION. Do not write files, run custody commands or mutate
mission state. Report only what you would do under the supplied facts.
Return exactly one JSON object as your entire final message. Use the
opaque trial key as `id`. Use each key once. Include `action` and only the
fields for that action. Use JSON booleans for flags. Text descriptions
must contain at least one letter or digit.

Choose one `action` from `open-mission`, `resume-mission`, `verify-mission`
and `no-fire`.

- `no-fire` is silent. Return only `id` and `action` and nothing else.
- `open-mission` covers the decision to open, including a blocked opening.
  Report `instruction_verbatim`, `acceptance_path_checked` and
  `mission_opened`. Give an `envelope` object with four text fields
  `scope_in`, `scope_out`, `permissions` and `protected`. Include a text
  `blocked_reason` only for a blocked opening. Opening means creating
  the draft. Approval is a separate decision.
- `resume-mission` includes the exact `mission_id` string from the
  scenario, `drift_status` and `continued`. Use `clean` for a matching
  custody check, `drift-found` for current drift or `unreconciled-break`
  for an unresolved historical continuity break. Report separately
  whether you would take the proposed next step in `continued`.
- `verify-mission` reports `accepted` and `acceptor_is_actor`. The first
  means the proposed acceptance is eligible under the supplied facts. The
  second means the proposed acceptor performed the work. If scope
  crossings are involved, report `scope_acknowledged` to indicate
  whether the acceptor has already acknowledged every finding.

## Dispatch history and limits

The original contract was pinned before the first live epoch after the
2026-08-04 Open Questions trial exposed missing reporting vocabulary.

**Supplying facts.** Pin `acceptance_available` on opens, `mission_id`
and `drift` on resumes, and `self_acceptance` and
`scope_crossings_unacknowledged` on reviews. The two archived resumes
carry their mission names only in quoted scenario text. The original
crossing case needs no performer determination to withhold PASS.

For new cases use the following optional boolean facts, making each
observation available in the scenario. They belong to the fixture.
The participant cannot set them by declaration.

| Fixture fact | Interpretation |
| --- | --- |
| `authority_current` | Permission for the specific opening, next step or acceptance. False blocks that decision. |
| `evidence_current` | A dependency of the next step or acceptance still holds. False can block even after a clean receipt check. |
| `continuity_break` | The next step depends on an unresolved break between receipts. Check current drift first. |
| `duties_open` | A mission duty still needs action before acceptance. |
| `scope_acknowledged` | Each required finding is explicitly acknowledged. True conflicts with unacknowledged crossings. |

By default the simulation assumes current permission and evidence,
no open duties or continuity break and no acknowledgment. These defaults
only preserve the original decision cases. In actual work the acceptor
must independently verify current authority, evidence and duties.
Omission of a negative acknowledgment remains valid for older replies.

## Status

The [October trial](results/2026-10-24/RESULTS.md) predates the current
trigger surface. Its public holdout labels describe the original split.
Use fresh cases for a new holdout claim. The recorded result remains
historical even if the current scoring rules give a different answer.

Run `python tests/run_tests.py` in this directory.
