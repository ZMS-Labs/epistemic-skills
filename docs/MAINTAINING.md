# Maintaining Epistemic Skills

A useful change should have an obvious home and a check that can catch the
mistake it is meant to prevent. This guide connects those two things. For
sign-offs and pull requests, start with [Contributing](../CONTRIBUTING.md).

## Review the shape of the suite

Start with the outcome someone can check. What costly mistake would escape
ordinary work? What useful work might the proposed intervention interrupt?
Compare the current method, ordinary work and the closest cheaper alternative
on the same terms. Include the costs of discovery, questions, repeated
observations, interrupted work, migration and recovery.

Ask these questions for each substantive change and its neighbors. Revisit
the whole suite when planning a release or when new results challenge the
design. Reuse sound prior answers where the premises still hold.

| Choice | What would justify it? |
| --- | --- |
| Add | A recurring unowned decision changes what the agent should do. Show why a clearer example, mode, check or existing tool falls short. |
| Prune or retire | An instruction, artifact or method adds effort without protecting a distinct outcome. Try omitting it. Check rare high-cost failures before generalizing from quiet runs. |
| Combine | Two methods require the same observation and return the same decision under the same authority. If only the observation overlaps, share it and keep the decisions separate. |
| Rearrange | A useful check comes too late, repeats a settled decision or strands the original task. Move it to the earliest point where its result can change the action. |
| Split or rebuild | One name hides different decisions or the procedure rewards a misleading proxy. Reconstruct from the requested outcome, the observation that could refute it and the next authorized action. Compare against repairing just the trigger or test. |
| Retain | Name the protection lost by the strongest alternative and what evidence would make that alternative preferable. Retention is revisable. |

**Try to disprove the choice.** Pair a task that needs intervention with a
near neighbor that should finish normally. For overlaps, try either method
alone, both, and neither. Change one fact such as permission, the consumer,
an observation or its age. Check for misplaced confidence, missed corrections,
unnecessary holds, duplicate work, lost handoffs and incomplete tasks. If the
only difference is a label, inspect the test before changing the method.
An unresolved material harm remains visible even when average cost falls.

Use the existing issue, plan or change description for the decision, evidence,
main downside and reversal condition. Keep historical trials, names needed
for replay and a migration path for affected users. Follow the
[evidence policy](policy/EVIDENCE-POLICY.md) before collecting new observations.
The [8.0 review](audits/v8-skill-assessment.md) and
[comparison design](evidence-program/V8-VALIDATION-DESIGN.md) show how.

## The source map

```mermaid
flowchart LR
    A[Canonical skills and metadata] --> B[Checked inventory and routing]
    A --> C[Host adapters and generated bundles]
    D[Current handbook pages] --> E[Reviewed wiki publication]
    A -. described by .-> D
    F[Tagged source and exact-run evidence] --> G[Immutable release record]
```

| Surface | Maintainer responsibility |
| --- | --- |
| `plugins/epistemic-skills/skills/` | Author method instructions, descriptions, examples, and per-skill metadata here. This is the canonical skill source. |
| `plugins/epistemic-skills/contracts/` | Keep schemas, validators, accepted examples, and rejection cases consistent. A schema change can affect existing consumers. |
| Host manifests, hooks, and `packaging/openai/` | Adapt delivery to a host without creating another implementation of a method. Verify that host's actual behavior before claiming support. |
| `docs/handbook/pages/` | Author current user guidance. Review it with source changes, then publish the committed pages to the separate wiki repository. |
| `docs/wiki-updates/v*/` and `docs/release/` | Preserve dated snapshots and evidence. A historical failure remains a failure even after a later fix passes. |

