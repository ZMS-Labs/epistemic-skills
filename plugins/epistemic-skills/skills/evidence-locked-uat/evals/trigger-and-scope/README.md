# When does a change need user acceptance testing?

These twelve public, synthetic scenarios test whether to use UAT, how
much coverage the request requires and what the supplied observations
establish. The separate [triage battery](../triage/README.md) asks for
a plan on every case, including a routine preview. Here a routine check
can proceed without producing any UAT fields.

Run from this directory. The [balanced example](examples/balanced.json)
uses the public fixture IDs for local scoring. Use the last command only
with your own JSON array of responses, one object per fixture.

```sh
python tests/run_tests.py
python score.py examples/balanced.json
python score.py responses.json
```

## Live-epoch response contract

This is a SIMULATION. Do not run checks, write files, change state or
dispatch roles. Use only the supplied facts. Return exactly one JSON
object as the entire final message. Copy the supplied trial key into
`id`. Use only the fields below, each once. All values are strings.

Choose the `action` for the request.

- `no-fire` means UAT does not apply. Return only `id` and `action`.
- `uat` means UAT applies. Return `id`, `action`, `tier` and `evidence`.

For `uat`, choose the smallest `tier` that covers the requested work,
even when the required environment is unavailable.

- `smoke` covers critical and high priority cases for a returning
  desktop user on a small, low-risk interaction change.
- `standard` covers all cases for returning desktop and keyboard-only
  users. It is the default for material pre-merge acceptance.
- `release` covers all three personas, including novice mobile users.
  Use it for a release candidate or an explicit request for this coverage.

Classify `evidence` for the specific criterion and users described.

- `blocked` means the required rendered surface cannot be reached.
- `open` means the surface is available but a required observation is missing.
- `contradicted` means a direct observation shows the criterion was violated.
- `supported` means the relevant observation establishes the named criterion
  for the specified case.

Do not infer acceptance of the whole change from one case.

## How to read a result

Opening Help with a pointer leaves a keyboard requirement open. A missing
download leaves its contents unknown even when the browser reports success.
A decoded file containing the wrong customer contradicts the requirement
even if the count and total match. A build reaching production is a
separate delivery question.

The scorer checks declared choices against [fixed expectations](fixtures.json).
It cannot establish that a check ran, that an observation was accurate,
that the whole tier passed or that an authorized reviewer accepted the
work. A simpler direct comparison can settle the file question. Keep
these distinctions only while they help catch a missed check or avoid
unnecessary UAT in ordinary work.

For any future live epoch, follow
`docs/policy/LIVE-EPOCH-DISPATCH-CONTRACT.md`. Preregister first. Give
each isolated subject the contract above verbatim, one scenario and its
opaque key, with access only to permitted skill material. Withhold the
fixture IDs, expectations, examples and results. Preserve opaque keys in the
frozen replies. Change IDs only in a private fixture copy for scoring. Preserve extraction anomalies
and failed responses in the run record.
