# Lens registry — model, lifecycle, selection, and expansion policy

The canonical roster is **`roster/registry.json`** (schema: `roster/lens.schema.json`).
Every human-readable roster file and every count is **generated** from it by
`scripts/render_roster.py`. Hand-editing a generated file is drift; the validator fails on it.
Counts live in one place: `roster/INDEX.md` (generated).

Perspective and Gauntlet consume this same registry. Read the shared
[selection and method contract](../../../reference/lenses.md). Functional display
names lead discovery; stable historical IDs preserve lookup. Current v2 entry
schemas add explicit procedures, possible results (including no material finding),
revision conditions, limits and stopping. Historical v1 snapshots retain their
original interpretation and retired entries preserve their original replay fields.

### Reading and updating cards

The [shared directory](../../../reference/lens-methods.md) contains
available procedures by role and capability. Selection cautions come
from `contraindications`. Review them against the actual task. The
selector uses lexical hints and cannot establish applicability.
Preserve role and method-family limits even when reusing a card.

In a skills-only installation, consult `roster/INDEX.md` for evaluators
or find any current role by display name in `roster/registry.json`.
From this skill directory, request one exact, available ID.

```sh
python scripts/render_roster.py --lens forensic-accountant
```

This prints one card without editing the views or convening a panel.
Check **Evidence needed**, **Exclusions** and **Procedure** before
reporting a finding. Use **Revise when** to seek contrary evidence.
For example, reconciling a total can settle an arithmetic issue while
leaving the forecast uncertain. Missing, duplicate and retired IDs
fail lookup. Without Python use the matching current card in its group.

Run `python scripts/render_roster.py --check` or
`python scripts/validate_roster.py` to check the generated files.
Read the scope in the result. A roster-only check covers the group
views and index. A full check also compares `reference/lens-methods.md`
with the registry. It checks for the selection guide and its link,
without grading the advice in the guide.

Keep the two scripts together. If `reference/lenses.md` is missing
from the package, restore it from the matching source. Preserve any
unrecognized file before repairing a partial installation. From the
Gauntlet directory in a trusted checkout, run
`python scripts/render_roster.py` to rebuild missing or stale generated
files, then check again. Avoid concurrent edits. The generator checks
the destinations first, then updates one file at a time. A direct
`--lens` lookup uses the registry even when a generated file needs repair.

## What counts as a distinct lens

A lens is distinct only when it differs materially on **all** of:
object of scrutiny · evidence signature · causal/failure mechanism · output + observable
falsifier · selection conditions/exclusions. **Persona flavor is not novelty.** Domain
similarity is not automatically overlap, but a domain specialization must demonstrate a
distinct diagnostic mechanism. Opposing ideological presets (e.g. `cloud-native-purist` /
`local-first-survivalist`) are counter-modes: one `mutex_group`, one diversity unit,
co-selected only with a recorded intentional contrast.

## Workflow roles (the pipeline, replacing the old "five groups" mental model)

1. **generate_options** proposes alternatives or syntheses for subsequent
   scrutiny. Initial open-question Gauntlet generation uses `option-set@1` and
   includes a fair status-quo option. Focused use may return a bounded candidate;
   a constructive revision can examine an existing proposal. Generator work
   never satisfies evaluator diversity.
2. **evaluate** examines the subject. Only these methods count toward panel
   diversity; two modes of one mechanism count as one unit even when contrasted.
3. **gate** checks an actually applicable categorical or procedure requirement.
   It creates no new approver, model-family mandate or legal authority.
4. **adjudicate** weighs the record. `pragmatic-judge` and `bayesian-adjudicator`
   are qualitative and probability-updating modes; the latter needs defensible
   inputs, including explicitly elicited subjective inputs when appropriate.
   `sovereign-ruler` applies recorded authorized values or exposes the missing
   consequential tradeoff. `dialectical-synthesizer` is generation, emits an
   option candidate and never rules on its own proposal.

A structured participant premortem can collect actual participant narratives
before cross-talk when requested and available. Several model perspectives do
not establish participant input or an equivalent empirical intervention.

## Output contracts (canonical, used by bases, agents, and the workflow schema)

- **option-set@1**: option · assumptions · evidence/hypothesis status · differentiators ·
  upside · risks · cheapest discriminator test · kill criterion.
