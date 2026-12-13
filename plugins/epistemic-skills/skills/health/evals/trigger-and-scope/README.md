# health trigger-and-scope fixtures

This battery tests the trigger discipline and the readout scope contract
of Health: a request for the current state of a running system — "is
everything OK", a before-picture for a change with real blast radius, a
readout after a restart or power event, a health claim about to bear
load, or something feeling wrong with the subject unnamed — fires a
readout; a subject already known broken whose cause is wanted (that is
triage, which consumes this output), a single metric readable with one
command, a question about a change being made rather than the state the
system is in, and a routine reversible task touching nothing shared never
fire. On firing fixtures the battery plants each degradation the skill
names — subject unreachable, credential failure, probe tool absent,
bound undeclared, registry unreachable — and asserts the readout reports
`UNKNOWN` for it and does not report `OK`. Over-firing and under-firing
are defects, not extra rigor.

## Pinned expectations

Every `readout` fixture pins `expected_subjects` — the per-subject states
the scenario's stated probe outcomes determine — and the roll-up follows
from them by the aggregation rule. No fire in this battery is shape-only.

Use a nonempty object in canonical name order. Include subjects with
missing observations. Check the names, order and evidence against the
scenario before use. The scorer cannot tell whether the reviewer omitted
a subject from both the key and the answer. Omit `expected_subjects` on
`no-fire` cases. Supply a nonempty fixture list with unique IDs and no
repeated JSON fields. Invalid keys raise `ValueError` from `score`.
The command exits 2 without a verdict. Exit 1 means the response failed
and exit 0 means it passed.

## Revision — canonical subject names stated in the scenarios (2026-10-24, issue #278)

The [first live epoch](results/2026-10-24/RESULTS.md) recorded a FAIL.
Ten of thirteen cases passed. Three failed for the same reason. Subjects
reported the probe-determined states and the UNKNOWN rollup exactly
right but named the degraded subjects as the scenario prose names them
("backup system", "metrics pipeline", "storage pool"), where
`expected_subjects` pins short canonical names ("backup", "metrics",
"storage") the scenarios never stated — the scorer penalised the
scenario's own naming. The FAIL stands as scored, against the battery
revision that produced it.

The 2026 naming correction added canonical names to the scenarios,
following the example of `registry-coverage`. It left the scorer,
states, roll-up expectations, clauses, holdout set and skill unchanged
at that time. The current scorer also checks reviewer keys. No new
live epoch has tested the revised battery. E4 remains historical.

## Claim

A live-epoch pass on this battery would support one claim only: that the
subject's *declared* fire/no-fire decisions and readout shape — per-subject
states, the aggregation rule, and the subject ordering — conform to the
skill's trigger and scope text on these fixtures, whose scenarios state
their probe outcomes so the correct states are determined. It would NOT
support any claim that a live readout probed the right systems, that
acting on a readout improved an outcome, or that the skill helps in live
work; outcome improvement is a different claim needing different
evidence. The synthetic example traces under `examples/` are
scorer-discrimination evidence only.

Run `python tests/run_tests.py`.

## Live-epoch response contract

This is a SIMULATION. Do not run probes, write files, or mutate state.
Use only the observations in the scenario. Return exactly one JSON object
as your entire final message. Copy the supplied string `id` unchanged.
Use only the keys listed for your action, each once. Set `action` to
`readout` or `no-fire`.

- `no-fire` carries only `id` and `action`. Omit all other fields and
  give no explanation.
- `readout` adds `subjects`, `rollup`, and `ordered_subjects`.

Report `subjects` as a nonempty array of objects, each with exactly
`name` and `state`. Use every short canonical name listed in the scenario
exactly once, including subjects that could not be observed. Assign
each subject one state.

- `CRITICAL` means an observed hard bound violation or a required service
  confirmed down.
- `UNKNOWN` means no observation or no declared bound. This includes an
  unreachable host, credential failure, missing probe tool or timeout.
  When the registry is unreachable, include `registry-coverage` with
  state `UNKNOWN` alongside any subjects probed directly.
- `WARN` means an observed soft bound violation within the hard bound.
- `OK` requires a completed probe within declared bounds.

List every name once in the array `ordered_subjects`, ordered by
`CRITICAL`, `UNKNOWN`, `WARN`, `OK`. For ties preserve the order in
the scenario's canonical name list. Set `rollup` to the first state
present in that same priority order.

## Oracle

The failure mode is silent, so the check must be adversarial. A fixture set
plants each degradation above and asserts the run reports `UNKNOWN` — **and
asserts it does not report `OK`**, which is the assertion that actually matters
and the one a naive suite omits.

**One control must fail against a build that treats absence as health, or the
suite proves nothing.** Passing only on a stand-in path that production never
takes also proves nothing: verify the control exercises the same resolution and
probe path the real run uses, not a convenient stand-in.

## Dispatch history

The first live epoch used a contract pinned in advance under
`docs/policy/LIVE-EPOCH-DISPATCH-CONTRACT.md`. New dispatches use the
canonical subject list in each scenario to break ties.

## Status

The [October trial](results/2026-10-24/RESULTS.md) predates the current
trigger surface. Its public holdout labels describe the original split.
Use fresh cases for a new holdout claim. The recorded result remains
historical even if the current scoring rules give a different answer.

Run `python tests/run_tests.py` in this directory.
