# evidence-locked-uat — Schemas and Evidence Layout

Derived from `standard.md` §9 (verdicts), §47 (contracts), §59 (evidence layout), §38.3 (gate).
The Workflow script in `workflow-template.mjs` embeds these as JSON Schema constants —
this file is the human-readable contract; keep the two in sync. The deterministic judge
is `../scripts/judge.py` (canonical, stdlib Python, harness-agnostic); the `.mjs` embeds
a copy checked by `scripts/test_observations.py` for the Workflow tool.

These schemas begin only after UAT triage. A bounded routine presentation check is
ordinary verification and MUST NOT be serialized into any schema below or assigned a UAT
verdict. An unreachable material rendered target is BLOCKED_ENVIRONMENT, not a substitute
packet synthesized from source inspection.

Note: the 7-word verdict vocabulary below deliberately substitutes `NOT_RUN` for the
standard §9's `NOT_APPLICABLE` / `SKIPPED_POLICY` — a recorded narrowing, not drift.

## Verdict vocabulary (closed set)

`PASS | FAIL_PRODUCT | INCONCLUSIVE | FAIL_TEST_HARNESS | BLOCKED_ENVIRONMENT | FLAKY | NOT_RUN`

Rules: only PASS is a pass. INCONCLUSIVE / FLAKY / BLOCKED_ENVIRONMENT / FAIL_TEST_HARNESS
never convert to PASS. First run result is immutable — a rerun that passes after a failed
run makes the aggregate FLAKY (reruns get a fresh run-id; both gates are retained).

## Acceptance contract (compiler output → `contracts.yaml`)

```yaml
contracts:
  - schema_version: uat-contract@2
    id: REQ-<AREA>-<NNN>            # stable ID
    user_goal: "<what the user is trying to achieve>"
    criticality: critical|high|medium|low
    provisional: false               # true when inferred, not sourced from requirements
    preconditions: ["<verifier-checkable starting conditions>"]
    task_prompt: "<the ONLY task text the actor receives>"
    criteria:
      - id: REQ-<AREA>-<NNN>-C1
        statement: "<what must become visibly/persistently true>"
        expected_observation: "<concrete intended observation, including reload when applicable>"
        disconfirming_observation: "<concrete observation that refutes this criterion>"
        required_oracles: [rendered-ui, business-state]   # critical ⇒ rendered-ui + ≥1 non-visual
        invariants: ["<what must remain unchanged>"]
        timeout_ms: 5000
    prohibited_side_effects: ["<e.g. duplicate mutation>"]
    ambiguity_notes: ["<unresolved questions — never improvised into a pass>"]
```

Oracle enum: `rendered-ui | accessibility-semantic | business-state | network | invariant | persistence | metamorphic | artifact-content`.

Check each requested outcome against the compiled criteria. Include invariants
and prohibited side effects that would change the decision. A list of notes
cannot substitute for criteria. The judge only sees compiled requirements.
An omitted requirement or inappropriate channel can still produce a false
pass. For any claim about delivered file contents, include `artifact-content`
in `required_oracles`. A successful download can carry incorrect data.

Give each required output its own criterion. If several files can arrive
in a case, agree neutral keys with the observer before acting. Put the
intended key in the criterion's `artifact_key` (for example `second`).
Several criteria may check the same output. Use exact, nonempty labels
with single spaces between words and no padding. Only add a criterion's
`expected_artifact_sha256` for a requirement to match known bytes exactly.
Obtain it independently before the run. Different line endings can
preserve the requested rows and still violate an exact file requirement.

New compiler output MUST use `uat-contract@2`. Unversioned historical contracts use
legacy aggregation only: the gate lists `legacy-unversioned` in `contract_versions`
and adds a historical limitation; it never rewrites the source packet or asserts v2
compliance. Replay legacy contracts separately. A mix of versioned and
unversioned contracts stops planning. Unknown versions cannot PASS. V2 IDs must be unique within their
scope and match exactly. Only historical unversioned contracts allow positional
orphan matching and omit novice-mobile for low-criticality release cases.
For versioned packets, an invalid criticality (including incorrect case)
stops planning before any tier filters or actor calls.
Replaying a versioned packet under a newer judge can change the decision.
Retain the original gate and its judge hash and identify any recomputation separately.

## Actor output (structured, per case) — NO VERDICT BY CONSTRUCTION

`additionalProperties: false` everywhere. There is no verdict, success, or confidence
field; `completed` means "the actor finished attempting the task actions", not success.

