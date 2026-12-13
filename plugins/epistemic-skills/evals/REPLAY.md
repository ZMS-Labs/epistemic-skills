# Checking a skill's evidence

Run these commands from the package directory containing `evidence.py`,
using Python 3.12. With a ChatGPT archive, that directory is
`epistemic-skills/package`. In the plugin it is
`plugins/epistemic-skills`. Use a trusted checkout or verified bundle.
The checker runs the package's Python tests and scorers locally.
It starts each battery test and historical scorer in Python's isolated
mode with UTF-8 and assertions enabled. These direct child interpreters
ignore `PYTHONPATH` and the user site directory. They can still read
and write files and start other programs. Use trusted package code.

```sh
python evidence.py
python evidence.py --skill triage
python evidence.py --json > ../evidence-report.json
```

The checker uses public cases already in the package. It does not call a
model, install a skill, inspect local run ledgers or submit data anywhere.
Keep reports outside the package when building distributable archives.

## Did the answer fail or did the test break?

When using a skill's `score.py` with a balanced example or a custom
`--fixtures` file, read the exit status before counting failures.

| Exit | What to do |
| --- | --- |
| 0 | The answer met the checks in this exercise. Inspect the actual work before relying on a claim. |
| 1 | Keep the failed grade and the original response. Read the reported problem. |
| 2 | No grade. Check the diagnostic, the command and its input files. Keep the broken inputs for diagnosis. |

The 24 balanced response exercises reject duplicate JSON fields in a
reviewer's key, duplicate case IDs and unknown expected decisions.
Use the fields defined by that exercise. Keep annotations outside
the key. For example, a UAT plan for a required target marked
unreachable cannot be the expected answer. A duplicate field in
the **reply** still fails the reply. A file missing from disk gives
no grade.

An unreadable JSON reply retains the exercise's existing convention.
Did It Land, Health, Manifest, Metacognate, Perspective, Resolve's
literature exercise and UAT triage report a failed reply. The others
need a readable file. Preserve the original capture either way. A
captured trial reply that cannot be extracted still counts as a trial
failure. A scoring diagnostic never authorizes a replacement attempt.

These rules describe the individual response commands. The top-level
`evidence.py` command checks whether the expected outcomes reproduce.
It can succeed while reproducing a failure.

## Which checks need another look?

Save the JSON report from a trusted, reviewed copy outside both packages.
From the next copy, supply that file to the checker. Adjust the path to
where you saved it.

```sh
python evidence.py --compare-inputs ../evidence-report.json
python evidence.py --skill evidence-locked-uat --compare-inputs ../evidence-report.json
```

For example, in the [UAT cases](../skills/evidence-locked-uat/evals/trigger-and-scope/fixtures.json)
one person asks whether a heading looks right on a desktop. Another
requests release testing on a phone. Exchange the questions while keeping
the original IDs and expected actions. The examples can still pass. The
comparison identifies the changed `fixtures.json` even though the battery
has no trial. Reread each question against its expected action. Ask
whether the available observation can answer it. Here the desktop
preview cannot establish mobile readability.

With two source trees, start with a file diff. With only the old report,
this comparison shows where to investigate. An added newline also changes
a fingerprint. Identical inputs can still encode an incorrect expectation.
Review the key before retaining a new baseline. Keep the old one too.

## How to read a row

| Column | Question it answers |
| --- | --- |
| Checks | Did the battery's test runner complete and the replay match the reviewed expectation? |
| Original | How did the recorded agent responses score under the rules at the time? |
| Replay | How do those saved answers score using today's fixtures and scorer? |
| Changes since recording commit | Which of `SKILL.md`, `fixtures.json` and `score.py` differ in bytes? Lines below the row identify changed or previously absent guides. |

A **battery** is a set of cases and a way to score them. **Controls only**
means its tests ran but the index has no trial in the supported response
format. Of 27 batteries, 19 replay old answers across 15 skills. Eight
run controls only. Four of those cover Decision Ledger proportionality and
resume, Gauntlet arbitration and formal derivation records. For example, the
[resume checks](../skills/decision-ledger/evals/resume-fixtures/README.md)
separately compare 13 published runs with their expected counts. The
historical aggregate can tolerate one missed escalation. Current checks
also require each mandatory escalation and continuation on the explicitly
requested local wiring. The docs-site case has no configured remote and
cannot establish that no tests ran. Its key is for historical replay only.

