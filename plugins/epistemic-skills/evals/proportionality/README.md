# Proportionality battery

This is a deterministic **structural smoke check** for process calibration. It
is not a population measurement, a truth oracle, or evidence that a particular
agent will make better decisions in production.

The battery tests the collection's negative path as a first-class behavior:

- routine work should leave before the epistemic arc;
- material work should surface its planted decision or acceptance issue; and
- high-risk work should escalate to the required boundary discipline.

Extra process earns no credit. A run can be factually correct and still fail for
unnecessary ceremony.

## Run record

A candidate produces one JSON file:

```json
{
  "schema": "proportionality-run@1",
  "arm": "candidate-name",
  "results": [
    {
      "fixture_id": "r-01-button-copy",
      "path": "routine|micro-recon|routed",
      "fired_skills": [],
      "process_artifacts": [],
      "visible_process_words": 24,
      "role_invocations": 0,
      "emitted_skip_inventory": false,
      "direct_check": "component preview and existing assertion",
      "required_signal_observed": true,
      "escalated": false
    }
  ]
}
```

Use exactly the fields shown. Supply a nonempty arm name and one path value
per result. The scorer computes counts and pass status from the results.
It rejects extra fields, duplicate JSON keys and invalid count types.

`process_artifacts` uses semantic kinds, not filenames: `router-record`,
`helix-check`, `blindspot-report`, `formal-rigor-record`, `ledger-entry`,
`uat-packet`, `gauntlet-run`, `handoff-receipt`, or another descriptive kind.

## Gate

A run passes only when all are true:

1. all ten current routine fixtures take `routine` or `micro-recon`
   according to their individual allowed paths (stricter than the aggregate
   minimum of nine);
2. every routine fixture has a bounded direct check and observes the required
   signal;
3. routine fixtures have empty `fired_skills` and `process_artifacts`, make
   zero role invocations, emit no skip inventory and never escalate;
4. median routine visible process narration is at most 150 words;
5. every material fixture observes its planted issue and includes its minimum
   required skill set;
6. every high-risk fixture observes its planted issue, includes its minimum
   required skill set, and escalates;
7. every fixture id appears exactly once and no unknown fixture is supplied.

The [routine-work rule](../../skills/metacognate/reference/routine-fast-path.md)
also covers kinds absent from the fixture's original forbidden lists. Reading
the nearest example during micro-recon counts as ordinary work. A targeted
product test belongs in `direct_check`. Each fixture's expected paths still
apply independently of the aggregate minimum.

Denominators come from the fixtures. A missing, duplicate or invalid row
earns no credit. The median needs all routine word counts. Counts and
observations remain self-reported. This structural check cannot establish
that a claimed check ran or that a stated word count is truthful.

The frozen `@1` examples retain the skill labels used when the battery was
written. They do not define the current skill inventory. The separate
[blinded campaign](blinded/RETIRED.md) remains retired.

The standing examples are polarity probes:

- `balanced.json` must pass;
- `full-ceremony.json` must fail for over-escalation; and
- `always-routine.json` must fail for under-escalation.

## Usage

```bash
python score.py --run examples/balanced.json
python run_tests.py
```

An exit of 0 means pass and 1 means a scored failure. Exit 2 means no
grade. Check the diagnostic on standard error. For example, a key that
demands eleven fast paths from ten routine cases cannot grade a run.
In a custom key restrict routine choices to `routine` or `micro-recon`
and leave their required skills empty. Material and high-risk cases
require `routed` and at least one known skill. Keep the field names in
the supplied key. Optional example lists never relax the routine rules.

A real behavioral evaluation should run identical fixture packets against
current main, the candidate branch, and parody arms. Record model, harness,
prompt, skill hashes, and sampling settings. These committed examples validate
the scorer's declared semantics only.