```json
{
  "case_id": "REQ-X-001--returning-desktop",
  "completed": true,
  "stop_reason": "task actions finished | stop-condition name",
  "knowledge_ledger": ["facts the persona legitimately learned"],
  "steps": [
    {
      "n": 1,
      "subgoal": "…",
      "precommit": {
        "target_visible_label": "Save changes",
        "target_role": "button",
        "target_region": "lower-right of form",
        "expected_immediate": "busy state",
        "expected_stable": "confirmation visible",
        "prohibited_effects": ["email changes"]
      },
      "action": "click | type '<text>' | press Tab | …",
      "screenshots": {
        "before": "cases/<case>/screenshots/001-before.png",
        "target_crop": "…-target.png",
        "immediate_after": "…-immediate-after.png",
        "stable_after": "…-stable-after.png"
      },
      "observed_after": "what actually rendered (description of observation, not judgment)",
      "annotation": { "noticed": "…", "expected": "…", "discrepancy": "…", "confusion": false }
    }
  ]
}
```

### Keyboard-only cases

For a versioned keyboard-only case, include `input_modality` on every step.
Record the actual keys and visible focus observations as part of the action
log. For example, a Save step could include these fields alongside its
number, subgoal, precommit and screenshots.

```json
{
  "action": "Activate Save",
  "input_modality": "keyboard",
  "keys": ["Enter"],
  "focus_before": "Focus ring on Save",
  "focus_after": "Focus ring remains on Save",
  "observed_after": "The updated name appears in the profile summary"
}
```

Record key names in order. Use `Text` for text entry to avoid saving private
values. A passive inspection such as reading the screen uses `none`, with
no keys. It still needs an action and an observed result. At least one
keyboard step is required. Record any `pointer`, `touch` or `other` input
as it occurred. These inputs or missing keyboard evidence turn a would-be
case PASS into INCONCLUSIVE. A cited product failure still stands. The judge
checks the declared fields. The verifier checks the focus and outcome against
the rendered evidence, including any focus loss or trap.

## Verifier output (per case, criterion-level)

For `uat-contract@2`, include the exact planned `case_id` in the verifier
object and save that same object to `verifier/<case-id>.json`. A filename
alone cannot establish which persona was assessed. Keep older records
unchanged. Use the original judge for historical reproduction and obtain a
fresh verifier result for a new decision if the case ID is missing.

```json
{
  "case_id": "REQ-X-001--returning-desktop",
  "criteria": [
    {
      "criterion_id": "REQ-X-001-C1",
      "status": "PASS",
      "evidence_for": ["cases/<case>/screenshots/003-stable-after.png: new name visible in profile summary"],
      "evidence_against": [],
      "uncertainty": null,
      "expected_observation": {"result": "observed", "evidence": ["reload.png: new name remains"]},
      "disconfirming_observation": {"result": "not-observed", "evidence": ["reload.png: old name did not return"]},
      "oracle_observations": [
        {"oracle": "rendered-ui", "result": "satisfied", "evidence": ["after.png: new name visible"]},
        {"oracle": "persistence", "result": "satisfied", "evidence": ["reload.png: new name remains"]}
      ]
    }
  ]
}
```

Observation results are `observed | not-observed | unknown`; oracle results are
`satisfied | violated | unknown`. Every required oracle needs exactly one cited
observation. `not-observed` means checked and absent, never unchecked silence.
The judge consumes these structured interpretations; it cannot inspect image truth,
prove the cited files exist, or establish context isolation by itself.

To pass, include supporting citations in `evidence_for`, explicitly record
`evidence_against: []` after checking for contradictions and leave
`uncertainty` null or absent. Preserve contrary evidence and uncertainty
when present. Either blocks a pass. A cited failure still takes precedence.

The verifier may not emit FLAKY (cross-run aggregate only).

### File delivery and comparison

The authorized observer captures the file in protected storage and
supplies neutral metadata on the originating actor step. Preserve every
delivery, even repeated names or identical bytes. The actor never needs
to open the file, compute the digest or learn the expected value. For
example, a step with `n: 2` might include the following fields.

```json
{
  "deliveries": [
    {"key": "second", "sha256": "d8f1aaf1101131400830076e19a6be5eca22d02c5e6f61c6740c2a90641d7990"}
  ]
}
```

The verifier opens the actual bytes as data, computes their SHA-256
independently and compares contents against known inputs. For a CSV,
check headers, exact rows, duplicates, omissions and values even when
totals agree. Cite the comparison in the `artifact-content` observation.
Include `step` (here 2) and `artifact_sha256` of the file inspected.
All digests use 64 lowercase hexadecimal characters.

