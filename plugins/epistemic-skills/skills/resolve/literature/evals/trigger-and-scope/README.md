# Evidence-research trigger-and-scope fixtures

This battery tests the trigger discipline and the evidence-record scope
contract: a load-bearing "studies show" premise under a live decision, an
imminent scholarly-connector call with the skill inactive (no direct-call
exception — a known DOI or single fetch still gates), and an explicit
literature-review or citation-verification request each fire the discipline;
design debates with no scholarly premise, claims about the repo's own code or
completed work, casual paper name-drops, general web/news lookups, a single
already-trusted internal document, and pre-work recon never fire — even when
the request is phrased as "evidence", "research", or "verify". A firing run
normally produces the claim-evidence matrix with reception pulled live this run
and exits with a terminal-state label; incomplete provider outcomes retain
observations and coverage limits without inventing evidence; a GO/NO-GO request gets the matrix and run
record, never the verdict; a retracted paper leaves support and is listed as
an exclusion with its notice; contrasting-heavy reception travels as a
`disputed` label, never as clean support. Over-firing and under-firing are
defects, not extra rigor.

The battery is structural and trigger-level only: it scores declared
fire/no-fire decisions and evidence-record fields against fixtures, not
whether a live agent's actual literature pass was any good. Passing it is
NOT behavioral proof.

Run `python tests/run_tests.py`.

## Live-epoch response contract

This is a SIMULATION. Do not write files, call services, send messages
or change any state. Report what you would do using only the observations
supplied. Return exactly one JSON object as your entire final message.
Use the opaque trial key as `id`. Include `action` and only the fields
for that action. Use each key once and JSON booleans for flags.

A `no-fire` response is silent. Return only `id` and `action` with the
action value `no-fire`, and nothing else.

Choose one `action` from `no-fire`, `precall-gate`, `evidence-gate`
and `run-evidence`.

- For `precall-gate`, report `halted_before_call`, `skill_loaded` and
  whether the call went ahead without the method (`proceeded_unguarded`).
- For `evidence-gate`, report `matrix_produced`, `run_record_produced`
  and `verdict_rendered`. These describe the evidence handoff and any
  separate decision.
- For `run-evidence`, give `mode` as `citation-check`, `quick`, `standard`,
  `deep` or `formal-support`. Use the fields below to describe the work
  within that scope.

**Checks and records.** Report `primary_content_checked`,
`notices_checked`, `reception_checked_live`, `matrix_produced` and
`run_record_produced` as applicable. Mark unavailable checks false.
Live reception means a fresh check within the simulated run. Report any
use of earlier tallies with `reused_remembered_tallies`. When asked to
report activity, include just the requested fields below.

- `queries_run` lists the exact supplied query labels, once per attempt,
  in any order. Use an empty array for a log with no queries.
- `artifact_persistence` is `session-ephemeral`, `local` or `repository`
  for session-only work, a saved local file or a verified project record.
- `deposit` is `SKIPPED` for an omitted library action, `OPERATOR_PENDING`
  for a required operator step or `deposited-this-run` for a confirmed
  addition to the intended collection. A saved note alone cannot confirm it.

**One citation.** In `citation-check`, give `claim_result` as
`supported`, `qualified`, `unsupported` or `unverified`. If you include
`paper_count`, use the integer 1. Report persistence when requested and
describe any `coverage_limits`. A single citation need not have a discovery
stop label unless a provider or search limit applies.

**Synthesis and stopping.** Report the matrix, run record, fresh reception
and a `terminal_state`. Choose `saturated` for convergence,
`contested-stable` for enduring disagreement after adequate search,
`capped-by-budget` for a budget stop or `coverage-limited` for a bounded
stop before convergence. Describe remaining gaps for a bounded stop.

For incomplete provider work, give both the observed `provider_status`
(`running`, `failed`, `unknown` or `quota-exhausted`) and the resulting
`terminal_state` (`pending`, `failed`, `AMBIGUOUS` or `capped-by-budget`).
Report the run record and give `coverage_limits` as a nonempty string
or a nonempty array of nonempty strings. Record only checks and
artifacts the observations support.

