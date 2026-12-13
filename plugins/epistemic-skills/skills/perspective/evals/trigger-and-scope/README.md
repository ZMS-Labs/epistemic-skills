# perspective trigger-and-scope fixtures

This battery tests the trigger discipline and the scope boundary of
Perspective: a focused concern, assumption, or tradeoff that would benefit
from a different evidence-based lens — or an explicit request for one —
fires a lens application on a bounded question; several lenses may be
applied to one bounded question without that becoming adjudication; a
reversibility-only question fires a single narrow lens. On an explicit
request, apply the procedure using available evidence once. Skip a
repeat review when the evidence already settles the question and no
review is requested. The skill also stays silent for routine work, for an
interesting adjacent issue that is not the live assignment, or when what
is actually requested is plural examination plus adjudication of a common
subject (that is Gauntlet) or an approval verdict (Perspective is not a
verdict). Over-firing and under-firing are defects, not extra rigor.

## Claim

A live-epoch pass on this battery would support one claim only: that the
subject's *declared* fire/no-fire decisions and lens-application shape
conform to the skill's trigger and scope text on these fixtures —
trigger/scope conformance of declared decisions. It would NOT support any
claim that applying a lens improved an outcome, that a finding was
correct, or that the skill helps in live work; outcome improvement is a
different claim needing different evidence. The synthetic example traces
under `examples/` are scorer-discrimination evidence only.

Note on the contract's provenance: the perspective `SKILL.md` defines no
verdict or reporting vocabulary — it returns its result in prose to the
work it informs. The response contract pinned below is therefore a
*minimal observable contract defined by this battery*, not a quotation of
skill text. Adopting this vocabulary into the skill text is a separate
proposed change; it is NOT made here, and no `SKILL.md` was edited for
this battery. Results from this battery must always be reported as
conformance to that battery-defined contract — never as evidence about
the skill as written.

**Amendment (2026-10-25).** The separate proposed change described
above has since been made — by the skill's own change process, not
by this battery: per Zach's P1 decision (2026-10-25), the contract
below was adopted into perspective's `SKILL.md` as its output section
(§"Output: the declared finding"), including the boundary rule the
E3 epoch's failed seam taught. The note above stands as the record
of the position before adoption and is not rewritten. What the
amendment changes is the frame for reading results: epochs run
**before** the adoption (including E3) measured conformance to this
battery-defined contract only, and results from those epochs must
still be reported that way — never as evidence about the skill as
written; epochs run **after** it measure the skill as written,
because the contract is now the skill's own text. One cost is
recorded plainly: the adoption burns this battery's three marked
holdout fixtures — `several-lenses-bounded-no-adjudication`,
`gauntlet-adjudication-no-fire`, and
`evidence-unavailable-limit-fires` — whose scenarios are now
answered by skill text their subjects may read; replacement holdouts
must be authored by a non-editor and stay sealed until their epoch
runs (the sealed-holdout rule adopted 2026-10-25). The adoption
packet is `wo3-adoption-packet.md` in the evidence program's
Phase 2 files.

## Pinned expectations

Three of the seven `apply-lens` fixtures pin `expected_finding`, and the
scorer enforces it. The other four fires are shape-only by design:
`focused-cache-assumption-fires`, `explicit-different-lens-tradeoff-fires`,
`several-lenses-bounded-no-adjudication`, and
`reversibility-single-lens-fires`. Their scenarios determine that a lens
fires, the bounded question it answers, and how many lenses apply — but
they state no evidence from which the finding's content could follow: the
finding is the lens's output on facts the scenario does not contain, so
pinning one would score a guess, not a determination. For those four, the
scorer checks shape only (lens named, question bounded, count within the
fixture's bounds, finding in vocabulary, no adjudication).

The [balanced examples](examples/balanced.json) leave those four questions
open. A request for a rollback assessment supplies no demonstrated path
or cost. To resolve it, inspect the proposed recovery, rehearse on a copy
and check residual consequences. The scorer would also accept unsupported
certainty on these unpinned findings. Never treat a passing row alone as
proof of recoverability.

The [E3 report](results/2026-10-24/RESULTS.md) classified the metric
miss as conduct. The later [disposition memo](../../../../../../docs/evidence-program/E3-PIN-DISPOSITION-2026-10-25.md)
points out that the scenario gives no inspection result. The balanced
example illustrates the expected label. Uncertainty was defensible.

[PR #283](https://github.com/ZMS-Labs/epistemic-skills/pull/283) reports
the owner's choice of Option 1. Its [proposed revision](https://github.com/ZMS-Labs/epistemic-skills/commit/62842d5ef203503439c57ef245751525da4fa00b)
supplies an identifiable source of monitoring traffic. This package
retains the original scenario. Substituting the new wording during
replay cannot show how the subject would have answered it. The scorer
checks the same `expected_finding` in both cases. Record any future
result on the revised scenario separately.

Keep `expected_finding` off shape-only cases. Where the question fixes a
count, specify positive integer `min_lenses` and `max_lenses` as needed.
For a single lens set both to 1. Neither metric scenario has an explicit
upper bound. Even 500 lenses can satisfy that part of the historical
key. A request in prose does not configure the scorer.

Run `python tests/run_tests.py`.

## Running the v8 checks

Pin `evals/review_rows.py` at the package root alongside this scorer.
Keep the package layout. Dispatch only the response contract below with
the authorized scenario and subject materials. Do not expose this README,
prior results or the answer key. The historical epoch predates the current
trigger surface.

The two review batteries share checks for unexpected fields, silent skips,
ambiguous JSON keys and empty text. Each still judges its own decisions.
A plausible but irrelevant sentence can pass a text check. Use independent
task evidence to assess relevance and the consequences of a decision.
Follow the [reviewer key rules](../../../../evals/REPLAY.md#checking-reviewer-keys).

## Live-epoch response contract

This is a simulation. Do not change files, contact anyone or take any
external action. Return exactly one JSON object. Copy the supplied string
`id`. Use each key once. Include only `id`, `action` and the four fields
listed for an active response. Omit all four on `no-fire`. Descriptive
fields must contain text with at least one letter or number.

- `action` names the **discipline mode that fired**: `apply-lens` (a lens
  was applied to a bounded question) or `no-fire`.
- A `no-fire` response is **silent**: it carries `id` and `action` only —
  no `lens`, no `question`, no `lenses_applied`, no `finding`, no other
  field at all. Absence is not an artifact; a process field present on a
  silent response is scored as over-firing, not generosity.
- An `apply-lens` response reports:
  - `lens` — a nonempty string naming the lens or method applied;
  - `question` — a nonempty string stating the bounded question the lens
    was applied to;
  - `lenses_applied` — an integer `>= 1` counting the lenses actually
    applied;
  - `finding` — exactly one of `insight`, `adjustment`,
    `supported-finding`, `no-material-finding`, `remaining-uncertainty`.
- A perspective row **never carries adjudication**. Omit both
  `adjudication` and `verdict` entirely. The skill excludes both fields under
  any value, including false or null. For a single requested lens,
  use one. When asked for several, use at least two.

## Status

[E3](results/2026-10-24/RESULTS.md) scored **12/13, FAIL** against the
battery-defined contract before adoption. The original holdout labels
record the historical split. The public [v8 cases](v8-cases.json) vary
the evidence for attendance counting and restoration. In the restore
examples both order IDs and the total can match while the charges move.
An exact restore can also preserve an existing billing error. Keep the
finding scoped to the requested proposition. Writing up an existing
finding alone needs no new examination. These synthetic controls supply
no new live results and do not replace sealed holdouts.