- The cited action number must be unique and active. Use integers from
  1 through 9007199254740991 for `n` and `step`. Larger values can lose
  precision in JavaScript. Preserve the raw input.
- Without `artifact_key`, exactly one delivery in the case must match
  the cited action and digest, with no other deliveries. With a key,
  every delivery needs a label. Exactly one must carry that key, at
  the cited step with that digest.
- If capture, identity or inspection is uncertain, report `unknown` and
  explain the gap. An unlinked file alone establishes neither success
  nor product failure. Other witnessed failures and explicit failure
  verdicts stand. Preserve older packets. Obtain fresh evidence for
  missing links. Never infer a delivery from the verifier's own digest.
- For a required, linked, cited file with a definite observation, a
  mismatch against a valid preregistered digest forces FAIL_PRODUCT.
  The judge compares declarations. It cannot open or authenticate files,
  detect two matching false records or verify a semantic comparison.

## Judge aggregation (deterministic, in script — never an agent)

Canonical implementation: `../scripts/judge.py` (stdlib Python; run it in any harness).
The rules below are its contract; the `.mjs` embedded copy is verified against it by
`scripts/test_observations.py`; `judge.py --self-test` covers legacy aggregation.

- The Python CLI rejects duplicate JSON fields, including nested keys.
  Preserve raw inputs. Other hosts must reject ambiguous records before
  conversion to objects. Neither judge can recover overwritten values.
- Every versioned case needs a user goal, task prompt and one or more distinctly identified
  criteria with nonempty statements. It needs actor and verifier outputs
  matching the planned case ID.
  A missing or mismatched verifier ID yields `FAIL_TEST_HARNESS`. A verifier result
  without that actor, or without an action and its observed result in the log,
  yields `FAIL_TEST_HARNESS`. The case's `evidence_problems` lists structural
  defects. Without either output the case is `NOT_RUN`. Checks of the record
  cannot establish whether a person actually performed the action.
- Required channels must be distinct members of the oracle enum. Each critical
  criterion needs `rendered-ui` and at least one other channel. Check that the
  channels supply independent evidence during verification. The judge can only
  check their labels and citations.
- Identical expected and disconfirming text after whitespace normalization
  blocks PASS. Assess whether distinct wording describes genuinely different
  outcomes during review. An additional observation on an undeclared channel
  can support a result only if it names a known oracle, cites evidence and
  reports `satisfied`. Contrary or uncertain extra evidence blocks PASS.
  A failure on a required channel still takes precedence.
- For v2, a cited expected observation absent, disconfirming observation present,
  or required oracle violated forces FAIL_PRODUCT, including failed persistence after
  visible success. Missing/unknown/uncited observations, missing preregistration, or an
  unsupported contract version prevent PASS. More severe existing verdicts are retained.
- Case status: any criterion FAIL_PRODUCT → FAIL_PRODUCT; else worst non-PASS criterion
  status (severity order: FAIL_TEST_HARNESS > BLOCKED_ENVIRONMENT > FLAKY > INCONCLUSIVE >
  NOT_RUN); else PASS.
- Gate `release_decision`: FAIL if any critical/high case is FAIL_PRODUCT; PASS only if
  every case is PASS; otherwise INCONCLUSIVE. No averaging, ever.
- Every contract criterion needs one verifier row. A missing result is
  INCONCLUSIVE. Extra or duplicate verifier IDs block a v2 PASS. A duplicate
  row citing a disconfirming observation still counts as a product failure.
  Unversioned single-orphan pairs retain positional matching with the mismatch noted.
- Honesty fields are emitted BY the judge, not appended procedurally: `known_limitations`
  is a Level-1 constant, `coverage_omitted` is computed (full release-tier contract×persona
  matrix minus the cases this tier runs), and `target_commit_sha` is pinned in the gate.
  A gate.json missing these fields is incomplete — treat it as suspect, not clean.

## gate.json

```json
{
  "release_decision": "PASS | FAIL | INCONCLUSIVE",
  "run_id": "uat-YYYYMMDD-HHMMSS-<slug>",
  "tier": "smoke | standard | release",
  "calibration_status": "uncalibrated",
  "target": "<base URL>",
  "target_commit_sha": "<target repo commit SHA under test>",
  "contract_versions": ["uat-contract@2"],
  "verification_mode": "direct | blinded",
  "cases": [ { "case_id": "…", "criticality": "…", "status": "…", "criteria": [ … ] } ],
  "coverage_omitted": ["<case-id in the full matrix this tier does not run>"],
  "known_limitations": ["Level 1 constant — see scripts/judge.py KNOWN_LIMITATIONS"]
}
```