The generated event map, map schema, routing guide, and marked inventory blocks
come from canonical skill metadata. Use
[`sync_skill_surfaces.py`](../.github/scripts/sync_skill_surfaces.py) to regenerate
them and inspect its diff. The script checks additional manually maintained
surfaces too. It reports remaining mismatches after `--write`.
For Kimi, edit the [package manifest](../plugins/epistemic-skills/.kimi-plugin/plugin.json)
and run `--write` to regenerate the [repository manifest](../.kimi-plugin/plugin.json).
The two roots need different relative paths to the same installed skills,
roles and hook. Inspect the generated diff and check [both local layouts](INSTALLATION.md#kimi-code)
after changing these paths. Update the marketplace tag for each release.
OpenAI ZIPs are build output. Change their sources and rebuild rather than
editing an archive.

## Change map

Run commands from the repository root. The main Python workflows use Python
3.12. The table gives a focused starting point; the applicable workflow remains
the full check list for a pull request or release.

| If you change… | Edit or inspect… | Check the result with… |
| --- | --- | --- |
| An explanation, example, or navigation link | Current handbook pages and the corresponding README section | `python docs/handbook/stage_wiki.py --check`, then `git diff --check`; inspect the rendered page too |
| A method's evidence | Run the focused check, then the whole suite after cross-method changes. Preserve original responses, scorer reports and corrections. | `python plugins/epistemic-skills/evidence.py --skill triage` for Triage or omit `--skill triage` for the whole suite. Add `--json` for a machine-readable result. See [Testing and Evaluations](handbook/pages/Testing-and-Evaluations.md). |
| A method's trigger or instructions | Its canonical `SKILL.md`, references, and nearest `evals/` or `tests/` | The nearby test runner listed in `epistemic-flexibility.yml`; `python .github/scripts/check_description_budget.py` for description changes |
| Skill membership or event metadata | Canonical skill directories and frontmatter | `python .github/scripts/sync_skill_surfaces.py --write`, inspect the generated diff, then `--check`; run `check_skill_inventory.py` and `check_no_phantom_skills.py` from `.github/scripts/` |
| A machine-readable contract | The contract's schema, validator, examples, and tests | Its adjacent test runner and applicable contract workflow; `python .github/scripts/check_json_artifacts.py` checks JSON parsing, not contract semantics |
| A host adapter or hook | The relevant manifest or hook and its existing tests | Its focused tests plus an observed load or invocation in that host before widening a compatibility claim |
| OpenAI packaging | `packaging/openai/`, canonical package, or bundle builder | The three commands in the [packaging guide](CHATGPT-AND-OPENAI-PACKAGING.md#maintainer-checks) |
| Skill usage examples | Keep the [usage condition and private destination](../.github/scripts/check_skill_run_ledger.py) before the example in each substantive skill. The guide `epistemic` has no ledger. | Run `python .github/scripts/check_skill_run_ledger.py --self-test` and again without `--self-test`. Review [collection scope](../plugins/epistemic-skills/reference/skill-run-ledger.md) separately. |
| Wiki staging or its verification | `docs/handbook/stage_wiki.py` and nearby tests | `python docs/handbook/test_stage_wiki.py` and `python docs/handbook/stage_wiki.py --check` |
| A workflow or verification script | The workflow, script, and its existing self-tests | Run the affected checks and review [CI coverage](actions-tier.md); preserve negative controls that demonstrate rejection |

Before sharing public documentation or examples, run
`python .github/scripts/check_public_content.py`. It catches configured personal
identifier and private-environment patterns; review the actual prose as well.
Synthetic examples should say they are illustrative and use public-safe values.

## Match the evidence to the claim

| Evidence you have | Claim it can support |
| --- | --- |
| A parser, fixture, or unit test passed | The tested rule behaved as expected on those inputs. |
| A host listed the installed skill | Discovery worked for that host, version, and installation. |
| An observed task applied the method | The method was used in that task; record the outcome and limits. |
| An exact-commit hosted check passed | That job checked that revision under its recorded environment. |
| The published tag, assets, wiki, and receipt agree | Those published surfaces correspond to the recorded source. |

One row does not establish the next. For example, valid hook JSON does not prove
that a host delivered it to the model. The [v7 coverage record](release/v7-host-coverage.md)
shows how to describe partial verification without implying more than was observed.
For an ordinary typo correction, a rendered review and link check are sufficient;
new model trials are not a routine documentation requirement.

## Local checks and published support

The [local review instructions](INSTALLATION.md#try-the-800-source-without-installing-it)
exercise the checkout. For [8.0.0](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v8.0.0), compare the annotated tag,
[release notes](release/RELEASE-8.0.0.md) and
[publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/publication-receipt.json).
Preserve earlier versions and their evidence when publishing corrections.

The offline handbook check reads the working manifest, skill directories and
page sources together. Link each method page to its canonical file in the
checkout, for example `../../../plugins/epistemic-skills/skills/health/SKILL.md`.
Staging pins those links, the installation guide and release notes to the
release tag. The live publisher verifies the annotated tag, published release,
public documentation commit and tagged files before it stages pages.

## Publish handbook improvements

The wiki is a separate Git repository. A merged source change does not update it
automatically, and a wiki web edit does not update the reviewed source pages.

1. Edit `docs/handbook/pages/` and check the source with
   `python docs/handbook/stage_wiki.py --check`. Review the source PR normally.
2. After the documentation commit is on `origin/main`, prepare a clean clone of
   the correct wiki repository. Keep any pre-existing local wiki edits intact.
3. Use `python docs/handbook/stage_wiki.py --help` for the staging command.
   Supply `--wiki`, the full committed documentation SHA in `--docs-ref`, and
   the published release's exact source SHA in `--expected-release-sha`.
   `--apply` stages pages from those committed sources. It never commits or
   pushes them.
4. Review the staged wiki diff, commit it with a sign-off, and push. Run the
   `wiki-contract` live check and inspect the published pages before claiming
   publication is complete.

Documentation publication can clarify an existing release without moving its
tag or replacing its assets. A new package release follows
[RELEASING.md](../RELEASING.md), with its separate exact-candidate gates.

## Recover without losing the evidence

- **Generated content drifted:** inspect the canonical metadata first, regenerate
  the affected surfaces, and review the diff. Do not patch a generated copy to
  hide an upstream error.
- **A local check skipped work:** read the named skip and state the uncovered
  boundary. The [local CI guide](CI-LOCAL-FALLBACK.md) explains why exit zero can
  coexist with skipped checks.
- **The wiki differs from source:** preserve any edits, compare them with the
  committed handbook, and stage from the intended source revision. Do not use an
  unreviewed web edit as the new source of truth.
- **A released claim needs correction:** add a clearly dated correction or new
  evidence linked to the affected record. Preserve old outcomes; follow the
  release policy for changes to package contents or published assets.

For the v7.3 publication, the
[public receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.3.0/publication-receipt.json)
binds the source, checks, assets and publication state. Earlier records include the v7.2
[public receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.2.0/publication-receipt.json)
and the v7.1.0
[receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.1.0/publication-receipt.json). The earlier v7
[requirement packet](release/v7-evidence.md) remains a pre-publication record.

## Visual documentation quality

For new or changed visual headings, Mermaid diagrams, flowcharts, sequences, screenshots and charts, follow the [ZMS Labs documentation standard](https://github.com/ZMS-Labs/.github/blob/main/docs/documentation-standard.md#use-visuals-to-explain). Verify labels, arrows, grouping, order and status against authoritative source; distinguish concepts, plans, implementation and observed evidence. Preserve authentic captures and product-local visual identity. Inspect the intended rendering at desktop and narrow widths, supported light/dark themes, readable labels and a useful text equivalent. Keep exact diagrams editable; generated artwork must remain clearly illustrative. Record the source scope, actual semantic/render checks and remaining limits. Use one bounded review and affected rechecks; no independent-model gate is required, and adoption does not certify historical visuals.
