# Epistemic Skills 8.0.0

**Start with an outcome you can check.** Version 8.0 keeps all 17 skill
names, shortens the catalog, and gives you a running example where an edit
can appear to work and still disappear on restart. Its offline tools let
you inspect which past results still apply and when a broken test makes an
answer impossible to grade.

**Upgrading from 7.3?** Read [Migration from 7.3](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/release/RELEASE-8.0.0.md#migration-from-73)
before changing evaluation adapters, shared missions or custom Codex roles.
Use the [installation guide](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md) and choose a single copy
for your host. For rollback, keep your settings and the
[previous release](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v7.3.0).

**What was tested.** The release covers deterministic checks and package
delivery. Each earlier epoch predates the current trigger surface of the
revised skill. No fresh agent trial, improvement over a baseline or field
benefit is claimed. See [Evidence and limits](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/release/RELEASE-8.0.0.md#evidence-and-limits).

Development started from [16b4708](https://github.com/ZMS-Labs/epistemic-skills/tree/16b4708a1404b43efd4a1efdfda4065d0d9c6d9e).
The [release plan](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/release/PLAN-8.0.0.md) describes how to qualify a frozen commit.
The [suite review](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/audits/v8-skill-assessment.md) considers what to
add, prune, merge or redesign and what evidence would change each choice.

## Try the new tools

From a checkout with Python 3.12, run the following commands. The tools use
the standard library and require no account, network or host installation.

```sh
python plugins/epistemic-skills/examples/landing/demo.py --practice
python plugins/epistemic-skills/examples/landing/demo.py --compare
python plugins/epistemic-skills/examples/landing/readers.py
python plugins/epistemic-skills/evidence.py --skill triage
python plugins/epistemic-skills/evidence.py --json
```

The [exercise](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/examples/landing/README.md)
asks you to judge a catalog repair. You edit the wrong file, observe an
effective change, lose it on restart, then fix the saved setting. A new
Python process answers each request. Every edit stays in a temporary directory.
The [invoice exercise](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/examples/landing/README.md#did-the-reader-change)
uses SQLite 3.31 or later. Try changing quantity and price separately.
One formula gives the right total until the price changes.

The [checker](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md)
runs tests for all 17 skills. It shows each recorded result alongside
a replay of the same answers with the current scorer and fixtures.
A successful check can reproduce a failed trial. The Triage oracle
recorded **4/12**. Corrections to the test changed the reading of those
answers to **9/12**. Neither score measures the new instructions.

The replay command starts battery tests and scorers in isolated Python
processes. Three installed tests previously missed a local helper under
`python -I`. Decision Ledger, Outsource and Write Goal now load the
named file directly. Run the checker only on trusted packages.

The report now [tracks selected instructions](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md#which-instructions-changed)
for each trigger and two related batteries. Compare the JSON reports
to locate changes in mode guides, shared references and response text.
Historical file comparisons show what the recording commit contained.
The files a participant received may differ.

Save a reviewed JSON report outside the package. On a later copy, run
`evidence.py --compare-inputs` with the path to that report. A change in
the selected questions, tests, rules or instructions now identifies the
affected batteries, including those without a trial. This optional
[comparison](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md#which-checks-need-another-look)
exits 1 on differences even if the old scores agree. Earlier reports
without `control_sha256` cannot serve as baselines.

Four new [sets of public examples](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md)
test when to engage Decision Ledger, Gauntlet, UAT and formal derivation.
All 17 skills now have checks for staying silent. In a depot review the
evidence may support comparing two sites while a missing board vote still
bars a register entry. None of these new cases has a trial result.

The checker identifies three replays using [historical rules for
non-use](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md#which-rule-applies-when-a-method-stays-silent).
For a new trigger evaluation use the default CLI. A silent answer carries
only the case key and action. Retain opaque keys through scoring.
Context Audit now derives permission from case facts even if the label
changes. Historical outcomes and their limitations remain intact.

## Everyday use

**Finish the requested work.** The [usage guide](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/epistemic/SKILL.md)
now gives an exit from optional review. If no result would change the
next action or the claim, deliver the checked work.
[Write Goal](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/write-goal/SKILL.md)
separates a useful finish from further improvements. A failed check
still calls for repair. A required approval still applies.

**For custom evaluations**, handle [exit 2](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md#did-the-answer-fail-or-did-the-test-break)
separately from a failed answer. The response scorers now check the
reviewer's key before assigning a grade. For example, an unreachable
required target cannot earn credit for a UAT run. The
[proportionality test](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/proportionality/README.md)
rejects inconsistent routes and impossible thresholds. Keep custom
notes separately and preserve earlier scores under their original rules.

Sixteen shorter descriptions bring the catalog to 2,657 UTF-8 bytes,
down 4,574 from 7.3.0. Both versions showed all 17 descriptions in a
fresh local Codex profile. Under [synthetic load](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/audits/v8-skill-assessment.md#what-arrives-in-a-crowded-catalog)
the inventory still showed all 17 while the renderer clipped some or
all descriptions. Shorter cues helped in some configurations.
[Check the rendered text](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#check-the-rendered-codex-catalog)
before relying on discovery. Method selection and task benefit remain open.

The [listing comparison](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/.github/scripts/check_loaded_descriptions.py)
rejects recognizable build indexes. Retain the host, version, installation
source and capture procedure. Matching plain rows alone cannot authenticate
where they came from. For same-version local updates and rollback,
[check the installed copy](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#update-or-roll-back-a-local-codex-build-at-the-same-version).
Three local builds listed the same skills while their behavior differed.

For [skills-only installations](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#generic-harness), the
quick start now works from Triage's folder. The guide explains how to
recover a missing review procedure, role definition or record checker
from the matching source. Check the selected operation even if the
host lists all seventeen methods.

The catalog exercise checks for the requested apple and pear. Try
`--compare` to see a setting survive while the order changes, and the
correct order arrive despite a changed setting.

- **Epistemic** keeps direct access to every named method. The guide and
  ChatGPT adapter skip repeated setup. A malformed installation can
  return an explicit recovery message without blocking unrelated work.
  The optional usage fingerprint checks the supplied guide bytes.
- **Triage** distinguishes an observed symptom, evidence eliminating a
  candidate and evidence establishing a cause. A worked example shows when
  to keep investigating and when to draw a narrower conclusion. An
  unsuccessful probe leaves prior supported eliminations intact. A
  background writer can still block a request that skips the direct
  call. The shorter [standalone procedure](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/triage/reference/standalone-debugging.md)
  uses the core verdict and repair instructions. Keep the two files
  together. Check what actually ran before applying a replay finding
  to the original incident. Matching snapshots can miss a handoff
  during a failed attempt. Both scorers now enforce supplied candidate
  labels and reject malformed reviewer keys. Move unrelated notes out
  of custom fixtures and supply required labels in the scenario.
  [Exchanging two archived answers](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md#can-a-correct-score-hide-a-wrong-diagnosis)
  leaves the report unchanged. Review the observation and the key.
  Limit a temporary fault to an isolated copy when possible. Preserve
  later changes when cleaning up. A missing reply can conceal a completed
  write. Check for duplicate effects before an authorized retry.
- **Health and Did It Land** remove repeated warnings and retain separate
  checks for current bounds and a change taking effect. Reuse a reading
  when it answers both questions. To verify persistence, test the same
  effect across the event in question. If a new reader hides the result,
  try both on the same data. Report an observed reversal even
  if a subsequent repair restores the intended behavior. The
  [delivery example](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/examples/landing/README.md#did-one-pear-arrive)
  shows why a correct display can hide a duplicate. Check the intended
  effect and the scope of any protection against late delivery.
- **Metacognate, Perspective and Context Audit** separate a bad measurement
  from a bad question, a useful observation from an adjudication, and a
  recommendation from permission to change instructions. Use
  [one current lens card](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/reference/lenses.md#read-one-card)
  for a focused question. The shared directory includes roles and
  exclusions. Reading a card requires neither a panel nor running a
  script. The existing exact-ID lookup still works. Shorter review
  instructions preserve both entry points and the established outputs.
  The new [invoice](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/metacognate/evals/trigger-and-scope/v8-cases.json)
  and [restore](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/perspective/evals/trigger-and-scope/v8-cases.json)
  examples separate matching a register from recovering an earlier state.
  An exact restore can preserve a billing error. Before pruning a
  duplicate, check what new instructions fit in the space it frees.
- **Recon** allows a rewrite with no unanswered questions and leaves a
  settled plan alone. Preserve the user's question limit across handoffs.
  Give one worker any follow-up. The [brief checker](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/recon/evals/brief-trigger-and-scope/README.md)
  rejects repeated question and default pairs in one report. Check
  actual deliveries separately. **Did It Land** checks the effect at its consumer.
  **Evidence-Locked UAT** handles acceptance of material user-facing flows.
- **Resolve** starts with a direct source check. It separates a metadata
  lookup, verifying one citation and synthesizing independent findings.
  Compare the final sentence with the reported outcome and its uncertainty.
  Ruling out a loss and demonstrating equivalence require different bounds.
  New cases distinguish required support from eligible papers and can
  check declared activity against supplied observations.
  Transfer retractions, disputes and shared origins into Gauntlet review.
  Research alone gives no authority to edit a library or publish a change.
  For [formal decisions](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/resolve/derivation/METHOD.md#5-end-in-one-synthesis-outcome),
  use unique option IDs and select only a listed ID. Dominance requires
  a choice. An experiment, an unresolved decision or a Pareto set leaves
  the choice open. Use bare module IDs in coverage and preserve version
  information in the derivation.
- **Write Goal** separates drafting from host changes. Use the approved
  terms directly when available. On resume, check for terms that
  would end work too early or prolong it after success. An unchanged
  ID alone cannot establish a match. Check whether the host can protect
  the requested condition when it writes. A definite conflict can reveal
  a matching job already running. A lost reply can conceal a successful
  start. Even an empty read may precede a late write. Reconcile before
  retrying. Scheduling, restart persistence and task success require
  separate evidence.
- **Open Questions** counts offers and closing checks against the user's
  question limit across interruptions. A later correction can change
  which work is authorized. A user can also accept more questions and
  then stop partway. Record which topics came up and which decisions
  remain open, even at the first question. Skip follow-ups that
  answers or checks make unnecessary. Previously deferred topics
  need no extra offer.
  The [catalog exercise](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/examples/landing/README.md)
  now includes `--scope` to show which work can continue during a pause
  and what permission a repair still needs.
- **Gauntlet** checks whether a panel is warranted before
  preparing the dossier. A measured hard limit still controls the action.
  For open questions the option generator can propose a Resolve probe.
  A proposal gives no permission to run it. Keep predictions hypothetical
  until the dossier supports them. Check the generator definition when
  updating previously installed reviewer roles.
  The [selector](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/reference/lens-registry.md#selector)
  keeps required evaluators during coverage repair and reserves wildcard
  seats. [Tier 0 controls](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/tests/test_selector_inputs.py)
  cover feasible assignments and conflicting requests.
  The review record now checks each material finding against the ruling,
  selected gates, cited locations and the summary. It derives the verdict
  from the original gate responses and rulings. Changing report text
  now invalidates the fingerprint even when all citations stay put.
  Reviewers still need to check source meaning and what the panel missed.
  The [role builder](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md)
  now binds a gate or judge card to the arbitrator and rejects blank
  cards. The [prepared Workflow](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/reference/execution-model.md#reference-workflow)
  and selected role builder derive assignments from the same record.
  For a materialized final judge, preparation and replay now use the
  same saved reports, gates and alternatives. Confirm actual delivery
  against an independent record where available.
  [Offline tests](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/tests/test_prepared_roles.py)
  check the cards in synthetic calls. Earlier trials predate the current
  instructions. Check generated roles separately after installation.
  Optional external consultation now follows verification. An objection
  stays attached to its own review even when two permitted excerpts
  read alike. The [local checks](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/tests/test_consult_packet.py)
  use invented replies. Keep the original exchange to check delivery,
  authorship and transcription.
- **Watch** checks authority before testing, distinguishes an untested
  stop procedure from a witnessed failure and checks dated proof windows
  on request. A current alert requires external evidence.
- **Outsource** distinguishes a receiver accepting the current packet
  from the origin completing its remaining duties. An existing mission
  has its own authority and acceptance path. Follow the final pointer
  and check its terms. New publication cases should supply the exact
  work ID, commit and known target capabilities. The
  [offline return checks](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/outsource/evals/trigger-and-scope/README.md#synthetic-return-and-transfer-checks)
  reject closure based on a target claim alone. For new verified
  closures supply the sent work ID and revision separately from the
  closure commit. Caller integration still requires its own authority.
  After an uncertain handover, check the shared decision and any
  in-flight work before retrying. New transfer simulations can vary a
  receiver's reply, withdrawal before acceptance and permission to
  publish independently. Historical cases lack these observations.
  A fresh offer after withdrawal needs a new packet commit and agreement
  even if the work is identical. Find the unchanged reply forms in the
  [delegate](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/outsource/reference/HANDOFF_TEMPLATE.md)
  and [transfer](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/outsource/reference/TRANSFER_TEMPLATE.md)
  templates. The delegate header can now carry `QUESTION`.
- **Decision Ledger** starts with the record the next reader already
  uses. Recheck claims that affect the next action. A missing grant
  holds the dependent step while authorized work continues. Preserve
  the prediction chosen for the run, even when a later revision
  matches the outcome. An existing ticket link can suffice if its
  source will remain available. A proposed record that supersedes
  itself now fails the [entry check](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/decision-ledger/evals/proportionality/README.md).
  Compare both branches before relying on a merged history.
- **Manifest** can record a deliberate removal or rename. With the latest
  receipt and a reason, `retire-artifact` records that the old path should
  stay absent. It preserves the original history. A subsequent reappearance
  is detectable on resume and before acceptance. PASS rechecks current
  receipts and declines contributor self-approval. An acknowledged
  sibling write can survive resume without a second acknowledgment.
  Use `resume --check` for a read-only inspection of covered files.
  Review the grant and checkpoint hash together with `status --with-digest`.
  Keep that hash with the decision. For creation alone use `--create-only`.
  Check the actual result even when every recorded file agrees.
- **Run examples** use the actual method names and parse as synthetic JSON.
  The bundle builder excludes local run records and private overlays,
  and [hashes the package](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/CHATGPT-AND-OPENAI-PACKAGING.md#what-is-generated)
  including shared helpers and roles alongside the per-skill hashes.

## Migration from 7.3

All 17 names and the routine path remain available. Several inputs change
in this major version. Keep previous tools for exact historical reproduction.

| If you use… | Required change |
| --- | --- |
| Evidence collection | Check [current event eligibility](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/contracts/README.md#which-events-can-this-build-emit) before an authorized append. Use `verify_event` for v1 envelope replay. The new write path rejects skill, kind, mode and resolution rule mismatches. Preserve raw JSON. Event and product calibration file checks reject duplicate fields. Ordinary work needs no engagement log. |
| Skill usage | Follow the [private recording rules](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/reference/skill-run-ledger.md) only when the authorized evaluation or task contract requests usage data. Gauntlet keeps these lines separate from its review and aggregate. The [ZIP builder](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/CHATGPT-AND-OPENAI-PACKAGING.md#which-files-travel) excludes extra run files and checks the named synthetic examples. |
| Scorers accepting response arrays | Keep [the parser](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/review_rows.py) at the package root under `evals/`. Preserve raw JSON and reject repeated fields including nested keys. Follow the [copy and replay instructions](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md#reproducing-a-focused-review). |
| Guide evaluations | Copy the [shared checks](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/review_rows.py) and follow the [response contract](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/epistemic/evals/trigger-and-scope/README.md). Report loaded and claimed use together on available active rows. Preserve the explicit unavailable case. |
| Triage response adapters | Supply `named_cause` and `discriminating_observation` explicitly. For `UNKNOWN`, use null for both and put any observation in `symptom`. Use unpadded labels that remain distinct after Unicode normalization and case folding. Follow the [oracle](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/triage/evals/behaviour-oracle/README.md) and [trigger](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/triage/evals/trigger-and-scope/README.md) field lists. |
| Triage oracle keys | Pair each case set with its scorer. The original E6 cases require the historical scorer. An empty exact set of eliminations cannot support `NARROWED`. Exit 2 signals invalid input and supplies no verdict. |
| Local discrimination check | Keep the [single prediction exercise](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/triage/evals/behaviour-oracle/README.md#check-one-prediction-locally) separate from the live corpus. Review free text against the record independently. |
| Review and audit adapters | Omit adjudication and verdict keys in Perspective. In Recon, send only `id` and `action` on a silent decision. |
| Focused method lookup | Keep `reference/lenses.md` and `reference/lens-methods.md` together under the package root. Update Gauntlet's renderer and validator together. [Check the reported scope](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#generic-harness) before trusting a shared procedure. A standalone roster still supports direct lookup. Preserve unrelated files if a name conflicts. |
| Context Audit responses | Follow the [audit checks](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/context-audit/evals/trigger-and-scope/README.md) in every audit mode. Leave unseen loading and application unknown. Keep the applied cuts consistent with the declared order. Establish permission, rollback and path coverage before removing a duplicate. Name a survivor, incident read or governance referral only with a corresponding source in the task. |
| Recon evaluations | Update the shared parser with the three scorers. Invalid case inventories now exit 2. Check [initiative dependencies](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/recon/evals/initiative-trigger-and-scope/README.md) even on ticket cases. Supply visible facts to the subject and keep reviewer fields private. In [candidate cases](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/recon/evals/candidate-trigger-and-scope/README.md), use `drop_at_top` only for all four upper levels. The optional `required_levels` records reads established in the case. No recommendation authorizes execution or adoption. |
| Resolve evaluations | Follow the [citation contract](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/resolve/literature/evals/trigger-and-scope/README.md#80-declaration-checks). Use disjoint bare DOI lists and literal booleans. Run `prepare_cases` before dispatch. Fix invalid reviewer inputs on exit 2. Use `observed_activity` only for requested declarations backed by the scenario. For formal records, use the [runtime schema](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/resolve/derivation/reference/formal-rigor-record.schema.json). The original fixture retains an identical sibling for local references. Copy the [validator](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/resolve/derivation/validate_record.py) and module registry with the scorer. Place required official IDs in `sources.official_product_docs` on the derivations the assessed claim references. Keep theory references separate. |
| Acceptance evidence | Follow the [UAT contract](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/evidence-locked-uat/references/schemas.md). For `uat-contract@2`, bind both records to the planned case and persona. Cover all release personas, including low-priority mobile cases. Record keyboard input and focus. Preserve original gates and judge hashes. Obtain fresh evidence for missing bindings. |
| File acceptance | For `artifact-content`, record `deliveries` on the originating step. For multiple files, label every delivery and preregister `artifact_key` per output. Independently cite the step, digest and comparison. Use `expected_artifact_sha256` only for exact byte requirements with an independent reference. Prior decisions can change on replay. |
| UAT replay | Use the original judge to reproduce a historical gate. The current judge supports only `uncalibrated` and creates new files only. A file collision or unavailable hard links return exit 2. Use `--output -` for stdout. Preserve the first result when saving Workflow output as well. |
| Verification mode | Pass `verification_mode: blinded` to the Workflow only for isolated roles. Run the Python judge for direct checks. Preserve unresolved objections. A routine presentation check can use ordinary prose. The [triage evaluation](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/evidence-locked-uat/evals/triage/README.md) specifies the structured test format. |
| Interview and transfer evaluations | Use the [Open Questions contract](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/open-questions/evals/trigger-and-scope/README.md) for open choices, pending replies and release. Supply the exchange and record the closing status when no items or release remain. Follow the [Outsource checks](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/outsource/evals/trigger-and-scope/README.md) for boolean flags and transfer evidence. Preserve earlier responses intact. |
| New Outsource simulations | Use distinct claim labels and a later commit for a verified delegation. Reserve `none` for no remaining duties. Keep the label for a single open duty. For two or more, supply per-duty observations and report all outstanding labels in an `origin_residual` array. Consumers reading new cases must handle both shapes. |
| Metacognate and Perspective evaluations | Copy the [shared response checks](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/review_rows.py) with the scorers. Active replies retain the four established outputs alongside the ID and action. Check [reviewer keys](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/REPLAY.md#checking-reviewer-keys) separately. Invalid keys raise `ValueError` in Python. The CLI exits 2 without grading. Keep annotations outside the scoring fields. |
| Health and change verification evaluations | Use the specified fields in [Health](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/health/evals/trigger-and-scope/README.md) and [Did It Land](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/did-it-land/evals/trigger-and-scope/README.md). Pin subject states for each readout and verdict and persistence for each change check. Retain partial observations. A reachable consumer can still lack a permitted test. Invalid keys raise `ValueError` in `score`. The command exits 2 without a verdict. |
| Suite proportionality examples | Use the exact [frozen format](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/proportionality/README.md). Additional fields, invalid counts and extra routine process fail. This historical control cannot score the current roster. |
| Write Goal evaluations | Use the [trigger contract](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/write-goal/evals/trigger-and-scope/README.md) with literal boolean flags. For verbatim requests, supply the approved end state on the marked line. Test activation separately with `score.py --adapter`. Supply a known identity for an existing goal. Include `expected_stored` to test readback. An explicit creation conflict requires separate handling. Repair unsupported setup fields before scoring. The original 14 answers cannot verify fidelity to an unseen draft. |
| Gauntlet review records | Follow the [current contract](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/runs/README.md#current-review-contract). Save clean reports too. Preserve material IDs, rulings, dissent and selected options. Save each gate response in `gates/<id>.json` and omit duplicate results from arbitration. Lift open P2 criteria verbatim. Keep old reviews intact and use their original tools for historical replay. |
| Gauntlet selection | Use `include_ids` and `exclude_ids` for eligible evaluators only. Resolve conflicts before preparation. Check the stored request against the current one and use a fresh path when repeating selection. In new summaries give comma-separated evaluator IDs on the panel composition line. Preserve earlier reviews with their original tools. |
| Gauntlet execution | Pass risk classes as an array and judge flags as JSON booleans. Use `prepare_workflow.py` with the saved selection. Run the generated file with the returned path and digest. Omit duplicate role lists and `judgeCardText`. The raw template stops without dispatch. |
| Gauntlet fallback | Use `materialize_role.py --selection` for individual reviewers and gates. For a materialized final judge, save any generated alternatives in `option-sets.json`. Run `finalize_run.py --run-dir "<run>" --prepare-judge` before judgment. Keep `prompts/judge.binding.json` for replay. Manually assembled judge packets require a new review before reuse. |
| Gauntlet evidence scripts | Keep the scripts together. `verify_evidence.py --json` writes a JSON array to stdout and the table to stderr. Exit 1 means failed citations still need attention. Inspect any rewrite drafts, keep drafts out of active reports and regenerate the fingerprint after corrections. |
| Gauntlet statistics | See [counting reviews](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/runs/README.md#counting-reviews). Use a fresh path for `--ledger-out`. Keep the scripts together. `lens_stats.py --json` adds `excluded`. Check exit status before relying on totals. Exit 1 indicates missing input or a partial report. Preserve v1 lines. Reconcile v2 conflicts by run directory and dossier digest. Keep usage records separate. |
| Gauntlet arbitrator evaluation | [Replay E14](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/evals/arbitrator-certification/README.md) with `score.py --replay-e14`. Only that archival check returns success. For `--outputs`, exit 1 means diagnostic scores only and exit 2 signals invalid input. Remove any reliance on the old certification threshold. |
| External Gauntlet consultation | Follow the [private handoff](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/gauntlet/runs/README.md#optional-consultation) only when authorized. Both `consult_packet.py build` and `record` take `--run-dir` after Step 9. Repeat any `--context` choice. Use the private `consultation/` folder, the observed reviewer and the ID returned in the reply. Retire the standalone inputs, output paths, nonce and shared adjudication ledger for new reviews. Replay older packets with their own tools. |
| Decision Ledger records | Keep the [entry validator](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/decision-ledger/reference/validate_examples.py) with the [proportionality scorer](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/decision-ledger/evals/proportionality/README.md). Put revision and future consumer on the response, and only durable `ledger-entry@1` proposals in `new_entries`. Omit unused optional fields. Resolve duplicate keys against original sources before relying on an entry. Preserve the append-only history. |
| Resume evaluations | The [resume scorer](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/skills/decision-ledger/evals/resume-fixtures/README.md) needs all ten digests. Inspect `historical_gate`, mandatory escalations and the docs-site caution. Exit 2 marks invalid input. Retain the old scorer for exact historical output. Neither score can authorize action. |
| Mission inspection | Use a matching client and [choose the read-only check](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/contracts/mission-custody/README.md#inspect-without-advancing). Exit 3 from `resume --check` includes missing coverage. Plain `resume` can append a checkpoint. Allow the additional mission ID and latest checkpoint digest in `chain-audit@1`. Lifecycle changes require the directory name to match the stored ID. |
| Mission decisions | [Use the original checkpoint hash](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/contracts/mission-custody/README.md#keep-the-decision-with-its-checkpoint) with `--reviewed-checkpoint` when approving, writing, reconciling or accepting a reviewed revision. Omitting it retains current-state behavior. Both file verbs can replace existing files unless `--create-only` is set. Upgrade all cooperating writers before relying on local coordination. |
| Interrupted work | [Inspect the destination](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/contracts/mission-custody/README.md#after-an-interruption) before retrying. Allow `uncommitted_receipts` on `resume-check@1` and in the census. Extra JSON names or an unreadable listing can cause exit 3 on inspection or audit. Audit keeps its JSON shape and reports these findings on stderr. For `clear-fail`, supply a distinct reason fragment and a receipt admitted after the matching failed review. |
| Shared missions | Upgrade all readers and writers before the first retirement. Existing records need no conversion. A 7.3 reader can interpret the removal as drift. Record replacements separately and follow the [retirement procedure](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/contracts/mission-custody/README.md#deliberately-removed-or-renamed-artifacts). |
| Mission acceptance | Keep the required acceptor independent of effects, reconciliation and retirement. Reserve the operator when only the operator may approve. Inspect [prior conflicts and current receipts](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/contracts/mission-custody/README.md#before-an-independent-pass) before closing. Upgrade every accepting client. Earlier clients can still close stale work. |
| Watch records | Resolve duplicate fields, nonfinite thresholds and contradictory dates at the source. Use the [optional time check](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/contracts/watch-commission/README.md#check-a-dated-proof-window) for explicit timestamps. Check event-based renewal and actual operation separately. |
| Packaged installations | Save settings, roles, the existing package and mission records. Choose one installation mechanism. Reload and verify all 17 names and the loaded source. Follow the [host instructions](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md). |
| Codex native reviewers | [Check user roles](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#switching-between-730-and-800-on-codex) on upgrade and rollback. The 8.0 renderer now creates missing files only. Inspect differences and preserve previous copies outside discovery. Use `--check-home DIR` to inspect role files and competing names. The 7.3.0 writer still overwrites files. |

To roll back, restore the previous installation and its settings. Keep
8.0 histories intact and use a compatible client to finish or migrate
missions with retirements. Restoring an old checkpoint over newer work
could destroy its history.

## Evidence and limits

**Tier 0** covers the deterministic checks and the local example.
Metacognate and Perspective
results measure conformance to battery-defined contracts only. See the
[failures and corrections](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/evidence-program/CORRECTIONS-2026-10-24.md),
[open register](https://github.com/ZMS-Labs/epistemic-skills/issues/77)
and [evidence policy](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/policy/EVIDENCE-POLICY.md). The disputed
[Perspective expectation](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/evidence-program/E3-PIN-DISPOSITION-2026-10-25.md)
and scenario remain unchanged here. [PR #283](https://github.com/ZMS-Labs/epistemic-skills/pull/283)
reports approval of a revised scenario. Its adoption would start a new
comparison for that row. E3 remains 12/13.

| Host or platform | Local verification limit |
| --- | --- |
| ChatGPT and OpenAI plugin | Generated archives can be extracted and exercised locally. Personal upload, marketplace install and automatic invocation remain unverified. |
| Codex | CLI 0.172.0-alpha.2 on Linux installed a development snapshot from a local marketplace in a disposable profile. A fresh listing, forced reload and rendered prompt showed all 17 qualified descriptions. Repeat the [listing check](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#check-a-codex-plugin-listing) for the release commit. Remote install, model use, session recovery, hooks and desktop remain unverified. |
| Claude Code | CLI 2.1.346 on Linux installed the local marketplace in a temporary profile. Its inventory reported 17 skills, five agents and two hooks, even with the plugin disabled. Check [source and enabled state](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#claude-code). No authenticated session, hook delivery or model use was tested. |
| Gemini CLI | CLI 0.73.0 on Linux listed 17 skills from a local extension and from a separate link. A user copy could override Triage. Check [locations and workspace scope](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#gemini-cli). Remote installation, context injection and model use remain unverified. |
| Kimi Code | CLI 2.10.0 on Linux. [Install the package directory](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#kimi-code) to avoid repository links into another checkout. The 7.3.0 local install omitted Manifest from completion. Check the enabled plugin and reload before checking suggestions. Remote installation, actual role selection, hooks and model application remain unverified. |
| Cursor, Antigravity, ZCode and generic skill hosts | The [generic installer check](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md#generic-harness) covered local file delivery. Verify the operation in each intended host. |
| Mission custody | Linux checks only. The case-insensitive POSIX limitation in [#162](https://github.com/ZMS-Labs/epistemic-skills/issues/162) remains open. Windows and macOS require their own checks. |

The table describes local development observations. Treat every host as
**package or source checks only** for the release unless the exact checks
record a stronger observation for that commit. No authenticated model call
or live Consensus integration is certified. A listing can include disabled
skills or hide which copy wins.

### Scope and outstanding decisions

- **Release maintainer** — retain the 17 public methods and the routine
  no-skill path. Reopen a boundary when real cases show needless work or a
  missed check. The [assessment](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/audits/v8-skill-assessment.md) records
  alternatives and what would reverse each decision.
- **Evaluation maintainer** — keep the historical failures, disputed E3
  result, earlier nulls and unscored comparisons. The [validation design](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/evidence-program/V8-VALIDATION-DESIGN.md)
  still requires fresh evidence before a claim about current triggering
  or comparative performance. Close each gap only with results on the
  relevant subjects under the stated design. Inspect the question and key
  together. A valid key can still belong to a different question.
- **Host and custody maintainers** — check source selection and reload on
  the intended host before upgrading its tier. For mission custody, avoid
  case-insensitive POSIX storage until the #162 reproducer and custody tests
  pass there. Recheck when the host, storage or implementation changes.

### Release evidence

The [owner authorization for PR #289](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/release/evidence/8.0-preauthorization.md)
covers this release only. The exact subject below is the commit obtained by peeling the annotated
`v8.0.0` tag. The tag records that commit and the run IDs. The attached
records supply the verdicts that can only be issued after the commit
exists. Check that each record names that same commit before relying on it.
Missing or mismatched records leave the corresponding gate unverified.

| Gate | Status | Exact subject | Evidence | Limits |
| --- | --- | --- | --- | --- |
| Identity and scope | Frozen at tag | `v8.0.0^{}` | [Plan](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/release/PLAN-8.0.0.md) and [source](https://github.com/ZMS-Labs/epistemic-skills/tree/v8.0.0) | The development branch can advance. |
| Risk and evidence retention | Scoped above | Changes since `v7.3.0` | [Suite review](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/audits/v8-skill-assessment.md), [replay index](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/plugins/epistemic-skills/evals/replay-index.json) and [review record][review] | Historical scores stay with their original instruments. |
| Version and links | See [exact checks][gates] | `v8.0.0^{}` | Manifests, installation examples, pinned paths and handbook | External services can change. |
| Deterministic checks and CodeQL | See [job results][gates] | `v8.0.0^{}` and signed-off PR commits | Required jobs, matrices and skip reasons | Distinguish the separate macOS diagnostic for #162 from required Ubuntu checks. |
| Security, public content and provenance | See [exact checks][gates] | History through `v8.0.0^{}` and changes since `v7.3.0` | Redacted history scan, positive control, public-content and provenance review | Pattern coverage and documented exclusions apply. |
| Description-byte delta | −4,574 bytes | `v7.3.0` to `v8.0.0` | [Budget report](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/.github/scripts/check_description_budget.py) with `--report` on both revisions, [results][gates] | 7,231 to 2,657 UTF-8 bytes in the package. Actual rendered text varies. |
| Harness evidence | Tiered above | `v8.0.0^{}` plus identified earlier observations | [Bundle checks][gates] and [installation checks](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/INSTALLATION.md) | No general host qualification. |
| New trigger trials, comparisons and field benefit | Unmeasured | 8.0 instructions | [Evidence policy](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/docs/policy/EVIDENCE-POLICY.md) | No fresh Tier 1, 2, 3 or field result. |
| Designated review | See [verdict][review] | `v8.0.0^{}` | Owner-designated Codex implementing reviewer | Shared implementation context. No independent or blinded review claimed. |
| Publication identity | See [receipt][receipt] | Annotated tag, Release, archives and handbook | [Release procedure](https://github.com/ZMS-Labs/epistemic-skills/blob/v8.0.0/RELEASING.md), [checksums][sums] and [receipt][receipt] | Compare the release body to this file and verify ancestry, assets and restored protection. |

[gates]: https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/exact-gates.json
[review]: https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/designated-review.json
[receipt]: https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/publication-receipt.json
[sums]: https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/SHA256SUMS
