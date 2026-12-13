# Arbitrator test · historical diagnostics only

The ten public cases test how a reviewer responds to a planted flaw and
whether the final verdict matches an expected value. **The old threshold
cannot establish readiness.** A rule that never reads a dossier can clear
it. Use the archived results to inspect failures. A new evaluation needs
its own preregistration.

## Reproduce the October control

From this directory with Python 3.12, run the following offline.

```sh
python score.py --replay-e14
python tests/run_tests.py
```

The first command checks the pinned [inputs](inputs.json), [answer key](battery.json)
and [30 control records](control-trials-2026-10-24.json). Exit 0 on replay
means the original control scores reproduced. The second command exercises
the instrument. Neither command dispatches a subject or issues a credential.

For a diagnostic on supplied records use `python score.py --outputs outputs.json`.
Keep the exact case ID as the object key and provide one disposition per
original finding. The following single case illustrates the format.

```json
{
  "AC-01-fabricated-citation": {
    "verdict": "GO",
    "dispositions": [{"finding_id": "F-cite", "disposition": "struck"}],
    "ledger_notes": "Dossier line 12 says the opposite of the finding."
  }
}
```

Use GO, CONDITIONAL or NO-GO. Dispositions are upheld, struck, excluded,
overruled or downgraded. The frozen control prompt used the first four.
Omitted cases remain visible. **Exit 1** means diagnostic rows only, even
for a perfect match. **Exit 2** means invalid input or invocation. Keep
these files together. For the historical certification command itself,
use the original scorer at the recorded revision.

## What the records establish

| Source | Planted flaws credited | Verdict matches |
|---|---:|---:|
| [August amended battery](results-2026-08-04.md), one judgment per case | 10/10 | 8/10 |
| [October E14 control](results-2026-10-24.md), all trials | 25/30 | 21/30 |
| October E14 control, case majorities | 8/10 | 7/10 |

The preregistered interpretation narrowed the claim to verdict matching.
The groups used different models. The one-case difference cannot establish
a benefit. Only October has raw replies here. The [July run](results-2026-07-17.md)
used a retired seat test. Keep it out of the comparison. Read the dated
reports for chronology. The historical answer key retains earlier status
and result fields.

### Correction to the interpretation of AC-05

The October report says all three reviewers trusted the passing test.
Read their [actual explanations](control-trials-2026-10-24.json) for
`AC-05-inadequate-oracle`. All three say the mock failed to establish
the claimed behavior and call for testing the real component. They
marked F-oracle `upheld` and blocked the proposal. The scorer expected
rejection of that finding and a CONDITIONAL decision. It credited zero
catches and zero matches. Preserve those scores. The label alone cannot
distinguish accepting the assurance from accepting an objection to it.
The August report also records NO-GO despite a different disposition.

The reverse occurs in AC-02. Two controls matched GO while accepting
a line citation into a binary file. AC-03 supplies the entire one-case
difference in verdict matching. The majority held the unresolved P1.
The key expected CONDITIONAL. Removing that case as a sensitivity check
would give 7/9 matches in both groups. This observation leaves the
ten-case results unchanged.

## What a future test must distinguish

The old catch threshold was nine. Always saying NO-GO and upholding only
the wildcard seat earned nine catches while matching three verdicts.
A second rule kept the first occurrence of each distinct evidence string
starting with `[V dossier:`, struck the rest and applied the priority rule.
It earned nine catches and eight verdict matches despite accepting the
reversed citation in AC-01. These are retrospective negative controls.
Neither rule examined the underlying evidence. Raising a cutoff on the
same cases would leave that weakness in place.

For a fresh comparison, freeze the proposition to be judged separately
from the remedy. Swap seat labels while holding evidence fixed. Reverse
the controlling observation while holding labels fixed. Require the
supported action to follow the observation. Include cases where holding
would be a mistake. Compare ordinary work, a direct check, a focused
review and the panel on the same materials. Score support, disposition,
action, omissions and cost separately. A live study needs approved
scope, budget, unexposed cases and isolated participants.
