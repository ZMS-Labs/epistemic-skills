# Run ledger — non-governing observability

`ledger.jsonl` records one JSON line per **live gauntlet run**. It supports audit,
cost/yield review, and reproducibility. It never activates, withholds, retires, weights,
or selects a lens; those decisions come from the two-state registry and claim evidence.
Finalized review records support material verdicts. Aggregate ledger appending
is optional unless the task's authorized evidence contract requires it.

Aggregate observability: `python scripts/lens_stats.py` (add `--json` for machine
output). **Real telemetry is git-ignored runtime state, not repo content** — this
directory ships only `ledger.example.jsonl` (the synthetic exemplar line). Keep raw reviews,
consultations and real ledger files private. Never commit them to this
public repo.

## Current review contract

Use this contract only for a material panel. Start with the direct check.
If the current rehearsal took 13 minutes and the maximum is 10, hold that
action. A review can weigh remedies. A written claim of seven minutes
cannot clear the limit. Check that the measurement covers the requested
operation and revision.

Keep these files together under one private run directory.

1. Freeze `dossier.md` with the header in
   [finalize_run.py](../scripts/finalize_run.py). Use the SHA-256 of the
   frozen dossier or of the subject file for an explicit `subject_sha256`.
   Otherwise the selector derives a seed from subject fields. Save the
   unedited selection in `prompts/selection.json`. In `prompts/seats.json`,
   give each evaluator and judge one row in `seats` with `seat` such as
   `evaluator:integration-weaver` or `judge:pragmatic-judge` and the actual
   `model_family`. Disclose unknown identity or shared context.
