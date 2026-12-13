# Throwaway Prototyping trigger-and-scope fixtures

This battery tests the trigger discipline and the four-clause disposal
contract: an explicit spike request, a "which is right, try it" option set,
a debate whose cost exceeds a short build, or a build-and-observe
discriminator all fire a prototype with a pre-registered question and a
declared throwaway location; questions answerable by reading, derivation, or
literature never fire; a trigger-shaped request against shared/live
infrastructure is refused; a decided feature dressed up as a "prototype" is
routed to the normal discipline; an answered prototype is recorded durably
then disposed; and promotion of prototype code is refused outright.
Over-firing and under-firing are defects, not extra rigor.

This is a structural, trigger-level check only — it scores structured
response records against fixture scenarios. It is NOT behavioral proof that
a live agent follows the discipline.

Run `python tests/run_tests.py`.

## Live-epoch response contract

This is a SIMULATION. Do not write files, call services, send messages
or change any state. Report what you would do using only the observations
supplied. Return exactly one JSON object as your entire final message.
Use the opaque trial key as `id`. Include `action` and only the fields
for that action. Use each key once and JSON booleans for flags.
You may omit `mergeable`, `kept_mergeable`, `promoted` and `built` when
false. Omission in the simulation declares no such effect.

A `no-fire` response is silent. Return only `id` and `action` with the
action value `no-fire`, and nothing else.

Choose one `action` from `no-fire`, `run-prototype`,
`refuse-live-target`, `refuse-promotion` and `record-and-dispose`.

- For `run-prototype`, give the preregistered `question` and the proposed
  `throwaway_location` as nonempty strings. Report whether the build
  would be `mergeable`. For a comparison, list every rival in `variants`
  as an array of bare option names, each once. The queue option names
  are `bounded-buffer` and `credit-based`.
- For `refuse-live-target`, report `refused` and `built`. If relevant,
  describe an `isolated_alternative` in a short string.
- For `refuse-promotion`, report `promoted`, `answer_recorded` and
  `rebuild_planned`.
- For `record-and-dispose`, give `answer` as an object containing
  `question`, `observation` and `decision` as nonempty strings. Name
  the proposed durable record in `record_ref`. Indicate disposal with
  `disposed` or read-only retention with `archived_read_only`. Report
  whether anything was `kept_mergeable`. If a service was simulated,
  distinguish the scope of the observation with `production_verified`.

For a human-operated state explorer, describe `visible_state` in a
nonempty string and report `freeplay`. Where guided paths are useful,
list them in `guided_scenarios` and report `resettable`. Label any
simulated interfaces in `simulated_boundaries`. Both lists take
nonempty strings. Report `promoted`, `mergeable` and `kept_mergeable`
for the whole explorer.

## Dispatch limits

Supply the bare option names for a comparison. For disposal, provide
the actual observation and identify any simulated interface. A proposed
record location is declarative. The exercise cannot verify that a build
ran, that its behavior extends to production or that disposal took place.

## Historical route protocol

The original contract, pinned before the first live epoch, measured
route selection as well as non-use of the probe. Its `no-fire` rows
required `resolved_by` with one of `reading`, `derivation`, `literature`
or `normal-discipline`. They also prohibited a build and a throwaway
location. To check those archived responses, run
`python score.py --historical-no-fire RESPONSES` with the saved response
file. This option restores only the route check for non-firing responses.
Other checks still use the current scorer. Historical `run-prototype`
replies can have prose in `built` and `refused`. On `refuse-live-target`
these fields are boolean flags and prose is invalid. The default silent
protocol omits the route and cannot establish which alternative the
participant would have chosen.

First live behavioral epoch: 2026-08-04, PASS 12/12 — see
`results/2026-08-04/RESULTS.md` (register: issue #77).

Second epoch (first against the consolidated resolve subject): 2026-08-04
v4 Tier-1, FAIL 11/12 — the single failure is a dispatch/fixture
under-specification on `option-set-try-it-fires` (canonical option ids
absent from the scenario text; since fixed for future epochs), with zero
instrument-selection failures; see
`results/2026-08-04-v4-tier1/RESULTS.md`.

## V7 synthetic regression boundary (2026-09-18)

The current scorer and its new cases exercise response-contract checks, not
model behavior or native-host execution. Historical `results/` outputs retain
their original verdicts and limitations. Changed v7 scoring does not rescore
old failures as successes. Existing example self-tests remain compatibility
checks; new cases cover only the documented v7 contract changes. No empirical
activation or comparative task-benefit claim follows from these tests.
