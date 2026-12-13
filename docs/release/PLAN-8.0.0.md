# Epistemic Skills 8.0 release plan

**Target** · A user can try a method on a running example, check every
shipped method offline, and tell which past results still describe the
instructions they have. A maintainer can repeat the checks from an unpacked
candidate and see exactly which claims need new experiments.

**Starting point** · [main at 16b4708](https://github.com/ZMS-Labs/epistemic-skills/tree/16b4708a1404b43efd4a1efdfda4065d0d9c6d9e)
after [v7.3.0](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v7.3.0).
The [program report](../evidence-program/WAVE2-REPORT-2026-10-24.md),
[corrections](../evidence-program/CORRECTIONS-2026-10-24.md) and
[register](../evidence/BEHAVIORAL-EPOCH-REGISTER.md) describe different
stages of the work. The candidate keeps the 17 public names and the routine
fast path. Stricter evaluation inputs and the new custody operation make
this a coordinated compatibility change.

## Decisions and work that can proceed together

Before each design pass, [review the affected decisions](../MAINTAINING.md#review-the-shape-of-the-suite).
The [8.0 assessment](../audits/v8-skill-assessment.md) covers all 17
entries, alternatives, costs and reversal conditions. The
[validation design](../evidence-program/V8-VALIDATION-DESIGN.md) proposes
how to test the remaining disagreements. Keep a record of what a smaller
suite would lose as well as what a larger suite could gain.

| Decision | Depends on | Evidence and choice | Reopen when |
| --- | --- | --- | --- |
| D1. Which source defines the product? | None | Inspect the canonical package, host manifests and v7.3 tag. Build from the repository. An uploaded personal skill can lag it. | The canonical paths or supported hosts change. |
| D2. What can the old results support? | D1 | Compare the raw responses with the current scorers. E6 changed its answer key, E11 crashed, and Recon dropped a question cap. Keep each original report, label every replay, and disclose changed or unbound instructions under the [evidence policy](../policy/EVIDENCE-POLICY.md). | New, preregistered runs bind to the candidate. |
| D3. Which failures should change the product? | D2 | Separate instruction ambiguity, reporting errors and bad answer keys. Preserve [E3](../evidence-program/E3-PIN-DISPOSITION-2026-10-25.md) as scored. [PR #283](https://github.com/ZMS-Labs/epistemic-skills/pull/283) reports the owner's choice of a revised scenario. This candidate retains the original. | The revised scenario lands, the owner changes direction or a new observation distinguishes competing answers. |
| D4. What makes the example credible? | D1 | Run a fresh consumer after each edit. The [README scenario](../../README.md#see-it-in-use) requires an ineffective edit, an observed effect and a persistence check. | The consumer can report success without reading the loaded state. |
| D5. What belongs in a release? | D1, D2 | Compare source, generated ZIPs and their indexes. Keep local run data out. Publish the package and handbook under the [release procedure](../../RELEASING.md). Leave user installations untouched. | Any byte of the candidate changes, or publication is authorized. |
| D6. What earns its place? | D1, D2, D3 | Shorten discovery, share observations, move scope checks earlier and repair false passes. Preserve access to the distinct decisions in the assessment. | Inspect omitted protections, natural discovery misses, unnecessary stops and cost per correct outcome before a structural change. |

| Parallel work and owner | Depends on | Observable exit test | Replan if reversed |
| --- | --- | --- | --- |
| Evidence tooling · evaluation maintainer | D1, D2 | Run the shipped checker without Git. It must detect missing batteries, altered historical responses, a crashed scorer and a changed result. It must still show a recorded failure after a successful replay. | D2 |
| Method corrections · skill authors | D2, D3 | Exercise paired boundary cases, including a symptom without discrimination, a discriminating elimination, routine silence and inappropriate review authority. Parse the example records and check method identity. | D3 |
| Continuity · custody maintainer | D1, D3 | Reproduce a deliberate removal, retain its receipt and explanation, detect an unexpected return and reject false completion. Read prior records. | D3 |
| Guided practice · example author | D1, D4 | A learner can predict each observation and check it against a real local process without a network or host account. | D4 |
| Delivery · release maintainer | D1, D5 | Check manifests and handbook, build twice, verify digests and run the packaged tools from extracted archives. | D5 |

## Integration and promotion order

1. **Integrate locally.** Run the offline checks and the relevant workflow
   tests against the same tree. Inspect negative controls and the public diff.
   Keep old failures visible. Record any missing environment or coverage.
2. **Qualify the frozen candidate.** After review and DCO sign-off, freeze
   one commit. Rebuild from it and rerun required hosted checks. The
   [release procedure](../../RELEASING.md) governs exact-commit verification,
   review, publication receipts and rollback. A local check cannot clear
   those gates.
3. **Qualify any new claim about trigger behavior.** The original plan
   called for a fresh suite sweep. The 8.0.0 release limits its claims to
   [Tier 0](../policy/EVIDENCE-POLICY.md) and the stated host observations.
   The sweep remains outstanding. It is required before claiming the suite
   selects methods correctly at this revision. For that claim, the
   evaluation owner preregisters fresh
   subjects, instrument hashes and unexposed cases before dispatch, following
   the [dispatch contract](../policy/LIVE-EPOCH-DISPATCH-CONTRACT.md).
   Prioritize E6, E11 and changed trigger surfaces, then cover the suite
   (Tier 2). Account separately for the 21 trigger batteries across all
   17 skills, UAT routing, Triage verdicts and the four specialized
   exercises in the [inventory](../../plugins/epistemic-skills/evals/REPLAY.md).
   Do not treat the 45 new public cases as unseen. Keep the original and
   corrected readings. E2 and E3 only
   measure conformance to battery-defined contracts. Keep
   [E14](../../plugins/epistemic-skills/skills/gauntlet/evals/arbitrator-certification/README.md)
   for historical diagnosis only. A future panel comparison needs a
   preregistered test of consequences that can reject the simpler rules
   described in the assessment. Keep E16 pending until
   the original protocol and independent model family are available.
4. **Decide promotion.** The release owner reviews exact results, known
   limits and migration instructions. Stop publication on an unresolved
   blocking finding, a missing required check, or a commit mismatch. On
   approval verify tag, assets, installed discovery, and handbook against
   the same revision. Roll back an installation by restoring its prior
   bundle and compatible mission data. Never move an existing release tag.

## Next decisions

- **Perspective** depends on D3. The owner can retain or relax the disputed
  finding after reviewing the memo. A separate case with decisive evidence
  can test the boundary now. The old result stays unchanged either way.
- **Field benefit** depends on measured headroom and a decision that would
  change with the result. Before funding a comparison, specify cost, arms,
  blind scoring, stopping conditions and what counts as an inconclusive
  result. The E15 triage null and partial blinding remain part of the record.
  Do not infer benefit from deterministic passes.
- **Cross-platform release** depends on the exact commit. Recheck the
  [known filesystem issue](https://github.com/ZMS-Labs/epistemic-skills/issues/162)
  on a matching host and publish the measured boundary.