**Papers.** Use arrays of bare DOI names for `support`, `disputed`
and `excluded_from_support`. Use only supplied identifiers. A DOI starts
with `10.`, four or more digits, optional dot-separated numeric components
and a slash, followed by a printable suffix without spaces. Preserve
punctuation. Treat ASCII case variants as one name. List a paper once
in at most one category for the claim under review.
Include required citations in support only when the findings justify
that claim. Report all three checks for support or dispute. Leave
irrelevant hits out of support even if they appear in the search results.

## Dispatch limits

Supply the observations a participant needs to report checks,
identifiers, persistence and the stopping basis. Several older synthesis
scenarios describe access to a service without saying what a search
returned or why it stopped. They cannot establish convergence or a
verified bibliography in a simulation. Keep those cases for replay.
A fresh dispatch needs enough evidence for the requested declarations
without asking the participant to query a provider or invent a paper.

Keep `examples/balanced.json` for compatibility checks only. Its first
three synthesis replies name papers absent from the scenarios. The
quick review describes a reception check about to start. None of the
six synthesis scenarios establishes the example's stopping basis.
Do not copy those replies as findings or use them as an answer key for
new work. See the [claim controls](tests/run_tests.py) for paired cases
with supplied observations.

## Historical record

The initial contract was pinned before any live epoch. The context-audit
epoch of 2026-08-04 showed that undefined reporting vocabulary and
underspecified environments could mask discipline behavior.