The other four add 45 public cases. They ask whether to use
[Decision Ledger](../skills/decision-ledger/evals/trigger-and-scope/README.md),
[Gauntlet](../skills/gauntlet/evals/trigger-and-scope/README.md),
[UAT](../skills/evidence-locked-uat/evals/trigger-and-scope/README.md) or
[Resolve derivation](../skills/resolve/derivation/evals/trigger-and-scope/README.md)
and what decision the facts support. They have no recorded trials.
Across all 17 skills, 21 trigger batteries now have examples of both
use and silence. The same skill can have several modes. Scoring a choice
cannot establish whether an agent acted on it.

Gauntlet also checks the 30 October E14 control trials in their own
format. To inspect them separately, run
`python skills/gauntlet/evals/arbitrator-certification/score.py --replay-e14`.
[Read the interpretation correction](../skills/gauntlet/evals/arbitrator-certification/README.md#correction-to-the-interpretation-of-ac-05)
before interpreting a disposition. These trials remain separate from
the 19 standard replays. The August report has no raw replies here.

`OK` can sit next to `FAIL`. A reproducible failure is evidence worth
keeping. The following three results show why the columns are separate.

| Trial | Original | Replay | What changed |
| --- | --- | --- | --- |
| [Triage oracle](../skills/triage/evals/behaviour-oracle/results/2026-10-24/RESULTS.md) | 4/12 | 9/12 | [Corrections](../skills/triage/evals/behaviour-oracle/results/2026-10-24/rescore/RESULTS.md) removed unsupported expectations that a candidate had been eliminated. |
| [Open Questions](../skills/open-questions/evals/trigger-and-scope/results/2026-10-24/RESULTS.md) | No verdict | 0/10 | A crash prevented scoring. The [repaired scorer](../skills/open-questions/evals/trigger-and-scope/results/2026-10-24/rescore/RESULTS.md) reports individual failures. |
| [Recon brief](../skills/recon/evals/brief-trigger-and-scope/results/2026-08-04-v4-tier1/RESULTS.md) | 12/14 | 14/14 | The [current method](../skills/recon/reference/mode-brief.md) permits any number of material questions. The old test capped them at five. |

No agent answered again. A change in score measures a change in how the
saved answers were judged. In particular, Metacognate and Perspective
measure only conformance to battery-defined contracts. The disputed
Perspective expectation is still present. [Its proposed revision](../skills/perspective/evals/trigger-and-scope/README.md#pinned-expectations)
changes the scenario while retaining the expected label. No result establishes host
discovery, performance in the field or comparative benefit.

## Can a correct score hide a wrong diagnosis?

Try exchanging the two `CAUSE` answers in the archived Triage trigger
trial. Run this from the same package directory. It changes only the
in-memory copy.

```python
from pathlib import Path
from runpy import run_path

root = Path("skills/triage/evals/trigger-and-scope")
scorer = run_path(str(root / "score.py"))

def read(path):
    return scorer["parse_responses"]((root / path).read_text(encoding="utf-8"))

cases = read("fixtures.json")
rows = read("results/2026-10-24/responses.json")
a, b = [row for row in rows if row.get("verdict") == "CAUSE"]
before = scorer["score"](cases, rows)
a["id"], b["id"] = b["id"], a["id"]
after = scorer["score"](cases, rows)
print(before["pass"], before == after)
print(a["id"], a["named_cause"])
```

You should see `True True` and a billing setting offered to explain
search latency. These cases check the verdict and response format.
Both Triage scorers can also check [explicit candidate labels](../skills/triage/evals/trigger-and-scope/README.md#pinned-expectations).
Even with the right label, a writer observed before and after a failure
may have handed off the work in between. Check the observation at the
failed attempt, its scope and the conclusion drawn from it.

## Reproducing a focused review

All 24 batteries with balanced response arrays share the
[response parser](review_rows.py). Keep it under the package's `evals/`
directory when copying a scorer. The four new trigger batteries also
need [selection.py](selection.py) and their test runners need
[test_selection.py](test_selection.py). Run the CLI on the original JSON bytes.
For in-process use, call `parse_responses(text)` before `score`. A normal
JSON decode can discard a conflicting key before the scorer sees it.
Repeated keys anywhere in a response mark that row ambiguous. Valid rows
stay scoreable. This checks the structure of declarations. A well-formed
explanation can still contradict the observations.

### Checking reviewer keys

For Perspective and Metacognate, supply a nonempty array of cases with
unique string `id` values and valid `expected_action` values. Optional
metadata comprises nonblank `scenario`, `trigger` and `clause` text and
a boolean `holdout`. Keep other annotations separate. Active cases may
pin a finding or verdict from the relevant response vocabulary.
Perspective also accepts ordered positive integer lens bounds.
Silent cases have no such fields. Omit optional constraints to leave
them open. Reject duplicate JSON keys before converting to a plain dict.

A malformed reviewer key raises `ValueError` from `score`. The CLI exits
2 without a verdict for an invalid key or unreadable file. Bad replies
exit 1. The package tests check the scenarios, expected labels and
explicit limits in the two shipped inventories. For a separate answer
key, compare it with the approved cases before dispatch. A missing
constraint can look like a deliberate omission. A changed scenario can
leave the score unchanged.

### Which rule applies when a method stays silent?

For current action-based trigger cases, a `no-fire` row contains only
`id` and `action`. Even an empty list, a false flag or an explanation
is extra. The UAT route and Triage verdict exercises ask different
questions. Neither can establish silence on an unsolicited task.

Three entries in the [index](replay-index.json) explicitly set
`legacy_no_fire` for the August 2026 consolidated trials. The checker
passes `--historical-no-fire` to Recon candidate and initiative and to
Resolve probe. The first two accepted explanatory metadata. Probe required
an alternative route. The flag changes only how these records handle
non-use. Those scores cannot establish silence under the current rule.
Outsource also supports the flag for its earlier archive. The indexed
October Outsource run uses the default. The flag is for reproducing older
formats only. Keep it out of new trials and new index entries.

The [CLI tests](test_response_fields.py) change fixture and example
IDs to matching hash prefixes and reverse answer order. They check
that the same positive examples still pass. A separate negative check
adds a rationale to every silent example. Neither check can establish
that a subject saw only approved materials.

### Other dependencies

The Triage batteries also depend on
[their verdict rules](../skills/triage/evals/triage_verdict.py).
Decision Ledger proportionality checks proposed entries with the
[ledger validator](../skills/decision-ledger/reference/validate_examples.py).
Resolve's formal record controls use the [record validator](../skills/resolve/derivation/validate_record.py)
and [module registry](../skills/resolve/derivation/reference/modules).
The JSON report identifies these inputs in `shared_rule_sha256`. Pin
them with the scorer for a prospective run.

Every successful row includes `control_sha256`. This map covers the
current scorer, test runner, public cases, examples and selected test
helpers. Paths are relative to the package. A trailing slash identifies
a group. Recheck the files in that directory when it changes.

- The regular batteries include `fixtures.json` and the JSON files
  directly in `examples/`. [The checker](../evidence.py) lists additional
  cases and tests in `SUPPLEMENTS`. It also tracks the common selection
  tests on four batteries and the shared Triage tests on two.
- Gauntlet arbitration includes its questions, inputs and saved E14
  controls. Formal derivation includes JSON and Markdown under `fixtures/`,
  the record schema and selected external inputs used in its tests.
  Decision Ledger resume includes scenario and ground truth files,
  fixture artifacts and the direct arms' run digests and score outputs.
  The earlier calibration subdirectory is outside that selection.
- A group binds each relative UTF-8 path, a zero byte and the binary
  SHA-256 of its contents, sorted by path components. Python caches
  and `.DS_Store` are excluded. Keep personal material out of the
  packaged fixture and example directories.

The optional comparison checks these controls, the shared rules above
and the instruction and response fingerprints below. It excludes the
checker itself, the index, historical comparisons, trial scores and
other files such as live dispatch scripts. Verify the source and archive
separately. Changing the list of selected inputs also merits review.

### Which instructions changed?

Compare `materials` by battery in two JSON reports. The 21 trigger
batteries, Triage's oracle and UAT triage each report two current inputs.

- `instructions_sha256` maps the core and selected guide paths to
  file digests. Across the suite these cover 36 distinct files. For
  example, a change to Recon's brief guide affects its brief row alone.
  A change to Perspective's shared lens directory appears even though
  the file lives outside the skill. Triage's standalone guide appears
  in both Triage rows. UAT triage concerns routing and uses the core.
- `response_section_sha256` covers the text after the blank line below
  the unique `## Live-epoch response contract` heading in the battery
  README. It includes the final text line's newline and stops before the
  blank line leading into the next level-two heading. This comparison
  is between builds. Older READMEs sometimes include results under that
  heading. The checker makes no historical comparison of those sections.

With a recorded trial, `guides_changed` lists guides that differ from
the same paths at the recording commit. `guides_absent_at_record` means
the path was missing then. Equivalent instructions may have lived
elsewhere. The two lists are omitted for controls without a trial.
The four separate record, arbitration and ledger exercises have null
`materials` and retain their own checks.

These are selected paths for review. They do not enumerate every
possible dependency, authorize access, establish delivery or show what
a subject read. A byte difference leaves the score and trigger policy
unchanged. For a new evaluation, separately preserve the exact words
and files supplied under the approved dispatch procedure.

## Report and exit status

The JSON report (`evidence-replay@1`) contains the scope, index digest,
skill count, `checks_passed` and one entry per battery. A `trial` includes
the record path and reference revision, response source, current file
digests, changed files, failed IDs, failure messages and the comparison
used. Each fixture counts once even if several checks fail. A recorded
crash has null counts for passes and failed IDs. On failure inspect
`error` before interpreting a missing trial.

With `--compare-inputs REPORT`, use a successful report covering the
same batteries. With `--skill`, a full report also works. Older reports
without control fingerprints cannot establish a match. Combined with
`--json`, the checker adds `comparison_sha256` for the supplied file
and `input_changes` mapping each affected battery to the changed paths.
If a required input is missing, `inputs_unavailable` names the batteries
that could not be compared. Other rows remain visible. A failed self-test
can still have comparable inputs. An empty change map covers only the
rows compared. The overall `checks_passed` requires both successful
local checks and a complete match. Each row keeps its local result.

- **0** means the requested local checks passed. Original failures stand.
- **1** means at least one battery failed its controls, a selected guide
  or response section was missing or invalid, its frozen record
  changed, the scorer failed to produce a consistent report or the replay
  diverged. Other batteries continue. Exit 1 also covers changed inputs
  when you requested a comparison.
- **2** means the request, inventory or comparison report is invalid.
  Fix the input first.

The index covers the latest supported trial for each battery, excluding
the quarantined invalid dispatch. Its reference revision is the commit
where the response file was added. The comparison is retrospective.
The `trial.changed_since_record` field still covers just the core,
fixtures and scorer. Even a match on all three can conceal a dispatch
discrepancy. One Probe scenario gained two option names in the commit
that saved the responses. The original failure stands.
The [Resolve probe](../skills/resolve/probe/evals/trigger-and-scope/results/2026-08-04-v4-tier1/RESULTS.md)
uses the documented redacted public copy. The Git check verifies its
original and public digests separately.

## Maintaining the index

1. Add a scorer under a skill's `evals/` and a `tests/run_tests.py`
   that exercises positive and negative cases. It should exit zero
   with a final line ending in `: PASS` and empty stderr on success.
   Add its relative directory to [replay-index.json](replay-index.json).
   Use null only when there is no supported response record. Review
   `GUIDES`, `controls`, `SUPPLEMENTS` and `shared_rules` in
   [evidence.py](../evidence.py) for new batteries and changed
   dependencies. For `GUIDES`, select package-relative paths, an empty
   tuple for the core alone or `None` for a separate exercise.
2. Preserve trial records. For a new trial, use the project's evidence
   policy and dispatch contract. Commit the responses, report and record
   before referencing their revision. From a full checkout at the repository
   root, use the commit introducing the response file. The Git check
   requires the path to be absent from every parent. A later commit
   could already contain a correction or a redacted copy.
   Print a proposed entry and verify the current index with the
   commands below. Neither command edits a file.

   ```sh
   python .github/scripts/check_replay_sources.py --show triage/evals/behaviour-oracle 2026-10-24 9f365996e6079eb820cc47104f97c7616abf4a8d
   python .github/scripts/check_replay_sources.py
   ```

3. Review the entry and its provenance. Each record needs `guide_sha256`
   for exactly the selected guides, even when the map is empty. Use null
   for a path confirmed absent by Git. Regenerate those pins against the
   same revision when the list changes. The record digest covers sorted
   relative paths and file contents under the selected result directory,
   including any subordinate correction. The expected report defaults to
   the original, then to a documented `rescore/scorer-report.json` when
   present. A different expected replay needs a reviewed report and
   reason. Never update an expectation solely to make the check pass.
4. Run `python evidence.py` and `python evals/test_replay.py` inside the
   package. The first runs every battery. The second changes disposable
   copies to verify the checker detects loss, drift and scorer errors.
   Both rely on a trusted package. The index alone cannot authenticate
   itself or the software reading it.