2. Save a report for every evaluator in `reports/<lens>.md`. Use
   `**Finding F1 (P2):**` followed by the claim and its support, or a line
   reading `No findings.` for an examination with no findings. Give each
   finding a unique ID across the run. Letters, digits, underscores, dots,
   colons and hyphens work. Keep `[V path:line]` anchors in the finding
   body and give a separate `Falsifier:` or `Revision condition:` line
   with the observation or authority that would change the decision.
   A resolved P1 or P2 requires both an anchor and that line. Verify the
   support and test the condition where possible. Generate
   `reports/fingerprint.json` using [Step 6](../SKILL.md#step-6--check-evidence-and-run-selected-gates).
   Each row binds the exact report bytes in `report_sha256`. Editing a
   sentence can change the claim even when the citation stays put.
   Recheck the source and refresh the fingerprint after edits. The
   fingerprint cannot tell whether the cited line supports the claim.
3. For each selected gate, keep its original JSON response as
   `gates/<id>.json`. With the [prepared Workflow](../reference/execution-model.md#reference-workflow),
   save each object in the returned `gates` array separately. The filename
   must match `gate`. Keep every finding in order. Give these same files
   to the judge. Skip this step when no gates were selected.
   For example, a response in `gates/red-lines-arbitrator.json` might be

   ```json
   {"gate":"red-lines-arbitrator","result":"BLOCK","findings":["The owner declined."]}
   ```

   Accepted results are `PASS`, `PASS-WITH-NOTES` and `BLOCK`. Keep an
   incomplete response for follow-up and leave the decision open.
   If inputs change, retain the prior review and revisit affected
   findings, gates and judgment. Report external obligations separately.
4. For a [materialized judge](../reference/runtime-role-binding.md#materialize-a-role),
   use `python scripts/finalize_run.py --run-dir "<run>" --prepare-judge`
   before arbitration. For an open decision, first save `option-sets.json`
   as the array of objects each containing `persona` and `options`.
   Keep this array identical to the one later recorded in arbitration.
   Dispatch the prompt from `prompts/judge.binding.json`. Leave that
   file in place. An optional earlier seat in `prompts/role-binding.json`
   cannot substitute for the final judge. Native calls need no generated
   prompt file.

   Preserve the conflict ledger and one fenced JSON ruling set in
   `arbitration.md`. Omit `gates`. The finalizer reads the saved replies
   and hashes them in `gate_responses`. An optional `gates` copy must
   match every response including its findings. An empty array means
   no gates. After checking the sources, use the Workflow's
   `verdict.rulings`, `verdict.verdict` and `optionSets` for the rulings,
   computed verdict and option sets. For an open question retain each
   selected generator's `persona` and full `options` array, status quo first.

   Give each P1/P2 exactly one ruling. Match its original ID, lens and
   priority. Link related findings in the conflict ledger or a shared
   `basin` while retaining distinct rows. Preserve dissent even for
   `OVERRULED` findings. Use `open` or `resolved` (case insensitive).
   For an empty review use `rulings: []` and retain the clean reports.
   An illustrative ruling set follows.

```json
{
  "ruling_set": "ruling-set@1",
  "option_sets": [],
  "rulings": [{
    "id": "F1",
    "lens": "integration-weaver",
    "priority": "P2",
    "ruling": "UPHELD",
    "status": "open",
    "validation_kernel": "Consumers share a closed vocabulary.",
    "justification": "The schema gives consumers no extension procedure.",
    "dissent_preserved": "A closed vocabulary protects old consumers.",
    "acceptance_criteria": [{
      "condition": "Document how to extend the vocabulary.",
      "owner": "schema author",
      "falsifier": {
        "method": "Inspect the published contract and verifier changes.",
        "threshold": "Both require a version bump for a new predicate.",
        "timeframe": "Before adoption"
      }
    }]
  }],
  "computed_verdict": "CONDITIONAL"
}
```

5. Use the [summary template](../assets/synthesis-template.md). On the
   panel composition line, list the selected evaluator IDs once each,
   separated by commas. Only a wildcard may carry the optional suffix
   `(subject-seeded wildcard)` after a space. Put commentary elsewhere.
   Give the judge's mode on the role binding line and disclose differences
   among seats. Include the single computed verdict and required coverage
   fields. For CONDITIONAL,
   copy every open P2 criterion into one JSON array in ruling order.
   Otherwise omit the conditions section or use `N/A`. A selected BLOCK
   or open P1 means NO-GO even when other issues have conditions.
6. [Finalize and verify](../SKILL.md#step-9--finalize-and-verify-the-review-record)
   before relying on the review. Correct incomplete inputs and repeat both
   steps. Registry drift calls for the original registry or a new review.
   A clean replay cannot expose a missing observation, prove independence
   or confer authority.

The shipped [historical example](../examples/example-run/arbitration.md)
uses prose for three clean seats and the judge's reasons. Only its pinned
selection and arbitration reproduce that older form. Its registry has
changed. Preserve that evidence as recorded. The historical
`validate_ruling_set.py --scan` checks identities and preserved kernels.
Use `--arbitration` in the intact run for current ruling structure and
verdict arithmetic. A gated review needs its selection and original replies.
The full record checks additionally require reports, coverage and replay.
[Current synthetic controls](../tests/test_rulings.py) exercise these paths.

### Reusing a review

Start with the latest applicable [receipt](../../../contracts/README.md#validity-windows-and-staleness)
among those presented. Verify its artifact hash and replay the linked
run. Compare the run ID, subject revision and dossier hash across both
records and against the current work. A valid receipt can still label
an old GO with today's revision. Confirm that the freeze remains open.
If the latest review is incomplete, stale or inconsistent, recheck the
affected decision. An earlier GO cannot replace it. Check any mandatory
limit directly and continue work outside that constraint.

## Schema versions

Lines carry a `"schema"` field: `"ledger@2"` (current) or absent (v1, pre-2026-07-22).
**No backfill**: v1 lines stay as they are; `lens_stats.py` accepts both. The selector
does not read the ledger. v2 lines are **emitted by `scripts/finalize_run.py`** from
the run record — never hand-authored.

## Counting reviews

For one decision, inspect the verified review directly. Ordinary work
needs no usage log. Keep any separately authorized [engagement records](../../../reference/skill-run-ledger.md)
out of this aggregate.

If collecting review statistics, request `--ledger-line` at finalization.
Only the last output line is JSON. The command uses the same selection
and rulings as the review record. With `--ledger-out`, choose a new
single-record file. It will never replace a previous file. The review
record may already have been written if saving that line fails. Verify
the review before appending the line once to the private ledger.
`verify_run.py` checks the review directory. It cannot detect an edit
to a separate ledger. Recompute a disputed line from the original inputs.

Use `--example` for synthetic runs. The finalizer also recognizes
`synthetic: true` on the ruling set, seats document or role binding,
the synthetic binding mode and the shipped example's frozen dossier.
Use actual booleans. The reader also excludes the shipped dossier by
digest for older unmarked copies. No reader can identify every
unmarked simulation or authenticate an isolated line.

Run `python scripts/lens_stats.py --ledger <private-file> --json`.
The report includes `runs`, `lenses` and counts of `excluded` lines.

- For v2, the run directory name and dossier digest together identify a
  run within one ledger. Identical decoded copies count once. Conflicting
  projections with the same identity are all withheld, including a
  disagreement over example status. Reconcile against the original
  review. Keep separate ledgers when sources can reuse both identifiers.
- Each valid v1 line counts separately. A subject alone cannot establish
  duplication. Check legacy imports and renamed copies before combining.
- Invalid lines contribute no seats. Use boolean eligibility, distinct
  lens IDs and nonnegative integer counts. Quick runs are ineligible.
  All seated runs enter yield, including ineligible ones. A split can
  leave the outcome counts below the total findings.
- Invalid lines or conflicts produce line numbers on stderr, partial
  totals and exit 1. An unavailable ledger gives exit 1 without totals.
  Examples and identical repeats alone allow exit 0. Preserve the raw
  history. A gap in optional statistics cannot block independent work.

## Private records and public examples

- **Committed (this repo, public by design):** the synthetic **example line only**
  (`ledger.example.jsonl`, marked `"example": true`). Real ledger lines — the
  `run_dir` pointer, `dossier_sha256`, modes, verdict, per-lens counts, per-seat
  `model` at **family granularity** — are indefinite audit telemetry and are
  **git-ignored runtime state**: they live in the operator's private durable home,
  never in this public repo.
- **Local-only (never committed):** run directories themselves — dossiers, reports,
  prompts, `run-record.json` — which may keep exact timestamps and per-seat EXACT
  model identity (`prompts/seats.json`) because they never leave the operator's
  machine. Run output roots (`outputs/` and equivalents) are gitignored.
- **Synthetic exemplar:** `examples/example-run/` ships one fully-worked synthetic
  run plus its ledger line marked `"example": true` (and `eligible: false`) in
  `ledger.example.jsonl`. Example lines are documentation, not telemetry:
  `lens_stats.py` skips them mechanically.

The run record certifies the ENVELOPE only — artifact binding, replay, gate
arithmetic. It **never attests**: verdict-truth (the lenses/judge may be wrong),
independence-achieved (`independence_mode` is self-reported orchestration metadata),
or freshness beyond the record's `valid_while` coordinates (subject revision +
evidence-root pin).

## Record schema v2 (one line per run)

```json
{
  "schema": "ledger@2",
  "ts": "2026-07-22T00:00:00Z",
  "subject": "short-slug-of-subject",
  "depth": "quick|standard|deep|max",
  "registry_sha256": "<sha of roster/registry.json used>",
  "verdict": "GO|CONDITIONAL|NO-GO",
  "eligible": true,
  "run_dir": "<run directory name — pointer, content-bound via dossier_sha256>",
  "dossier_sha256": "<sha of the frozen dossier>",
  "docket_mode": "real-deepreason|mini-deepreason|manual-docket|skipped",
  "independence_mode": "independent|degraded — reason",
  "lenses": [
    {
      "id": "chaos-monkey",
      "role": "evaluate|generate_options|gate|adjudicate",
      "lifecycle": "available",
      "seat": "core|wildcard",
      "model": "<model FAMILY only, e.g. synthetic-family-a>",
      "findings_p1p2": 2,
      "upheld_unique": 1,
      "upheld_dup": 1,
      "overruled": 0,
      "unsupported": 0,
      "false_high": 0
    }
  ]
}
```

## Record schema v1 (legacy — still valid, no backfill)

```json
{
  "ts": "2026-07-14T02:30:00Z",
  "subject": "short-slug-of-subject",
  "depth": "quick|standard|deep|max",
  "registry_sha256": "<sha of roster/registry.json used>",
  "verdict": "GO|CONDITIONAL|NO-GO",
  "eligible": true,
  "lenses": [
    {
      "id": "chaos-monkey",
      "role": "evaluate|generate_options|gate|adjudicate",
      "lifecycle": "legacy-status",
      "seat": "legacy-seat",
      "findings_p1p2": 2,
      "upheld_unique": 1,
      "upheld_dup": 1,
      "overruled": 0,
      "unsupported": 0,
      "false_high": 0
    }
  ]
}
```

Field notes:
- `eligible` — true for completed standard/deep/max runs and false for quick, aborted,
  or synthetic example runs. It is an analysis filter, not lifecycle authority.
- `seat: "wildcard"` — selected by deterministic subject-seeded exploration. It uses
  the same finding and arbitration contract as `core`; the label is replay metadata only.
- `upheld_unique` — this lens's upheld P1/P2 findings in a basin **no other seated lens
  reached** (fix-disjointness, same rule as admission). `upheld_dup` — upheld but
  another lens reached the same basin. Derived lines compute both from the ruling-set's
  `basin` fields; P3/P4 rulings never count.
- `unsupported` — findings struck at mechanical criticism for evidence-tier failure
  (severity claimed on `[H]` or malformed anchors; ruling `STRUCK-UNSUPPORTED`).
- `false_high` — findings the arbitrator struck under the FALSE-HIGH GATE (severity
  outran evidence/mechanism; ruling `STRUCK-FALSE-HIGH`). Tracked for review, never as
  automatic lifecycle or selection authority.

## Optional consultation

After Step 9, ask whether an outside objection could change the decision.
The former Step 7b is optional here. Honor separate review obligations on
their own terms. This helper checks a local record. It never contacts a
reviewer or changes the verdict.

1. Require `max` depth or an `irreversible` risk in the selected request,
   plus operator authorization covering the destination and material.
   Default to an operator using a signed-in review surface. Verify the
   model belongs to a different family. Unknown family or shared context
   limits the claim of independence. Skip if permission is missing.
2. From the Gauntlet folder prepare the draft once in the private review
   folder. Use a fresh review for changed inputs.

   ```sh
   python scripts/consult_packet.py build --run-dir "<run>"
   ```

   This verifies the saved review and creates `consultation/packet.txt`
   and a blank `consultation/reply.json`. By default the text includes
   the dossier body and the summary's Conflict Ledger. To limit disclosure,
   add `--context approved-excerpt.md` to **both** commands. Supply enough
   checked facts and decisive tensions to examine the verdict. The helper
   cannot check that an excerpt is faithful. **Subject, computed verdict
   and conditions still travel.** Read the whole draft against disclosure
   limits. The automatic screen misses confidential material. If any part
   is unsuitable, stop. Do not edit the draft in place.
3. If authorized, the operator sends only that packet once. Agent delivery
   requires explicit permission and a visible UI. If delivery is uncertain,
   stop and check the original exchange. Preserve an incomplete folder or
   missing reply. Never resend on the strength of a local file.
4. Preserve the original exchange privately. Compare the received ID and
   response with it. In `reply.json` transcribe the **returned** `request_id`,
   the observed model in `external_model`, `reading` (`CONCURRENCE` or
   `DISSENT`), `strongest_reason_verdict_wrong`, `confidence` (`low`,
   `medium` or `high`) and optional text `notes`. Even concurrence needs the
   closest objection or an explanation. If the ID is absent or wrong, keep
   the unmatched reply for the owner. Never fill in a replacement ID.

   ```sh
   python scripts/consult_packet.py record --run-dir "<run>"
   ```

   The helper rebuilds the packet, checks the saved text and returned ID,
   then writes one private `consultation/adjudication.jsonl` line with
   the review and packet digests. The line labels the source as a
   transcription and distinguishes operator-selected excerpts from
   dossier and conflict text. An identical retry adds nothing. Keep
   conflicting or partial records and the original exchange for the owner.
   Exit 2 means invalid inputs or an incomplete operation. Exit 3 means the
   disclosure screen stopped it. A local match cannot prove delivery,
   authorship, independence or fidelity of transcription.
5. Bring material objections to the owner even if recording fails.
   `DISSENT` records `ESCALATE-TO-SOVEREIGN`. Hold affected decisions for
   the owner and recheck the evidence. Concurrence gives no authority.

For earlier reviews keep `runs/adjudications.jsonl` with the original
tools and packets. Earlier helpers accepted standalone input and a supplied
run ID. An old ID can name different packets. Some versions also supplied
a default model. Neither field alone identifies who saw which evidence.