- **finding-set@1**: stable finding id · claim · P1-P4 · evidence refs (tiered) · reasoning ·
  hypothesis impact · observable falsifier {statement, method, threshold, timeframe} ·
  impact · proposed action.
- **ruling-set@1**: conflict ledger · evidence weights · UPHELD / OVERRULED /
  UPHELD-WITH-QUALIFICATIONS / SPLIT · preserved dissent · P1-P4 decisions ·
  acceptance criteria · computed verdict · next action.

## Evidence tiers (replaces the old [V path:line]-only rule)

- **[V path:line]** — directly verified source/probe evidence (mechanically checked by
  `scripts/verify_evidence.py`).
- **[I <- Vref]** — inference derived from cited verified evidence (names its [V] anchors).
- **[H]** — unverified hypothesis; carries zero weight at arbitration.

Accepted factual claims require [V] or [I]-anchored evidence. The historical
v1 card contract uses method, threshold and timeframe fields. Current v2 methods
state claim-specific revision conditions: evidence can defeat a factual claim;
value criteria and requirements change through their actual authority. Use
observable qualitative conditions when a numeric threshold would be fabricated.
Gauntlet packet formatting is an additional workflow contract; it does not make
a normative disagreement empirically false or a source tag adequate evidence.

## Lifecycle

`available -> retired`

- **available**: any non-retired card with a complete fingerprint and an evaluator role
  may be selected. Historical candidate/probation/admission notes remain in `provenance`
  for auditability, but never withhold a seat or discount a claim.
- **retired**: ID, version, aliases, card, provenance, and `superseded_by` are preserved
  forever so historical runs remain interpretable. Retired ids are never selected and
  never deleted in place.

Registry inclusion is a maintainer decision based on a materially distinct diagnostic
mechanism and complete falsifier contract. The old multi-stage admission lifecycle is
retired. Behavioral measurements remain useful observability, but thresholds and historical
yield never govern availability, selection, or arbitration weight. Retirement or merging is
an explicit reviewed registry edit that preserves the old coordinate.

## Collision policy

`scripts/validate_roster.py` flags available-evaluator pairs on: canonical-question
Jaccard >= 0.60; same primary capability + domain overlap >= 0.70; object-of-scrutiny
token similarity >= 0.84. Every flagged pair must be merged, mutexed, given an explicit
neighbor boundary, or waived in `COLLISION_WAIVERS` with a reason.

**Known limitation:** the similarity oracle is token-Jaccard (stdlib), not embeddings.
It caught the mechanically-divisible collisions; it will under-flag paraphrase collisions.
The behavioral battery is the real detector; until it runs, treat "0 flags" as
"no lexical collisions", not "no semantic collisions".

## Resolved 2026-07-10 (roster corrections)

Merges/retirements (IDs preserved as retired aliases):
- `first-principles-engineer` -> `first-principles-rederiver` (identical re-derivation mechanism, different tone)
- `constraint-relaxer` + `constraint-inverter` -> **`constraint-negotiator`** (new merged generator: prices constraint removal vs retention complexity)
- `meta-epistemic-auditor` -> `epistemic-auditor` v2 (claim/evidence/status matrix + uncertainty bounds + update thresholds = one job)
- `premortem-facilitator` -> retired; `inversion-thinker` retained; the premortem protocol is workflow methodology
- `protocol-archeologist` / `chesterton-gate` kept with a HARD boundary (history reconstruction with no deletion in scope vs adjudication of one specific proposed deletion)
- `cloud-native-purist` / `local-first-survivalist` -> mutex counter-mode pair `leverage-vs-sovereignty`

Partial-overlap clusters narrowed via exclusive `object_of_scrutiny` + `neighbors[].boundary`
on every member (chaos/fmea/resilience; entropy/century/tech-debt/bus-factor/explainability;
observability/on-call/forensicist; angry-customer/polisher/adoption/behavioral/wcag;
forecaster/game-theorist/logician/ecological/measurement; zen-master/scope-sentinel;
bias-auditor/sunk-cost; inquisitor/premise/rederiver/historian; ethicist vs privacy/justice/
dual-use/legal specialists).

Removed nonexistent pseudo-slugs from SKILL.md: `blast-radius`, `ethnographer`,
`total-cost`, `bikeshedding` (real ids: `fmea-analyst`, `adoption-realist`,
`unit-economics-adversary`/`opportunity-cost-accountant`, `scope-sentinel`).