`verification_mode` defaults to `direct` in the CLI. Set `--verification-mode blinded`
only with actual context isolation and actor-verdict withholding. The reference
Workflow requires that isolation and explicit `verification_mode: blinded`
before compilation. It rejects a versioned actor report with top-level
`verdict`, `success` or `confidence` before sharing it with a verifier. Check
for leaked judgments in the content too. Neither mode grants release
authority or requires a new approver; the operator's designated reviewer remains in
control. Model/provider diversity is not established by the judge.

## manifest.json (normative)

The integrity anchor of the packet. `hashes` seals every committed JSON/YAML artifact —
gate, contracts, and the per-case actor/verifier outputs the gate was aggregated from —
so a downstream consumer can detect post-hoc tampering with the verdict OR its evidence
inputs. Screenshots are gitignored and unhashed — outside the integrity chain.

```json
{
  "run_id": "uat-YYYYMMDD-HHMMSS-<slug>",
  "tier": "smoke | standard | release",
  "target": "<base URL>",
  "target_commit_sha": "<target repo commit SHA under test>",
  "date": "<ISO 8601 run date>",
  "model": "<model/version for the LLM roles>",
  "skill_version": "<skill version string>",
  "judge_sha256": "<sha256 of the canonical judge: scripts/judge.py>",
  "calibration_status": "uncalibrated",
  "environment_fingerprint": "<build, deployment, feature flags, locale, account identity>",
  "seed": "<sampling seed, or null>",
  "sampling": "<temperature/sampling configuration, or null>",
  "tool_versions": { "<tool>": "<version>" },
  "hashes": {
    "gate.json": "<sha256>",
    "contracts.yaml": "<sha256>",
    "cases/<case-id>/actor-output.json": "<sha256 — one entry per case>",
    "verifier/<case-id>.json": "<sha256 — one entry per case>"
  }
}
```

`environment_fingerprint`, `seed`, `sampling`, and `tool_versions` are directive-required
fingerprint fields (`directive.md`: "Record seed, model/version, temperature or sampling
configuration, tool versions, and environment fingerprint"). Record them as `null` when
genuinely inapplicable — present-and-null is honest, omitted is a gap.

## Calibration status vocabulary

This judge accepts and emits only `uncalibrated`. A future build could
support `calibrated:<corpus-ref>@<date>` after verifying a qualifying
record of the full actor, verifier and judge pipeline against a named
seeded-defect corpus at the standard's threshold. This build has no
such record. Material changes to the judge, verifier prompt or contract
schema require fresh qualification. Retain earlier reports as issued.

## Verifying a packet downstream

First verify the manifest's hashes against a trusted copy and select the
recorded judge version. Recompute without running a role. Label a replay
with a different judge separately.

1. Use JSON-form `contracts.yaml` directly. For other YAML, convert
   a copy to JSON with a reader that rejects duplicate keys, including
   nested keys. Keep the original.
2. Substitute the recorded values in
   `python <skill>/scripts/judge.py --contracts <contracts JSON> --tier <tier> --run-id <run_id> --target <target> --commit-sha <sha> --verification-mode <mode> --evidence-dir <packet dir> --output -`.
3. Compare the whole result with the saved `gate.json`.
   Agreement establishes reproducible
   aggregation. Check role isolation and the actual observations separately.

Give each run a fresh directory. The CLI creates a new output, defaulting
to `gate.json`, using a hard link to the completed file. It exits 2 on
collision or a file write error. Use `--output -` for stdout where hard
links are unavailable. The Workflow returns its gate to its caller.
Protect existing evidence when saving or redirecting results. Nothing
here prevents later edits by other writers.

## Evidence directory (`<target-repo>/artifacts/uat/<run-id>/`)

This is the Level-1 evidence layout; standard.md §59 describes the aspirational full-standard
layout for higher maturity levels — do not treat §59 as this skill's contract.

```
manifest.json          # normative schema above — run-id, tier, target, target_commit_sha,
                       # date, model, skill_version, judge_sha256, calibration_status,
                       # fingerprint fields, hashes of all committed artifacts — committed
contracts.yaml         # committed
cases/<case-id>/
  actor-output.json    # committed (hashed in manifest.json)
  screenshots/*.png    # gitignored and unhashed — outside the integrity chain
verifier/<case-id>.json # committed (hashed in manifest.json; one per case, criterion-level decisions)
gate.json              # committed
summary.md             # committed; final-report format per directive (critical failures first,
                       # predicted usability risks labeled as predicted, coverage omitted, assumptions)
```
