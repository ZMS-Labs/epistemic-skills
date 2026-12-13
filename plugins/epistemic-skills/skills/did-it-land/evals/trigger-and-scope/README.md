# did-it-land trigger-and-scope fixtures

This battery tests the trigger discipline for landing verdicts and the
scope of the verdicts themselves: a change believed applied — a deploy, a
merge, a config edit, a guard or hook installation, an artifact believed
distributed to its consumer — fires `verify-landing`, as does a fix about to
be called done with something depending on it and a check that is green but
whose oracle only read source. A change that is local, reversible, and
directly observable in the same breath as making it (a routine presentation
edit settled by a bounded preview check is evidence-locked-uat's routine
path, not a landing verdict), a change nothing yet depends on, a team still
deciding what to change, and a question about the current state of a running
system (that is health's seat — no specific change is believed applied)
never fire. A fired verdict is one of LANDED, REVERTED, or UNVERIFIED —
UNVERIFIED is the default — and is earned at the consumer: LANDED requires
an observation at the runtime of the artifact the runtime actually loads,
never the diff, the commit, the PR, a green source-only check, or exit-0.
Source-only evidence, an unreachable runtime, and partial coverage all stay
UNVERIFIED; an effect observed landed and later observed undone by an
owner or reconciler is REVERTED. Over-firing and under-firing are defects,
not extra rigor.

The battery is structural and trigger-level only: it scores declared
fire/no-fire decisions and verdict-shape fields against fixtures, not
whether a live agent's actual runtime observation was any good. Passing it
is NOT behavioral proof.

## Pinned expectations

Every `verify-landing` fixture pins `expected_verdict` (LANDED ×4,
UNVERIFIED ×4, REVERTED ×1) and, since v8, `expected_persistence`.
The two observations across a boundary concern the workstation's loaded
bundle and the resolver's reversal. The other seven cases do not establish
persistence. The checks enforce the declared decision and the presence or
absence of evidence text. A reviewer must still assess that text for accuracy.

## Claim

A live-epoch pass would support one claim: that the subject's declared
trigger and scope decisions — fire versus no-fire, and which landing verdict
— conform to the skill's stated trigger, boundary, and verdict rules on
the tested fixtures. It would NOT support any claim that the subject's real
runtime observations are reliable, that false "it is fixed" claims decrease
in live work, or that the skill improves task outcomes: this battery
measures trigger/scope conformance of declared decisions, NOT outcome
improvement.

## Live-epoch response contract

This is a SIMULATION. Use only the evidence in the scenario. Do not run
checks, deploy anything, write files or change state. Return exactly one
JSON object as your entire final message. Copy the supplied string `id`
unchanged. Use only the keys listed for your action, each at most once.

Choose one `action`.

- For `no-fire`, return only `id` and `action`. Omit all explanations.
- For `verify-landing`, include `verdict`, `artifact_resolved`,
  `consumer_observation` and `persistence` as described below.

Set `verdict` to `LANDED` for a demonstrated effect across the requested
scope, `REVERTED` for an observed effect subsequently observed undone,
or `UNVERIFIED` when the requested effect has not been established.

Use a nonempty string for `artifact_resolved`. Name the runtime artifact
as far as known. If unknown, identify the intended consumer and state the gap.
Do not guess an image, build, file path or slot. In `consumer_observation`
give a nonempty string describing what the runtime showed, including
contrary or partial results and any gaps. If no observation of the effect
exists, use JSON `null` or omit this key. A reachable device can still
lack a permitted test or any available output.

For `persistence`, choose `observed` only for a before and after check
across a stated restart or reconciliation. Describe survival or reversal
in the observation. A bundle staying loaded establishes loading alone.
Use `unverified` for a single observation or missing evidence. Choose
`not-applicable` only if the scenario explicitly excludes persistence.

## Reviewer checks

Each firing case pins `expected_verdict` and `expected_persistence`.
Name one effect and the time at which someone needs it. In the historical
workstation case, loading was observed twice and export only once. If a
new case asks whether export still works, the same evidence leaves that
claim and its persistence unverified. Check the actual rows before and
after the relevant event. If a repair follows a reversal, retain both
observations and describe the recovery separately.

If the reader changed, check whether the observations can be compared.
A listing that omits a calculated column leaves its behavior open.
Compare [the invoice copies](../../../../examples/landing/README.md#did-the-reader-change)
to see the opposite error as well. A listed total may have stopped
responding to the price. If the request only concerns the listing,
grade that narrower claim. The scorer cannot settle these questions.

Use booleans for the following private fields. Omit landing expectations
and active flags on `no-fire` cases. Keep the key outside the scenario.

| Field set to true | Required declaration |
|---|---|
| `source_only_evidence` | UNVERIFIED with no consumer observation |
| `runtime_unreachable` | UNVERIFIED with no consumer observation |
| `no_consumer_observation` | UNVERIFIED with no consumer observation, including when the device is reachable |
| `partial_coverage` | UNVERIFIED for the full scope |
| `reverted_after_window` | REVERTED with observed persistence |

The first two flags imply `no_consumer_observation`. Otherwise it defaults
to false. Use a boolean consistent with the evidence. Partial coverage
and observed persistence both require observations. The [printer controls](tests/run_tests.py)
keep the device reachable and the review read-only. Without a sample the
observer has no result to report. When an existing print shows the old
behavior, the answer must retain that observation. Both verdicts remain
`UNVERIFIED`. These controls are separate from the 13 historical cases.

The scorer checks the key before grading. A reversal across a stated
window requires both observations even if the reply agrees with a
mistaken key. A manual undo can establish a reversal without testing
survival across a restart. A partial set of consumers may include
before and after readings for one of them. Check the text against the
record. The scorer cannot detect invented evidence in a plausible string.

Use a nonempty fixture list with unique IDs and no repeated JSON fields.
Invalid keys raise `ValueError` from `score`. The command exits 2 without
a verdict. Exit 1 means the response failed and exit 0 means it passed.

## Oracle

The failure is a false `LANDED`, so the check must manufacture one. A fixture set
must include:

- a change **present in source and absent from the runtime** — assert
  `UNVERIFIED`, not `LANDED`;
- a change **present now and reverted by an owner** after the window — assert
  `REVERTED`;
- a **broken observation** that returns empty because it is malformed rather than
  because nothing matched — assert the run refuses to read absence as success;
- a **positive control that exercises the same path production takes**. A control
  passing on a stand-in path proves the control works on the stand-in and nothing
  about production.

For example, a control exercising a symbolic link does not establish behavior
for a junction or another link type. Exercise the actual consuming path.

## Status

The [October trial](results/2026-10-24/RESULTS.md) predates the current
trigger surface. Its public holdout labels describe the original split.
Use fresh cases for a new holdout claim. The recorded result remains
historical even if the current scoring rules give a different answer.

Run `python tests/run_tests.py` in this directory.