## Expansion frontier bookkeeping

The former candidate group remains a provenance-oriented generated view. Its complete
fingerprints are `available`, and its current count lives only in `roster/INDEX.md`.
See `roster/candidates.md` (generated).

**Audited-candidate QUEUE (named, neighbor-mapped, NOT yet fingerprinted — do not select,
do not treat as registry entries):**
add-on: hermetic-reproducibility-auditor, model-shift-auditor, physical-security-auditor,
organizational-readiness-auditor, institutional-power-auditor,
stakeholder-representation-auditor, forecast-calibration-auditor,
capital-structure-stress-auditor, portfolio-tail-dependence-auditor,
competition-law-auditor, trade-controls-sanctions-auditor,
procedural-rights-remedies-auditor, algorithmic-contestability-auditor,
evidence-synthesis-auditor, simulation-credibility-auditor,
geopolitical-chokepoint-auditor, climate-physical-risk-auditor,
decommissioning-exit-auditor ·
experimental: cultural-portability-auditor, classification-stigma-auditor,
cross-border-escalation-auditor, planetary-boundaries-auditor,
scenario-signpost-designer, intergenerational-stewardship-auditor ·
generators: morphological-option-space-generator, backcasting-transition-path-generator,
intervention-level-alternative-generator.

**REJECTED as duplicative (2026-07-10 review) — do NOT re-add without behavioral evidence
disproving the collision:** capacity-envelope-auditor, dependency-lifecycle-auditor,
supportability-auditor, slo-error-budget-auditor, consent-integrity-auditor,
manipulation-deception-auditor, network-diffusion-auditor, trust-legitimacy-auditor,
pricing-elasticity-auditor, counterparty-credit-auditor, regulatory-horizon-scanner,
experimental-design-auditor, general-model-sensitivity-auditor, rebound-effect-auditor,
environmental-justice-auditor, real-options-stager.

## Selector

`scripts/select_lenses.py` — deterministic constrained selection with replay record
(registry version + sha256, subject vector and seed provenance, eligibility, scores,
exclusions, selected ids@versions, wildcard ids, and wildcard-ranking digest). Panel
constraints are in the script docstring and enforced post-selection
as hard errors; `--self-test` runs 1000 seeded fixtures (all must satisfy every
constraint, deterministically). Fit scoring is **lexical** (domain/capability/signal
matching) — a documented v1 limitation; a lens is gated by role/status/axis first, so a
keyword match can mis-rank but never seat a retired ID or a wrong-role card. Standard/deep
use one subject-seeded wildcard and max uses two; the run ledger is never a selector input.
Runtime loads full card text only for selected ids: panel prompt tokens scale with panel
size, not registry size.

Use `include_ids` and `exclude_ids` only for required or excluded evaluators.
Each takes an array of distinct, eligible IDs. For example,
`"include_ids": ["business-continuity-auditor"]` reserves that seat.
The lists cannot overlap, replace the judge, remove a gate or choose
generators. Leave one unreserved seat at standard or deep and two at max.
A wildcard can also supply a missing stance or specialty.

If the usual selection misses a constraint on a requested panel, the
selector keeps required evaluators, tries wildcard combinations in subject
rank order and fills remaining seats in fit order. It stops at the first
valid panel. Incompatible requests fail before writing a selection.
Check the exit status. A file left by an earlier attempt can still exist.
Replay checks the stored request only. Compare it with the current terms,
preserve the old record and use a fresh output path when terms change.

Use one JSON array of risk labels. Reserved gate labels match regardless
of case and surrounding spaces. A label by itself cannot establish the
real risk. Use literal JSON booleans for `defensible_priors` and
`operator_values_in_dossier` when present. A text value such as
`"false"` previously activated the Bayesian branch. Correct the input
and repeat selection for the current subject if a prior record has this
problem. Preserve the earlier record.

The shipped synthetic example preserves its original registry digest. After a
registry revision, verification explicitly reports `REGISTRY-DRIFT`; this does
not become a clean replay claim. Tests separately check its intact artifact and
verdict bindings and exercise full current replay on a temporary synthetic
control. Historical files are not re-stamped as new review evidence.
