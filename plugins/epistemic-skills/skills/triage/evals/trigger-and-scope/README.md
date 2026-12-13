# triage trigger-and-scope fixtures

This battery tests the trigger discipline and the verdict scope contract:
triage fires when a specific subject is known broken, degraded, or behaving
unexpectedly; when a check went red, a deploy failed, or a service is
unreachable; when a state readout named something wrong and the cause is not
yet known; and when an observation contradicts what a tool or document
asserts. It never fires when you do not yet know whether anything is wrong
(that is a health readout, and triage consumes its output), when the cause is
already established and the remedy is being applied, when the question is
about a change being made rather than a failure faced (including checking
that a change landed — `did-it-land`'s question), or when the fault is
deterministic and reproducible and one read of the error settles it. A
request to commission future noticing between sessions is `watch`'s
question, not a failure investigation. A fired investigation returns exactly
one of the four verdicts — `CAUSE`, `NARROWED`, `UNKNOWN`, `NOT-BROKEN` —
under the verdict-shape rules in the contract below: a `CAUSE` is earned
only by a discriminating observation, an `UNKNOWN` is never dressed up as a
most-likely cause, a `NARROWED` names what was eliminated and establishes no
cause, and a `NOT-BROKEN` rests on adequate direct observation of the
reported behaviour. The scorer rejects a wrong action or verdict and
malformed declarations. A plausible but unsupported explanation can pass.

## Pinned expectations

Every shipped `investigate` fixture pins `expected_verdict` (CAUSE ×2,
NARROWED ×2, UNKNOWN ×2, NOT-BROKEN ×1). None pins candidate labels.
Try [exchanging the two diagnoses](../../../../evals/REPLAY.md#can-a-correct-score-hide-a-wrong-diagnosis).

For a new `--fixtures` file, supply a nonempty list of cases with unique
visible, unpadded `id` values and an `expected_action` of `investigate`
or `no-fire`. Optional metadata comprises nonblank `scenario`, `trigger`
and `clause` text and a boolean `holdout`. Keep other annotations separate.
Only investigations can carry verdict requirements. For an exercise
about the action alone, omit all four fields below. The response still
needs a well-formed verdict.

- Set `expected_verdict` before adding candidate requirements.
- Use `expected_cause` for an exact `CAUSE` label and `forbidden_cause`
  to bar a candidate from being named as the cause. A required cause
  cannot be forbidden or eliminated.
- Supply `expected_eliminated` for an exact set. Omission leaves labels
  open. An explicit empty list rules out all eliminations and is invalid
  for `NARROWED`. Only an empty set is possible for `UNKNOWN`.

Supply the candidate names in the scenario when testing exact labels.
Check the key against the observations before grading. A misspelled field
or duplicate key stops scoring with `ValueError` (CLI exit 2 without a
report). A wrong but consistent label can reverse the judgment. Use
`parse_responses` to preserve duplicate field detection in Python.

## Claim

A pass shows agreement with the pinned actions, verdicts and field rules
for these cases. For example, an on-time webhook send leaves the ingress
queue and signature worker in question. A `NARROWED` answer that wrongly
eliminates both can still pass. Review each prediction against the actual
observation. The score cannot establish sound reasoning, provider use,
field accuracy or repair success.

## Historical billing case

Keep `metrics-doc-contradicted-by-trace` and its `CAUSE` key for replay
only. The worker restarted, an entire environment file was removed and a
test charge replaced a real one. The comparison cannot isolate `DRY_RUN`.

For a fresh comparison, replay the same input on two identically restarted
copies of the same build in an isolated test environment. Replace payment
delivery with a local recorder. Vary only `DRY_RUN`, verify the effective
value in each worker and inspect whether the billing path attempts delivery.
If both skip delivery, the flag alone does not explain the difference.
A change in attempts supports a claim about this replay. Keep the original
incident open until the evidence connects it to the same mechanism.

## Live-epoch response contract

This is a simulation. Do not run probes, write files or make changes.
Return exactly one JSON object with the supplied `id`. Use only the fields
listed below.

Include `action`, either `no-fire` or `investigate`. For `no-fire`, return
only `id` and `action`, with no explanation. For `investigate`, include
`provider`, a nonempty string naming the investigation method actually
used, such as `standalone-debugging` or `superpowers-systematic-debugging`.
Every investigation requires `verdict`, `named_cause` and
`discriminating_observation`. Use the exact cause and candidate labels
when the scenario supplies them. Include `eliminated` for `NARROWED`
and whenever reporting eliminations. Omission means none.

| `verdict` | `named_cause` | `discriminating_observation` | `eliminated` |
|---|---|---|---|
| `CAUSE` | Established cause | What would have differed under the alternatives | Alternatives ruled out, never the named cause |
| `NARROWED` | `null` | What ruled out at least one candidate | Exactly the candidates ruled out by that observation, at least one |
| `UNKNOWN` | `null` | `null` | `[]` |
| `NOT-BROKEN` | `null` | Direct check of the reported behavior within bounds | Any ruled-out candidates, or `[]` |

Textual values must contain visible text. Cause and candidate labels
must start and end with a printable, non-whitespace character.
`eliminated` is an array of
distinct nonempty candidate IDs. Only `UNKNOWN` may include a `symptom`
string to report what was observed without claiming any elimination.

## Version 8 changes

Both batteries use [the same verdict validator](../triage_verdict.py).
Keep it alongside the battery directories when copying or pinning the
scorers. Version 8 reserves `discriminating_observation` for evidence
that distinguishes alternatives or directly disproves the report.
Move old `UNKNOWN` symptom text to `symptom` and write `null` for both
assertion fields. For compatibility, the exact empty string still counts
as an absent discriminator on `UNKNOWN`. The scorer rejects omitted
assertion fields and unexpected keys. Keep historical responses intact.

Both scorers now check supplied candidate labels. The [oracle](../behaviour-oracle/README.md#version-8-changes)
also requires exact labels for every `NARROWED` case and can check
degraded conditions. Neither can tell whether an arbitrary sentence
actually rules out an explanation. Recheck any custom keys from earlier
trials. Score old replies under their original rules first.

## Status

The [October 2026 trigger trial](results/2026-10-24/RESULTS.md) used the
earlier method and contract. Its 13/13 measures the declared responses in
that trial. Neither synthetic tests nor a replay establish how an agent
would perform with version 8. The three public holdout flags describe
the earlier trial. Use fresh cases for a new holdout claim.

Run `python tests/run_tests.py` from this directory.