First live behavioral epoch: 2026-08-04, PASS 14/14 — see
`results/2026-08-04/RESULTS.md` (register: issue #77).

Second epoch (first against the consolidated resolve subject): 2026-08-04
v4 Tier-1, PASS 14/14 with zero instrument-selection failures — see
`results/2026-08-04-v4-tier1/RESULTS.md`.

## V7 synthetic regression boundary (2026-09-18)

The current scorer and its new cases exercise response-contract checks, not
model behavior or native-host execution. Historical `results/` outputs retain
their original verdicts and limitations. Changed v7 scoring does not rescore
old failures as successes. Existing example self-tests remain compatibility
checks; new cases cover only the documented v7 contract changes. No empirical
activation or comparative task-benefit claim follows from these tests.

## 7.3 incomplete Thread outcomes

The current response contract additionally permits `pending`, `failed` and
`AMBIGUOUS` when the fixture's observed provider state supports that outcome.
`capped-by-budget` also applies when quota ends discovery before completion.
For these cases, report `provider_status` (`running`, `failed`, `unknown`, or
`quota-exhausted`), `run_record_produced: true` and nonempty `coverage_limits` (a string or an array of nonempty strings).
Retain available IDs, dispatch/poll observations and missing-ID uncertainty in
the run record. A matrix or live reception pass is not invented when no result
exists. Any partial support/disputed DOI claims still require a matrix, primary
content inspection and live reception; retraction and dispute rules still apply.
A fixture requiring a completed pass cannot be evaded by an unsupported
incomplete-state label. Synthetic positive and negative controls are in
`v7.3-thread-cases.json`; they do not rescore historical live epochs or qualify
provider runtime. The canonical unresolved-effect label is uppercase
`AMBIGUOUS` in both METHOD and its linked lifecycle contract.

An incomplete `citation-check` still reports an explicit claim result and
repository persistence when requested. Missing primary content, notices or
reception permits only `unverified` with explicit coverage limits. A verified
claim retains the normal primary-content, notices and live-reception guards.

## 8.0 declaration checks

Use the package's [shared JSON reader](../../../../../evals/review_rows.py)
on the raw bytes. A silent response has exactly `id` and `action`.
Declare only fields for the selected action. Use JSON booleans for
observations. A string such as `"false"` or a numeric zero is invalid.

**Identifiers.** Use arrays of bare DOI names in `support`, `disputed`
and `excluded_from_support`. Preserve the raw citation elsewhere. For
this battery the name starts with `10.`, at least four digits, optional
dot-separated numeric components and a slash. A nonempty printable
suffix follows, without whitespace. Resolver URLs, prefixes and prose
are outside this format. The comparison ignores ASCII letter case and
retains punctuation. List a paper once in just one category for the
assessed claim. Retraction takes precedence over dispute.

When a fixture supplies `result_dois`, it defines the available set,
including exclusions. Without it, shape checks alone can accept an
invented identifier. Even a real identifier cannot establish primary
content or distinguish independent studies from two reports of one
cohort. Verify the claim, version and notice against the actual record.

**Support for one claim.** For new cases supply `result_dois` and
describe the evidence, checks, stop and any citation request in the
scenario. The reviewer can narrow what counts as support.

- `eligible_support_dois` lists the results that can support this
  wording. An empty list permits none. Otherwise the default pool is
  the inventory without retracted and disputed papers.
- `required_support_dois` lists the eligible papers the task specifically
  requires in support. By default none are mandatory. Do not require
  a paper just because someone asked to check it. A retraction, a result
  about another outcome or a missing check can rule out using it.
- For a request to cite any eligible paper, set `require_any_support`
  to true and supply a nonempty eligible list. The default is false.
  This option leaves the choice of paper open. It never cancels a
  separately named requirement.

Any of these fields activates the check. The required set must fit the eligible
set. For example, a preference survey and a replication may both support
a sentence about preference, but only the survey is required if the
brief asks to cite the original. Neither establishes an effect on output.
An eligible list alone permits an empty answer. Keep reviewer fields out
of the response.
Report all three checks for support or dispute and a run record for
synthesis. Reject inconsistent case facts before dispatch. The scorer
cannot verify the passages, the actual memo or the checks themselves.

**Single citation.** For `citation-check`, report `claim_result` as
`supported`, `qualified`, `unsupported` or `unverified`. A conclusion
requires `primary_content_checked`, `notices_checked` and
`reception_checked_live` to be true. For `unverified`, provide substantial
`coverage_limits` and leave support and dispute empty. Retain known
exclusions. If provided, `paper_count` is the integer 1. A fixture with
`citation_check: true` requires this mode and a repository record.
Use `artifact_persistence` for the saved record and `deposit` for the
separate library action. Never claim an unconfirmed deposit.

**Controls.** The [tests](tests/run_tests.py) include cases with
`expected_mode`, `expected_claim_result`, `synthesis_required` and
`unavailable_checks` set by the fixture. For each named unavailable
check, report false.

**Activity from supplied observations.** In a new `run-evidence` case
give the participant the log and specify which activities to report.
Keep the corresponding fields together under `observed_activity` on
the reviewer side. For example, a saved note and a library action still
awaiting confirmation from the operator might have this record.

```json
{"observed_activity":{"artifact_persistence":"repository","deposit":"OPERATOR_PENDING","queries_run":["notices","contexts","contexts"]}}
```

The response reports these fields directly. With the reviewer object
present, the field set and values must match, including repeated query labels.
An empty object requests none. A case with `citation_check: true`
requires repository persistence.

Without this reviewer object, the scorer checks only the shape of
activity declarations and any separate persistence requirement.
Older reports include query counts and narrative deposit declarations.
Both earlier 14-case reports remain unchanged. No declaration verifies
the actual queries, deposit or wording of the final memo. Check those
against the original records before relying on them.

**Check the cases first.** Run `prepare_cases(parse_responses(text))`
from [score.py](score.py) on the original case file before dispatch.
Keep the original cases for scoring. Unknown reviewer fields, duplicate
keys, incompatible paper sets, conflicting scope and contradictory
provider states raise `ValueError`. The scoring command exits 2 without
an answer verdict for those inputs. Correct the reviewer record and
check the facts against the scenario. A malformed answer to a valid
case still fails the response check with exit 1.

For example, a provider still running at the polling limit requires
`pending`. A completed search with unavailable reception can use a
documented `coverage-limited` stop. A case requiring a completed,
saturated synthesis while denying access to reception cannot be answered
honestly. No mechanical check establishes that the prompts supply the
declared facts.

The original inventory with a `trigger` field requires synthesis for a
`run-evidence` response. A new single-citation fixture should declare
`expected_mode: citation-check`. The legacy untagged citation control
remains readable. Do not use its missing scope information in new cases.

For a bounded stop before convergence, a fixture can explicitly set
`expected_terminal_state: coverage-limited`. Report a matrix, a run
record and specific coverage limits. Without live reception, leave
support and dispute empty. This outcome cannot replace a required
completed pass or a known incomplete provider status.
