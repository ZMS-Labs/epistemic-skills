<picture>
  <source media="(max-width: 600px)" srcset="docs/assets/epistemic-cover-mobile.svg">
  <img src="docs/assets/epistemic-cover.svg" alt="Epistemic Skills. Check the cause before naming it. Confirm the change before calling it done." width="1280">
</picture>

# Epistemic Skills

<!-- ZMS-ESTATE:BEGIN -->

Status: In development.

<!-- ZMS-ESTATE:END -->

Epistemic Skills is a set of written methods for AI agents, the AI tools that
carry out a multi-step task on their own. The methods help an agent investigate
a failure, compare options and check whether a change worked. *Epistemic* means
concerned with what we know and how we know it.

I'm [Zach Stern](https://github.com/SternOne). I don't want an agent guessing
when the answer can be looked up, or patching a symptom without finding the
cause. AI tools write the code. I decide what each project is for and check what
comes back. A Codex agent built version 7 and reviewed it at my direction, so
that review was not independent.

Each method defines when it helps, what useful result it returns, and when to stop.
Field benefit remains unproven. A comparison of versions 6 and 7 produced no
usable pairs of runs, and an earlier exploratory experiment of 72 trials across
four groups found no measurable difference between them. [Evidence and limits](#trust-evidence-and-known-limits)
links the receipts, and the [case study](https://sternone.net/case-studies/epistemic-skills/)
shows one recorded use.

**[Start here](#five-minute-start)** · **[Explore the methods](#choose-by-task)** · **[Read the handbook](https://github.com/ZMS-Labs/epistemic-skills/wiki)** · **[Understand the design](docs/handbook/pages/Design-Rationale.md)** · **[Contribute](CONTRIBUTING.md)**

[![Release](https://img.shields.io/github/v/release/ZMS-Labs/epistemic-skills?display_name=tag)](https://github.com/ZMS-Labs/epistemic-skills/releases/latest)
[![Checks](https://github.com/ZMS-Labs/epistemic-skills/actions/workflows/epistemic-flexibility.yml/badge.svg)](https://github.com/ZMS-Labs/epistemic-skills/actions/workflows/epistemic-flexibility.yml)
[![License](https://img.shields.io/github/license/ZMS-Labs/epistemic-skills)](LICENSE)

**Version 8.0.0.** The package contains **seventeen** skills: the `epistemic`
usage guide and **sixteen** disciplines. You can now try a repair against a
running program and replay earlier answers with the current scoring rules.
See the [release notes and migration guide](docs/release/RELEASE-8.0.0.md)
and [release plan](docs/release/PLAN-8.0.0.md). The
[suite review](docs/audits/v8-skill-assessment.md) explains what was
cut, which methods might work better together and how to test that.
[Download 8.0.0](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v8.0.0) or
[verify the release](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/publication-receipt.json).

*Discipline* is this project's word for one of the methods.

## Routine work first

Fixing a typo does not need a review panel. A local, reversible, directly
checkable change can finish with an ordinary targeted check. Use a substantive
method when the task exposes a question that the ordinary check cannot settle.

**Know when to stop.** Before an optional review, ask what answer would
change the next action or what you can honestly report. For a local export
repair, reopen the file and compare the requested rows. If one is missing,
fix the problem. Once the agreed checks pass, hand back the file. A separate
decision about publishing can wait for permission.

| A familiar failure | The question a method brings into focus |
|---|---|
| An explanation sounds plausible, but the bug keeps returning. | What observation distinguishes this cause from the alternatives? |
| The configuration changed, but the application behaves the same. | Which file does the program actually load? |
| A design review produces agreement without testing assumptions. | What would change the decision, and who examined that possibility? |
| Work resumes with a confident but stale summary. | Which remembered facts still hold, and what evidence supports them? |
| Process consumes more effort than the task. | What is the smallest check that could change the next action? |

## See it in use

### Try a repair in a local copy

From a checkout of v8.0.0, use Python 3.12. No account or network is
needed. Judge whether each edit took effect, see which setting
a new process reads, then find out why the change disappears on restart.

```bash
python plugins/epistemic-skills/examples/landing/demo.py --practice
```

The [exercise](plugins/epistemic-skills/examples/landing/README.md)
uses temporary files. Omit `--practice` to watch the whole sequence.
Try `--compare` to see four shops return the same number of items after
restart. Which kept the setting, and which filled the right order?

### Check the evidence behind a method

```bash
python plugins/epistemic-skills/evidence.py --skill triage
```

An earlier Triage trial scored 4 of 12. After corrections to the test,
the same answers scored 9 of 12. The checker shows both readings. Remove
`--skill triage` to check the suite or add `--json` for a report.
[How to read the results](plugins/epistemic-skills/evals/REPLAY.md)
explains which checks use saved answers and which use synthetic examples.

### Illustrative scenario: a service still uses an old setting after a change

This example explains the method; it is not a recorded performance result.

> The request: "Fix the setting and verify that the service is using it."

| Moment | Useful work |
|---|---|
| Investigate | Triage compares the file you edited with the file the running service actually loads. In this example it uses the systematic-debugging method from [Superpowers](https://github.com/obra/superpowers), an open-source skills library. A startup log shows the service reading a different configuration file. |
| Repair | The agent fixes the cause it found, within what the original request allowed. When the request was to fix the problem, finding the cause doesn't end the job. |
| Verify | Did It Land checks how the service behaves after a reload. If the request also asked for the setting to survive a restart, it checks that separately. |
| Explain | "I used Triage to find the configuration the service loads and Did It Land to confirm the change took effect. The service now reports the expected value after a restart." |

Did It Land tells the agent to report only what it observed. If it can't reach
the running service, it should say so and leave the result unconfirmed.

The handbook has [three worked examples](docs/handbook/pages/Workflow-Recipes.md).

### One recorded use

The [ZMS Labs showcase case study](https://sternone.net/case-studies/epistemic-skills/#walkthrough)
describes a Did It Land check during publication on 19 September 2026.
The Codex agent found that 14 of 28 file fingerprints differed because
the working copy and Git used different line endings. After the fix,
all 28 files fetched from the site matched their committed SHA-256 hashes.
This single task cannot establish how often the method helps. The
[showcase project retired its public replay](https://github.com/ZMS-Labs/showcase/pull/104).

## Five-minute start

1. Install one copy for your host, meaning the AI tool the skills run in, such as Claude Code or Codex. Use the [installation guide](docs/INSTALLATION.md), and don't install the skills twice, once through the tool's own plugin system and again as a generic skills install.
2. Reload the tool or start a new task. Check the names and source paths you chose. For a complete install, verify the tag's full skill count (17 for 8.0).
3. Open the method you need directly, or load `epistemic` for help choosing one. If you installed only skill folders, check [which files the method needs](docs/INSTALLATION.md#generic-harness).
4. Give it a real task. Say what outcome you want, give it the context it needs, and keep the control over scope and permissions you would normally keep.

For a tool without its own plugin system, install the skill folders
from the version tag. Some methods also need [shared package files](docs/INSTALLATION.md#generic-harness).

```bash
npx skills add https://github.com/ZMS-Labs/epistemic-skills/tree/v8.0.0/plugins/epistemic-skills/skills
```

Try this with Triage alone. The CSV has no header.

> Use Triage to explain why my line counter reports three and the importer
> reports two. Show how to tell whether a record went missing. Leave the
> export unchanged.

```csv
1,"north
wing"
2,"south"
```

A CSV reader should find two records. Check that the first field after
the ID contains the whole two-line value. Counting rows alone could
miss a damaged value.

How you call a skill differs from tool to tool, so use the mechanism your tool
provides. The [start guide](docs/handbook/pages/Start-Here.md) covers loading a
method by name, how the agent says it used one, and what to do when your tool
lacks a feature.

## Using Epistemic Skills

The `epistemic` usage guide asks an agent to do five things: find the method
that fits, load it, apply it, say briefly that it did, and carry on with the
task. The agent doing the task stays in charge of it.

Triage uses Superpowers' systematic-debugging method when it is installed and
fits the problem, and its own procedure otherwise. You don't need Superpowers
to install or use this package.

Metacognate checks the agent's own reasoning. For a migration, a recent
restore test may already answer how long rollback takes. If a concern
remains, Perspective can examine it from one or several angles and return
a finding. Use Gauntlet when a consequential choice needs a judgment across
competing reviews, such as weighing downtime against the risk of losing orders.

The [glossary](docs/handbook/pages/Glossary.md) explains the project's other terms.

## Choose by task

The groups below help you find a method. They aren't steps to run in order, and
one task can use more than one method.

<picture>
  <source media="(max-width: 600px)" srcset="docs/assets/method-map-mobile.svg">
  <img src="docs/assets/method-map.svg" alt="Method map in four groups. Frame the question: Metacognate, Recon, Resolve, Open Questions. Examine a decision: Perspective, Gauntlet. Verify an outcome: Health, Triage, Did It Land, Watch, Evidence-Locked UAT. Carry work forward: Write Goal, Decision Ledger, Manifest, Outsource, Context Audit. Epistemic is the shared usage guide." width="1280">
</picture>

### Seventeen-skill catalog

| When you need to… | Method, and what you should get |
|---|---|
| Learn how to use the set | [Epistemic](plugins/epistemic-skills/skills/epistemic/SKILL.md): the right method used, a short note that it was used, and the task carried on |
| Check the reasoning or approach | [Metacognate](plugins/epistemic-skills/skills/metacognate/SKILL.md): a correction or confirmation backed by evidence, or an uncertainty that matters |
| Map unfamiliar or contradictory territory | [Recon](plugins/epistemic-skills/skills/recon/SKILL.md): a clearer request, a map of the decisions ahead, or an assessment of an outside project |
| Settle a question with evidence | [Resolve](plugins/epistemic-skills/skills/resolve/SKILL.md): a worked derivation, a review of published research, or a small, limited test |
| Settle decisions that need the user's judgment | [Open Questions](plugins/epistemic-skills/skills/open-questions/SKILL.md): each question answered, or set aside on purpose |
| Look at one concern or blind spot | [Perspective](plugins/epistemic-skills/skills/perspective/SKILL.md): an insight, an improvement, a finding, or a stated uncertainty |
| Put an important proposal through several reviews | [Gauntlet](plugins/epistemic-skills/skills/gauntlet/SKILL.md): a reasoned verdict with the findings, the disagreements and the limits |
| Find out what state a running system is in | [Health](plugins/epistemic-skills/skills/health/SKILL.md): the observed status, including what couldn't be checked |
| Find the cause of a failure | [Triage](plugins/epistemic-skills/skills/triage/SKILL.md): evidence for the cause, then the fix and its check when the request already allowed them |
| Confirm a change took effect where it is used | [Did It Land](plugins/epistemic-skills/skills/did-it-land/SKILL.md): the effect as observed, and a note on whether it lasts through a reload or restart |
| Arrange for something to be watched between sessions | [Watch](plugins/epistemic-skills/skills/watch/SKILL.md): a tested outside monitor and its alert; the skill itself does not stay awake |
| Decide whether a user-facing result is acceptable | [Evidence-Locked UAT](plugins/epistemic-skills/skills/evidence-locked-uat/SKILL.md) (user acceptance testing): what you expect to see, what would show it failed, the evidence, and an accept or reject verdict |
| Write down or start a lasting goal | [Write Goal](plugins/epistemic-skills/skills/write-goal/SKILL.md): a definition of done, fitted to your tool and to what you asked for |
| Record a decision, or recheck old notes when picking work back up | [Decision Ledger](plugins/epistemic-skills/skills/decision-ledger/SKILL.md): a record you already have that covers it, or the smallest new record that is missing |
| Run a long job with a formal record of who authorized it and what it may touch | [Manifest](plugins/epistemic-skills/skills/manifest/SKILL.md): the job's state kept in that record, which the project calls custody, under rules you opt into |
| Hand work to someone or something outside this session | [Outsource](plugins/epistemic-skills/skills/outsource/SKILL.md): a handoff the recipient can read on its own, a checked result when delegated work comes back, or a completed handover when ownership itself moves — acceptance on record and the giver divested |
| Sort out conflicting or overloaded instructions | [Context Audit](plugins/epistemic-skills/skills/context-audit/SKILL.md): a diagnosis of the instructions and proposed changes with a clear scope |

These summaries help you choose. Each method's `SKILL.md` is its canonical text,
meaning the one agreed version: it sets when the method applies, its limits and
its steps. On `main`, the links above follow ongoing development.
Use the [v8.0.0 catalog](https://github.com/ZMS-Labs/epistemic-skills/tree/v8.0.0/plugins/epistemic-skills/skills)
to read the versioned instructions. The [handbook catalog](docs/handbook/pages/Skill-Catalog.md)
adds examples and comparisons for each method.

## Why the design looks this way

| Design choice | Reason | Tradeoff |
|---|---|---|
| One source for every method | Every tool's package is built from the same method files. | Each package still has to be checked against that source. |
| Each method says when to start and when to stop | Effort goes where it can change what happens next. | An agent still has to notice the moment and act on it. |
| Single-angle review and multi-review are two methods | The size of the review can match the question. | You need clear guidance on which one fits. |
| The agent says briefly which method it used | You can see what each method contributed. | Naming a method proves nothing on its own. |
| Repeatable automated tests, with their limits stated | Test what a machine can check without overstating how agents behave. | Important questions still need observed use or someone's judgment. |
| Reuse the decisions and records you already have | Keep continuity without copying records that already do the job, such as decision records (ADRs) and task notes. | Someone has to judge whether an old record is still good enough and current. |

The [design rationale](docs/handbook/pages/Design-Rationale.md) explains each
choice in more depth.

## Installation and compatibility

The methods use the [Agent Skills format](https://agentskills.io/specification).
The repository has packages for Claude Code, Codex, Cursor, Gemini CLI,
Antigravity, Kimi and ZCode, a generic install for other tools that read Agent
Skills, and fixed bundles to upload to ChatGPT and OpenAI.

Pick your tool in the [installation guide](docs/INSTALLATION.md). Install from a
release tag, which never changes, keep any customizations you have made, reload,
and check which copy the tool actually loaded.

The tools were not all checked to the same depth. For v7, the
[host coverage report](docs/release/v7-host-coverage.md) records:

| Tool | How far it was checked for v7 |
|---|---|
| Codex CLI | A live test saw it find all 17 skills. Whether the model then used them was not tested. |
| Codex desktop app | It showed an older installed copy, not v7. It offered tools for setting goals, but no goal was tested. |
| Claude Code | Source files and simulated tests only; no live model run. |
| Cursor, Antigravity and Kimi | Installed version observed; delivery of the methods to the model not tested. |
| Gemini CLI | Installed version and extension settings observed; delivery to the model not tested. |
| Cursor CLI | Not found on the test machine; covered only by the tests of Manifest's add-on scripts. |
| ZCode | Not available when the check ran. |
| ChatGPT and OpenAI bundles | Packaging only. |
| Other Agent Skills tools (generic install) | A fallback install path; not tested. |

## Architecture and source policy

```text
plugins/epistemic-skills/
├── skills/<name>/SKILL.md    canonical skill cores (seventeen)
├── reference/               shared methods and lens library
├── agents/                  Gauntlet role definitions
└── contracts/               schemas, validators, and runtime mechanics

docs/handbook/pages/         current explanatory handbook
docs/wiki-updates/           historical release handbook snapshots
docs/release/                versioned evidence and release records
packaging/                  generated host bundles
.github/                    checks and publication workflows
```

A release is defined by its tag, which never changes. The README and handbook on
the main branch explain the current state and can change after a release, and so
can the skill files: main can hold skill changes that no release contains yet.

For contributors, the [maintainer guide](docs/MAINTAINING.md) says where to make
each kind of change, which files are generated from it, and which checks to run.

## Trust, evidence, and known limits

| Claim | Evidence and boundary |
|---|---|
| 8.0 changes the instructions | Every earlier epoch predates the current trigger surface of its revised skill. The [Tier 0 offline checks](plugins/epistemic-skills/evals/REPLAY.md) test the instruments. They supply no fresh agent trials. |
| Verify v8.0.0 | Match the [exact checks](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/exact-gates.json), [designated review](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/designated-review.json) and [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/publication-receipt.json) to the same source commit. |
| Previous release, v7.3.0 | The [release and verification assets](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v7.3.0) include the published bundles, checksums and receipts. |
| v7.2.0 was published from the exact reviewed commit | The [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.2.0/publication-receipt.json) binds the annotated tag, Release, assets, restored tag rule, and rejection probe to the candidate. |
| Required checks passed on the v7.2.0 candidate | The [hosted gate receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.2.0/exact-gates.json) lists exact-commit workflows and CodeQL; the dispatch-only macOS custody diagnostic failed the known issue #162 assertions and is disclosed. |
| The designated Codex reviewer approved v7.2.0 | The [review receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.2.0/designated-review.json) records GO from the agent that prepared the release in the same task context; it was neither independent nor blind. The new coverage-map fixtures do not prove live agent behavior. |
| v7.1.0 was published from the exact commit that was checked | The [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.1.0/publication-receipt.json) records the merge commit, the dispatched exact-commit runs, the tag control with disarmed-and-restored protection, and the seeded-probe rejections. |
| Required checks passed on the v7.1.0 release candidate | The [hosted gate receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.1.0/exact-gates.json) records the dispatched gate workflows, CodeQL, and the required Ubuntu custody job passing on that commit; the macOS custody diagnostic failed the two known case-insensitive assertions and is disclosed there, not gating. |
| The ZCode agent that built v7.1.0 also reviewed and approved it | I designated it as the reviewer ([review receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.1.0/designated-review.json)). It reviewed from the same context it built the release in, so the review was neither independent nor blind. |
| v7 was published from the exact commit that was checked | The [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.0.0/publication-receipt.json) records that commit, the required checks, the tag, the release files and the handbook version. |
| Required checks passed on the v7.0.0 release candidate | The [hosted gate receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.0.0/exact-gates.json) records 10 required jobs and 155 steps passing on that commit: automated tests, security scans, packaging checks and CodeQL, GitHub's code scanner. |
| The Codex agent that built v7 also reviewed and approved it | I designated it as the reviewer ([review receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.0.0/designated-review.json)). It reviewed from the same context it built the release in, so the review was neither independent nor blind. |
| Host support has observed limits | The [coverage report](docs/release/v7-host-coverage.md) records how far each tool was checked; see the table under [Installation and compatibility](#installation-and-compatibility). |
| Comparative superiority is unproved | The [v6 to v7 comparison](plugins/epistemic-skills/evals/epistemic-flexibility/behavioral/results/2026-09-18-v7/RESULTS.md) stopped after its first run because the test environment loaded outside skills and blocked some commands, so there are no matched v6 and v7 runs to compare. An earlier exploratory experiment ran 72 blinded trials across four groups, with its main prediction registered in advance, and [found no measurable difference between the groups](plugins/epistemic-skills/evals/epistemic-flexibility/behavioral/results/2026-08-04-four-arm/RESULTS.md). The 2026-10-24 paired hard trials (rows below) are authored-scenario simulations, not field comparisons. |
| The eight untested methods now have live epochs, failures included | The [2026-10-24 evidence program](docs/evidence-program/WAVE2-REPORT-2026-10-24.md) (preregistered, independently method-reviewed) shipped trigger-and-scope batteries for Epistemic, Metacognate, Perspective, Did It Land, Health, Triage, Watch and Manifest and ran live epochs. PASS: epistemic 13/13, triage trigger 13/13, watch 13/13, manifest 13/13, did-it-land trigger 13/13, and a first live evidence-locked-uat epoch 4/4 — that battery's record states its prior results were canned example responses, never agent behaviour. FAIL, as scored: metacognate 11/13, perspective 12/13, health 10/13, triage behaviour-oracle 4/12, context-audit second epoch 11/14, outsource second epoch 11/14 on the baseline-comparable line, and the open-questions second epoch, which produced no verdicts because the shipped scorer crashed on one mistyped response field; the FAIL is its recorded result and the baseline stays its latest scored epoch. |
| Metacognate and Perspective scores are conformance readings only | The program's methodological review binds their reporting: the metacognate (11/13) and perspective (12/13) results state conformance to a battery-defined contract, and nothing stronger is claimed for either method anywhere. Dropping that qualifier would return their evidence grade to NONE. |
| Gauntlet arbitration has historical diagnostics only | [E14](plugins/epistemic-skills/skills/gauntlet/evals/arbitrator-certification/README.md) credited 8/10 control catches by majority against 10/10 in August. The frozen interpretation narrowed the claim to verdict matching (7/10 versus 8/10). Models differed. A rule ignoring dossier content also matched 8/10. The AC-05 control explanations explicitly questioned the mocked test. The original scores stand. No new reviewer qualifies on this test. |
| One paired trial supports a narrow value claim; the other is a recorded null | In partially blinded paired hard trials on authored scenarios (E15 — blinding was partial: arm information leaked through the response texts, per the [dated correction](docs/evidence-program/e15-2026-10-24/CORRECTION-2026-10-25.md), recorded in CORRECTIONS §C15), did-it-land's skill arm led on 6/6 scenarios — supported under the pre-registered reading. Triage's arm led on 1/6 — a recorded null: both arms sat at the rubric ceiling on four scenarios, so no skill-attributable lead was measured there. Both results are simulation on authored corpora, not field outcomes. |
| Wave 2 ran on one model family; cross-model replication is pending | The preregistration named the claude-fable-5 family, but every Wave 2 subject, control arbitrator, and scorer ran as an isolated subagent of one coordinating runtime (Muse Wonder). Comparisons against the 2026-08-04 baselines are therefore descriptive, not cross-model replications. E16, the cross-model replication epoch, is PENDING: no second model family is genuinely available in this harness, and the epoch is recorded pending with that reason rather than simulated. |

One known problem is still open ([issue #162](https://github.com/ZMS-Labs/epistemic-skills/issues/162)).
On a Mac, or any other non-Windows system where file names ignore upper and
lower case, Manifest can treat `Secrets/` and `secrets/` as two different
places while the system treats them as one. A job told to stay out of one
spelling can then change the same files through the other without Manifest
noticing. Don't rely on Manifest's keep-out rules or its file-name distinctions
there. The failing test is kept in the release evidence.

Earlier failures and null results stay available in the
[evidence guide](docs/handbook/pages/Testing-and-Evaluations.md).

## Developing and contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the
[maintainer guide](docs/MAINTAINING.md). Change the canonical source, run the
checks that fit what you are claiming, keep historical evidence, and keep private
local output out of the public tree. Each commit needs a DCO (Developer
Certificate of Origin) sign-off: a `Signed-off-by` line that matches the
commit's author, added with `git commit --signoff`.

```bash
# Discover and verify canonical skill metadata
python .github/scripts/sync_skill_surfaces.py --check

# Check the current handbook and public documentation
python docs/handbook/stage_wiki.py --check
python .github/scripts/check_public_content.py
```

These are the first checks to run, not the full release gate. The
[automated check coverage](docs/actions-tier.md) and [RELEASING.md](RELEASING.md)
describe the rest.

## Explore further

- Using it: [Worked examples](docs/handbook/pages/Workflow-Recipes.md) · [Skill catalog](docs/handbook/pages/Skill-Catalog.md) · [Troubleshooting](docs/handbook/pages/FAQ-and-Troubleshooting.md)
- Understanding it: [How the pieces fit](docs/handbook/pages/How-the-Pieces-Fit.md) · [Design rationale](docs/handbook/pages/Design-Rationale.md) · [Glossary](docs/handbook/pages/Glossary.md)
- Maintaining it: [Maintainer guide](docs/MAINTAINING.md) · [Documentation map](docs/README.md) · [Testing and evidence](docs/handbook/pages/Testing-and-Evaluations.md)

## License and support

[GPL-3.0-or-later](LICENSE). Bundled documentation typography retains its
[SIL Open Font License](docs/assets/fonts/OFL.txt).

[Releases](https://github.com/ZMS-Labs/epistemic-skills/releases) · [Issues and questions](https://github.com/ZMS-Labs/epistemic-skills/issues) · [Handbook](https://github.com/ZMS-Labs/epistemic-skills/wiki)
