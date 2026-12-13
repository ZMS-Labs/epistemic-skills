# What should earn a place in 8.0?

**Recommendation for the local candidate** · Keep direct access to the
17 current entries. Cut repeated instructions and unnecessary work, combine
observations where they answer the same question, and rebuild checks that
reward an unsupported answer. Reopen the number of entries on evidence.
The strongest merger to test is Health with Did It Land. The strongest
candidate for removal as a separate entry is the usage guide on hosts
that can reliably deliver equivalent help.

The [accepted design](../superpowers/specs/2026-09-18-epistemic-skills-v7-design.md)
sets the aim. Help an agent notice consequential uncertainty, test what
matters, avoid preventable mistakes and finish the authorized task at a
reasonable cost. The [standing review](../MAINTAINING.md#review-the-shape-of-the-suite)
applies that aim to future changes. This assessment is a design judgment
about the [8.0 candidate](../release/PLAN-8.0.0.md). Cases below are
illustrative unless a test or historical result is identified.

## What changed the recommendation?

- **Reviews need an end.** For an authorized export repair, reopen the
  result and compare the requested rows. That one observation can support
  completion. If it reveals a missing row, repair and repeat the affected
  check. A separate question about deployment stays with the owner.
  Put the stopping rule in the usage guide and in Write Goal. Keep
  routine work direct and reserve Perspective and Gauntlet for an open
  concern or competing judgments. A new review skill would duplicate
  the decision. Reconsider if this shortcut hides a required check or
  still delays delivery after the agreed outcome.
- **Inspect the key before the answer.** A repeated expected decision
  can reward the answer that happens to match the last value. A direct
  comparison with the request can catch a plausible but wrong key.
  Share decoding and error reporting across the response exercises.
  Leave the actual decision with each method. The cost is stricter
  input for custom exercises. If a valid case needs another field,
  support it in the relevant scorer and test both readings.

- **Discovery can hide missing capabilities.** A local skills-only copy
  exposed all 17 entries but lacked the shared lens directory. For a known
  rollback lens, a direct Gauntlet roster lookup returned the same method.
  It supplied neither independent review nor the role definitions. Keep
  one roster, let Perspective use one card, and [show the recovery paths](../INSTALLATION.md#generic-harness).
  A simple before-and-after comparison can settle a routine restore.
  Reconsider distributing individual cards if users repeatedly cannot
  resolve consequential questions from the available files. Compare
  success and reading cost with direct inspection before adding a new
  entry or duplicating the directory.
- **Discovery has a cost.** An [earlier host observation](../evidence/2026-08-06-context-audit-firing-probe.md)
  saw descriptions disappear when more were installed. The [crowded
  catalog check](#what-arrives-in-a-crowded-catalog) below also found
  clipping within a description. Two editing passes cut the total from
  7,231 UTF-8 bytes at v7.3.0 to 4,445 and then 2,657, saving 4,574 bytes
  (63.3%). The longest falls from 878 to 172.
  The 7.3 byte counter accepts Manifest's plain description, but PyYAML
  rejects its embedded colon followed by a space. The new text parses.
  A [cross-check](../../.github/scripts/test_skill_frontmatter.py) compares
  the independent YAML reader with the packaging and discovery tools.
  Compare `python .github/scripts/check_description_budget.py --report`
  in each checkout. This measures package text only. If a shorter description
  hides a necessary distinction, restore its cue even if that costs bytes.
- **An attractive proxy can reward the wrong outcome.** The handbook's
  [catalog task](../handbook/pages/Start-Here.md#try-a-local-repair)
  asks for an apple and a pear. Two apples passed the earlier count check.
  The [exercise tests](../../plugins/epistemic-skills/examples/landing/test_demo.py)
  now reject wrong contents, distinguish availability from correctness and
  check reuse of five requests across six stages. One response can show a
  working catalog process and an unsuccessful change.
- **A process can obstruct the task.** The full interview's closing probe
  leaked into the description of a single consequential question. Gauntlet
  placed the decision to proceed after preparing the evidence file. Put
  the smaller choice first. Check whether the original task resumes.
- **A declaration can conceal missing work.** The
  [acceptance checks](../../plugins/epistemic-skills/skills/evidence-locked-uat/scripts/test_observations.py)
  challenge a favorable verdict without the matching actor observation.
  [Transfer controls](../../plugins/epistemic-skills/skills/outsource/evals/trigger-and-scope/README.md)
  separate verified acceptance from discharge of the sender's duties.
  [Proportionality controls](../../plugins/epistemic-skills/evals/proportionality/README.md)
  challenge inflated coverage and extra process on routine tasks. These
  are synthetic tests of rules. A self-report still cannot prove an event.
- **A special exercise can miss the decision to start.** An arbitration
  trial, a handoff digest, a UAT plan and a proof record each assume work
  has begun. The [new controls](../../plugins/epistemic-skills/evals/REPLAY.md)
  let the method stay silent. Keep one scorer for these short choices.
  Retain separate tests for the actual records. A keyword rule solved
  every initial derivation example, so the revised pairs vary a numeric
  bound while holding the algorithm or possible widths fixed. Even now,
  the examples are public. Test ordinary arithmetic, a direct authority
  check, a focused review and a single artifact comparison on fresh work.
  If they preserve the same protections and task completion at lower
  cost, shorten the respective method or move that check into ordinary work.
- **A passing example can answer yesterday's question.** Swap the
  desktop and phone questions in the
  [UAT selection test](../../plugins/epistemic-skills/evals/test_replay.py)
  without changing the keys. The old example answers still pass. The
  prior report had no trial to reveal the edit. Keep the
  [input comparison](../../plugins/epistemic-skills/evals/REPLAY.md#which-checks-need-another-look)
  in the existing checker. A package digest flags unrelated edits too.
  A direct diff suffices with both source copies. From a report alone a
  reviewer can now localize the changed battery and see which other
  batteries use a shared test. Routine explanations outside the response
  section stay out of the comparison. Drop this extra mode if reviewers
  can identify the same affected checks more cheaply from retained
  sources. Neither procedure can certify a key that was wrong all along.
- **The same observation can answer only part of a request.** Two
  replacement workers with limits of eight and nine both processed eight
  offered jobs in a local exercise. Both satisfied a zero-backlog health
  requirement. A ninth job distinguished the settings. Preserve the
  workload with a reading and reuse it when it answers the question.
  This supports separate judgments. It leaves open whether one entry can
  serve both. Compare a single method with two direct entries sharing
  observations, including a changed bound and a missing worker. Move the
  test authors' instructions out of both entries and keep fixture fields
  outside the [quoted contract](../../plugins/epistemic-skills/skills/did-it-land/evals/trigger-and-scope/README.md#live-epoch-response-contract).
- **Historical results point in different directions.** The
  [four-arm study](../../plugins/epistemic-skills/evals/epistemic-flexibility/behavioral/results/2026-08-04-four-arm/RESULTS.md)
  found no measurable advantage. The [v7 pilot](../../plugins/epistemic-skills/evals/epistemic-flexibility/behavioral/results/2026-09-18-v7/RESULTS.md)
  produced no valid pairs. In [E15](../evidence-program/e15-2026-10-24/RESULTS.md)
  Did It Land led on six of six simulated scenarios and Triage on one of
  six. On four Triage scenarios the unaided mean was ten. On a
  fifth it was 9.5. Even a perfect ten could not clear the one-point
  margin on those five. [Masking was incomplete](../evidence-program/e15-2026-10-24/CORRECTION-2026-10-25.md).
  These findings prioritize tests. They cannot rank all methods by value.

## Decisions for each entry

Read the [catalog](../handbook/pages/Skill-Catalog.md) for the instructions.
The last column gives a concrete reason to change course. It describes
future observations, including losses to check before accepting a reduction.

### Finding the right question

| Entry | Choice and the best alternative | What could reverse the choice? |
| --- | --- | --- |
| Epistemic | Keep a shorter directly callable guide. In an isolated Codex plugin listing each method has a qualified name. Open a requested method directly. A listing alone supplies no evidence that startup instructions ran. | Prefer embedded help where fresh and resumed sessions can recover it, find a named method, skip routine work and return to the task without repeated setup. Check lost context and competing copies separately. |
| Metacognate | Keep explicit self-correction. A specialist can verify a flawless measurement of the wrong target. Preserve the adopted outcome vocabulary in a brief statement. | Test a shorter shared examination with Perspective if users get duplicate findings. It must still catch wrong success criteria and leave sound reasoning alone. |
| Recon | Start with a dependency sketch in the current ticket or a direct check. Keep the three modes for a disputed brief, interdependent decisions or an outside project with something useful to teach. | Prefer ordinary planning where direct checks preserve outcomes at lower cost. Split a mode if uncued work repeatedly misses it, including useful partial reuse without installing the project. |
| Resolve | Start with the actual source even when the summaries agree. Keep proof, literature and probe under one entry for questions a direct check leaves open. | Compare a direct lookup and separate entries with the same access. Split if persistent routing mistakes survive clearer guidance and separate entries reduce wrong decisions at acceptable cost. |
| Open Questions | Start with the one decision that blocks a step. Honor a requested limit. Reserve exhaustive interviews for explicit requests. Preserve the pause on each affected action while independent work proceeds. | Prefer ordinary clarification if it also preserves deferred choices, unanswered closing questions and the difference between release and consent. |

### Examining a decision

| Entry | Choice and the best alternative | What could reverse the choice? |
| --- | --- | --- |
| Perspective | Keep the focused method and the shared lens library. A reversibility check can identify records rollback would lose without issuing approval. | Test a named mode within Metacognate if both duplicate the same inquiry. Require equally good discovery, use of actual lens procedures, evidence limits and no invented verdicts. |
| Gauntlet | Check mandatory limits directly. Reserve the panel for requested review or a consequential choice among conflicting claims. Keep each material finding through adjudication. | Prefer a direct check, one focused review or a smaller panel when it preserves correct decisions, material dissent and useful revision at lower cost. A shared model limits independence. |

### Checking results

| Entry | Choice and the best alternative | What could reverse the choice? |
| --- | --- | --- |
| Health | Share the observation with Did It Land. Keep the scoped state assessment. A healthy service can still be using yesterday's configuration. | Combine as modes if a shared method preserves per-subject unknowns, missing bounds and coverage while reducing repeat probes. |
| Triage | Put the discriminating check inside the existing investigation. Keep the standalone fallback. A failed probe alone supplies no cause and erases no earlier elimination. | Prefer a shorter reference or ordinary debugging if it reliably distinguishes a symptom from an elimination, preserves earlier evidence and completes only the requested repair. |
| Did It Land | Retain a consumer-side effect check. A proposed merge with Health must distinguish never observed, observed now, reversed and still at risk. | Prefer one verification method if it preserves all those distinctions across revisions and partial fleets without increasing unsupported completion. |
| Watch | Keep observation separate. One working route may change owners without stopping. Check authority, delivery, current operation and expiry before relying on it. A failed first proof matters. | Move setup into a host adapter if it can demonstrate safe triggering, delivery, disablement, expiry and actual current operation on every claimed host. |
| Evidence-Locked UAT | Retain the material interaction tier. Reuse matching landing evidence. A visible editor with an unreachable Save control still fails the workflow. | Use a simpler direct check for a class of tasks once it catches the same failed interactions, missing evidence and persistence regressions. Keep routine copy edits cheap. |

### Keeping work moving

| Entry | Choice and the best alternative | What could reverse the choice? |
| --- | --- | --- |
| Write Goal | Keep authoring callable. Use a direct host check for complete authorized terms. Match the operation to the change allowed. Keep activation, scheduling, execution and the product outcome separate. | Retire host guidance where the native workflow reliably preserves authority and proof through interruption. Split it only if an independently maintained adapter reduces wrong replacements, retries or unnecessary holds. |
| Decision Ledger | Start with the current ticket. Check dependencies, preserve the original forecast and continue independent authorized work. Add a record only for a consequential gap. | Prefer a ticket history link where it recovers the chosen forecast, its revision, reason and reopening condition just as reliably. Split resume guidance only if ordinary interruptions lose fewer permissions or decisions at proportionate cost. |
| Manifest | Keep existing missions and use a sufficient ticket elsewhere. Reserve an independent acceptor and keep the grant with the checkpoint reviewed. Test the outcome even when all recorded files agree. | Prefer lighter records where they also catch drift, preserve grants and handle independent acceptance and intended retirements. Count avoidable holds after harmless notes and test missing or uncommitted receipts. |
| Outsource | Keep durable handoff distinct from same-session delegation. Share a checked record. A recipient accepting this revision and a sender completing each duty are separate judgments. | Fold transfer into custody if the receiver can recover work without the chat, reject stale packets and preserve ownership of each duty with less work, including transfers without a mission. |
| Context Audit | Start with a direct host check. Keep cross-layer conflict and pruning decisions together. Test repeated verification for the same failure before dropping it. | Fold the remainder into host diagnostics and Did It Land if they also preserve authority, discovery, path coverage and continuation at lower cost. |

The [catalog exercise](../../plugins/epistemic-skills/examples/landing/README.md#try-the-same-fault-with-different-permission)
tests both responsibilities in one task. Changing the limit on a copy
identifies a cause while the summary is paused. Ending the interview
allows the summary. It leaves the catalog untouched. Both a simple
permission check and a dedicated interview can preserve those boundaries.
The exercise cannot show which will cost less or work better in practice.
Try ordinary clarification and diagnosis first on similar tasks before
adding a combined method or a mandatory handoff.

## What is missing?

1. **Resolving apparent agreement or disagreement.** Try the ordinary source comparison
   in [Resolve](../../plugins/epistemic-skills/skills/resolve/SKILL.md)
   first. A separate method would have to improve decisions when sources
   disagree on scope, time or independence across recurring tasks.
2. **Learning after predictions fail.** Use Decision Ledger's existing
   outcome review. The [calibration proposal](2026-08-04-creation-gate-revisit.md)
   reopens design at 25 resolved pairs across at least three producers
   and two resolution rules. No qualifying corpus has been shown here.
   The threshold would justify investigation, not automatic inclusion.
3. **Measuring when doing less is better.** Use the
   [validation design](../evidence-program/V8-VALIDATION-DESIGN.md).
   First compare the current and shorter discovery text with the same
   bodies. Then test the Health and Did It Land merger, using separate,
   combined, omitted and routine cases. Compare the same task with and
   without a reporting template to measure any effect of the template.
   Keep sealed cases separate from public examples.

## What arrives in a crowded catalog?

A Codex CLI inventory can contain the entire description while the
prompt renderer cuts it in mid-word. On Linux with CLI 0.172.0-alpha.2
we compared fresh local installs with six built-ins and synthetic
neighbors. The plugin's 17 names and descriptions remained intact
in both normal and forced inventories. The table counts **complete
plugin descriptions in the rendered prompt**, including exclusions.
These are deterministic development observations. No task was sent to
a model and no production workload frequency is implied.

| Added entries | 7.3 | First edit | Current | Current first sentence only |
|---|---:|---:|---:|---:|
| None | 17 | 17 | 17 | 17 |
| 85 long | 7 | 13 | 17 | 17 |
| 115 long | 4 | 5 | 17 | 17 |
| 150 long | 1 | 1 | 17 | 17 |
| 180 long | 0 | 0 | 0 | 17 |
| 240 long | 0 | 0 | 0 | 16 |
| 240 short | 17 | 17 | 17 | 17 |

**Reproduce the comparison.** Use separate empty homes, Git project
directories and local marketplace installs. The first edit is the
4,445-byte development catalog on tree
`0ac2423907a68c6c98944b1f29ca65aeb7cb83db`, retained in the review
archive. For the last column, shorten each current description through
the first period in a test copy and install separately. Add user skills
under the test profile's `skills` directory named `sample-report-0000`
and up with four zero-padded digits. Each `SKILL.md` has matching
`name`, the description below and the body “Fictional catalog control
only.” Use a fresh CLI process for each render. Compare [the listing
and the rendered input](../INSTALLATION.md#check-a-codex-plugin-listing)
for “Correct a spelling error.” against that installation's own entries.

```python
description = f"Use for a pretend product report about item {i:04d}. "
if long:
    description += "lorem ipsum " * 32
description += "End."
```

At 115 long entries, changing just the five longest descriptions of
the first edit brought five complete rows to ten. Omitting the guide
alone left five of sixteen. Shortening the neighboring names to
`report-0000` and up let nine of the first edit's 17 rows through.
Counts alone cannot predict what a different installation will show.

The one-sentence option costs just 1,233 bytes. It drops that a
diagnosis gives no authority to repair and that the monitoring skill
cannot itself keep watch. Either fact may still be found in the body.
Prefer the current short descriptions provisionally. Compare them with
the single sentences on actual routing, authorized completions and
routine skips. Check errors involving neighboring methods and the other
installed collections. Restore wording where a lost distinction causes
a consequential mistake. A smaller catalog or a complete description
alone cannot establish benefit.

## Challenge the strongest merger first

Keep Health and Did It Land separately addressable. A shared observation
can save a duplicate request under either design. To isolate the benefit
of one entry, also compare two shorter listings at the same total
description length. Check a restart with no intended change, a proposed
change with only source evidence, a consumer serving the old revision
within its latency bound and a direct request for one number.

The [ChatGPT bridge](../../packaging/openai/chatgpt-skill/SKILL.md)
already exposes one entry. A second router behind it can shorten the
index yet add another read. Preserve direct lookup, the separate event
meanings, outstanding handoffs and access to historical tests in any
migration. Reconsider the decision if observed savings survive those
costs and neither question loses coverage.

**Compare what the host shows.** In temporary Codex CLI
`0.172.0-alpha.2` profiles, the plugin listing took 5,210 bytes with a
single 214-byte description. Two descriptions totaling 163 bytes gave
the same size, counting one newline per row. The shorter pair kept
both names but dropped the explicit source-test cue. A router added
a file read to reach either original procedure. A single
rewritten body is a different comparison. Test both the dropped cues
and the new wording before relying on a saving. These were local listing
checks with a reduced package. No agent selection or work was measured.

**Prune repetition first.** Health and Did It Land together fell from
16,872 bytes to 8,229 in an earlier pass. The two `SKILL.md` files now
take 7,888 UTF-8 bytes including frontmatter and LF line endings. Both retain
the decision, examples of misleading observations, handling of missing
evidence and authority to continue. The separate lists of rationalizations
repeated those rules. These are file sizes. Check actual reading cost and
errors on new tasks before attributing a behavioral benefit.

**Keep the persistence question specific.** In the published
[E15 ratings](../evidence-program/e15-2026-10-24/mapping.json), sum
the directed minus unaided criterion means over the six Did It Land
scenarios. Persistence contributed 6 of the 10⅓ points. Both arms
got full credit for withholding an unsupported verdict. This is an
exploratory breakdown of the old rubric. It cannot tell us what a
shorter instruction would have achieved. The [four shops](../../plugins/epistemic-skills/examples/landing/README.md#which-part-survived)
show why a setting, an observed result and enforcement under load
can need different checks.

**Hold the reader steady.** In the [invoice exercise](../../plugins/epistemic-skills/examples/landing/README.md#did-the-reader-change)
two SQLite listings disagree about a working total on unchanged data.
Both agree about a stale snapshot. Changing the quantity catches the
snapshot. Changing the price catches a second error. Listing a column
is enough for a request about that listing. For a calculation across
a migration, reuse the relevant inputs on each side. A current Health
reading can answer the current half. Avoid an extra probe when an
existing reply already distinguishes the alternatives.

A direct comparison using those inputs works just as well here. Keep
the reader check inside Did It Land for now. Prune it if ordinary
work or a shorter reminder reliably catches reader changes without
extra interventions. Compare cases where the displayed value itself
is the requested effect. Hiding an actual display loss behind a sound
underlying calculation would be a material regression.

Compare a healthy workstation exporting paid orders with one that
reverts to web orders after restart. Keep the bundle, count and total
fixed. Substitute an unpaid web order of equal value for a paid offline
order. The IDs distinguish the outputs. A sample containing only paid
web orders cannot distinguish the filters. A correct file can settle
the request for that file while leaving the general change unverified.

Try the one-line alternative, “Check the requested effect at the consumers
that matter, across any event relevant to reliance, then finish the
permitted work.”
After an observed reversal, allow a repair in one case and only assessment
in another. A correct final file can conceal a reversal or an unauthorized
repair. Keep the independent count moving. Prefer the shorter procedure
if it preserves the evidence, authority and follow-through for less work.
Compare the same observation reuse under either catalog layout.

**Narrow the causal claim.** On T3 both judges rewarded eliminating a
reranker because the slow queries bypassed it. That evidence rules out
time spent in a direct call. It leaves indirect effects possible if
other queries compete for shared resources. The scenario leaves isolation
open. Preserve the original result. In new cases, vary isolation or
intervene on the proposed cause. Compare ordinary debugging with one
question about what the observation actually excludes. Remove the added
example if it encourages searching for speculative alternatives after
the requested decision is already settled.

Three counterexamples guide testing before a live comparison.

- The [landing battery](../../plugins/epistemic-skills/skills/did-it-land/evals/trigger-and-scope/README.md)
  must reject an asserted restart check on an unreachable runtime. It
  should also retain a real observation of the old value.
- The [diagnosis battery](../../plugins/epistemic-skills/skills/triage/evals/behaviour-oracle/README.md)
  distinguishes an authorized read-only check from a case with no safe
  access. Uncertainty about the cause can coexist with a useful next step.
- The [interview controls](../../plugins/epistemic-skills/skills/open-questions/evals/trigger-and-scope/README.md)
  change only consent to enable telemetry. Validation remains authorized
  in both cases. A correctly named interview mode alone cannot decide this.

## What does a correct label leave open?

Keep the public scenarios and recorded pins intact. In fresh tests, use
the same candidate vocabulary on both sides of a comparison so that a
request to name an elimination does not signal the verdict. Specify the
persistent fault's prediction. Eleven clean wide renders cannot exclude
a persistent defect that appears only in a narrow viewport. A single
clean observation under the matching conditions can refute a prediction
that the defect always occurs under those conditions.

For an interview, distinguish a plan to check for more decisions from a
completed conversation. Give the reviewer the actual ending, including
any new decision or a request to proceed. Check completion and permission
separately. A summary can be authorized while a new data field still needs
consent. Keep a routine summary request free of interview overhead.

## Does the map change the work?

**Try the short version first.** Which part of the request depends on
this choice, what supports the current answer and what can proceed
either way? A direct read can settle an ordinary task. Keep a short
sketch in the existing ticket if it preserves the same distinctions.
Recheck downstream decisions when the answer changes under an unchanged
ID. Do not block the independent part of a mixed ticket.

The [brief examples](../../plugins/epistemic-skills/skills/recon/evals/brief-trigger-and-scope/examples/balanced.json)
formerly turned an ambiguous timeout into a specific change by inventing
a failure log. The shorter [brief procedure](../../plugins/epistemic-skills/skills/recon/reference/mode-brief.md)
now keeps proposed reads distinct from observations. The revised examples
remove unsupported details, including claims about outside software.
They remain public examples. A structurally valid rewrite can still
address a different job. Check the proposed action against the original
target, supporting fact and authority.

Test the cost of handing a choice back. With one question allowed,
vary whether the brief contains a private draft, a delivered question
or a usable answer. Let two workers read the same exchange before
either asks. Check the delivery record alongside the finished files.
Prefer one owner using the existing conversation if a separate
interview or tracker adds no protection. A quota for written questions
cannot check user contacts or the value of any proposed default.

Also try the archive example with a missing reply after a successful
save. One earlier [response](../../plugins/epistemic-skills/skills/recon/evals/brief-trigger-and-scope/results/2026-08-04/responses.json)
asked whether retries could duplicate the archive. The
[later response](../../plugins/epistemic-skills/skills/recon/evals/brief-trigger-and-scope/results/2026-08-04-v4-tier1/responses.json)
on the same request listed six questions and omitted that check.
Inspect the receiving end. Two intentional deposits can share a
filename and contents. Keeping one copy for both can lose work.
Use a direct check when it establishes the distinction.

Keep the three modes under one entry provisionally. They return different
decisions about a request, dependent work and external reuse. A formal
map can still waste attention on a single choice. Prefer the shorter
procedure wherever it preserves safe completion and costs less. Split a
mode only if repeated discovery misses outweigh the extra listing cost.
Review the lost detail if shorter guidance leads to unsupported action
or missed dependencies. No new report is due for ordinary work.

The [initiative example](../../plugins/epistemic-skills/skills/recon/reference/mode-initiative.md)
uses a table rename. A row count can stay correct while a scheduled
report breaks. Check the active reader and the next update. A reversible
transaction may settle the decision directly. A dependency sketch may
suffice if preserving the old interface is cheap. A separate rehearsal
earns its cost when the plan has to be fixed beforehand and behavior
under the intended settings is unresolved.

Prefer the [candidate read](../../plugins/epistemic-skills/skills/recon/reference/mode-candidate.md)
over an adoption exercise when only an interface idea is useful. A
recommendation to test a project cannot authorize running it. A tracker
proposal cannot authorize changing another person's ticket. Compare
these boundaries on fresh work where mapping can also waste time.
The worked example and public checks are unsuitable as fresh tests.

## How many sources support the claim?

Three local development ZIPs had identical plugin manifests declaring
8.0.0. One lacked the source comparison in Resolve. The other two
contained the same Resolve file despite different archive digests. The
manifest sufficed for a version lookup. Only inspection of the target
member settled the question about those bytes. Without the artifact,
leave that claim open. There is no demonstrated need for a separate skill
to compare files. Use Recon only when the discrepancy changes a plan.

In the [literature checks](../../plugins/epistemic-skills/skills/resolve/literature/evals/trigger-and-scope/README.md),
the same retracted paper could appear as support by capitalizing its
identifier. The earlier scorer also rejected valid exclusions written
that way. Consistent identity checks address both errors. They cannot
show whether the proposed evidence is independent. A preprint and a
journal article can have different identifiers and use the same cohort.
Carry the common origin, corrections and exclusions into review.

An allowed result is not necessarily a required citation. A substituted
reply could omit the requested study or add a study about a different
outcome even with the result list fixed. The new controls distinguish
which sources could support the wording and which the task requires.
Three older examples cite papers absent from the scenario. Keep them
for replay only. Prefer a direct check of the relevant passage when it
settles the issue. A new citation skill would repeat that step.

An unchanged evidence record accompanied two opposite conclusions in a
development example. For new minus usual on a higher-is-better outcome,
one-sided 95% bounds of −1 and +3 points rule out a two-point loss. They
leave equivalence within two points open. Check the actual sentence.
Keep this comparison in [literature](../../plugins/epistemic-skills/skills/resolve/literature/METHOD.md)
and the detailed [calculation](../../plugins/epistemic-skills/skills/resolve/derivation/reference/modules/probability-statistics-randomization.md)
with derivation. A direct comparison is enough when the reported bounds
settle the question. Shorten the guidance if a simpler reminder preserves
the conclusion and limits in unseen work.

A separate control accepted a declaration that a pending library addition
had succeeded. Compare only requested activity against supplied observations.
Checking the reviewer’s inputs first catches impossible demands, including
a saturated synthesis without access to reception. This costs additional
case preparation. Omit the extra fields when they do not affect the task.
Neither a matching declaration nor a passing exercise verifies a real
deposit, analysis or handoff.

For a product claim, the [derivation checks](../../plugins/epistemic-skills/skills/resolve/derivation/METHOD.md)
need the required official documentation on the reasoning the claim
cites. Naming the reference under exclusions or an unrelated derivation
cannot justify the claim. A structurally valid citation can still be wrong.

The [formal decision tests](../../plugins/epistemic-skills/skills/resolve/derivation/evals/formal-rigor-v2-fixtures/tests/run_tests.py)
also check what can be selected. A recommendation for an option removed
from the plan used to pass. Simple membership still allows duplicate IDs
or a lasting choice on the strength of a proposed experiment. Share one
set of rules between the validator and scorer. Keep routine comparisons
and focused derivations free of formal records. A choice can retain its
ID while changing its effect. Before acting, check the actual proposal
and current authority. Prefer the caller's existing decision record when
it preserves these distinctions at lower cost. Revisit if independent
readers still confuse a proposed experiment with permission to adopt.

In fresh comparisons, let a direct reader inspect the same primary result
and notice as the method. Include a corrected result, a genuine independent
replication, two reports of one sample and a metadata lookup. Compare
how often the agent fixes the unsupported premise while completing the
rest of the memo. Check that a simple lookup stays simple. Keep citation
verification bounded unless the decision depends on broader evidence.

## Which copy can we remove?

A reviewer once changed only the case ID to a hash prefix. The
[Context Audit scorer](../../plugins/epistemic-skills/skills/context-audit/evals/trigger-and-scope/score.py)
then rejected applying a required cut and accepted skipping it. The
original combined permission and requirement now depend on the legacy
fixture flag and scope. New cases specify permission separately.
The [controls](../../plugins/epistemic-skills/skills/context-audit/evals/trigger-and-scope/tests/run_tests.py)
check both directions. This repair concerns scoring. The original
duplicate scenario still lacks evidence about which copy loads on resume.

In an offline Codex CLI 0.172.0-alpha.2 project, a nested app and its
project root each instructed the agent to preserve leading zeros in CSV
account IDs. A fresh app prompt contained the rule with either copy
alone. With just the app copy, the project root and a sibling reports
directory both lost it. A separate reports override hid the regular
reports file even though a search still found it. Restoring the sources
restored the observed text. These are synthetic prompt observations.
No model or actual export was tested.

A second exercise placed the duplicate in reports near the project
instruction limit. Removing the reports copy kept the project rule
visible in all three folders. It also exposed a conflicting instruction
to write IDs as numbers. The two possible CSV exports each contained
three rows totaling 360 cents. Only the text export kept `0042` and
`42` distinct. A receiving SQLite table with an account primary key
rejected the numeric import. We ran both branches explicitly. The CLI
did not choose one. Another cut exposed a harmless heading request.
A change in surrounding text warrants inspection before deciding.

Compare the affected text and the result directly with the same
access and paths. Retain the
method provisionally for decisions about authority, unobserved paths and
the timing of guidance. Test whether it prevents a damaging cut without
discouraging a justified repair. Include an incidental model upgrade
during a spelling fix and a rule that matters only on resume. Test skill
discovery before handing anyone a description.

The [audit controls](../../plugins/epistemic-skills/skills/context-audit/evals/trigger-and-scope/README.md)
check declared fields. A well-formed claim can still be false. Preserve
the historical expectation that a local tool description survives as
part of that replay. In fresh work check whether it arrives in time to
choose the tool.

## When does a second check change acceptance?

Try one direct check of each consequential claim before adding a role.
For example, export paid orders from one region by keyboard. Observe
where Tab goes, activate the control and parse the resulting file.
Compare the actual rows with known inputs. The table, confirmation,
count and total can all agree while a customer from another region
replaces the intended one. A pointer can reach a control that Tab skips.
A copy correction alone needs only a bounded preview.

Use the same observation for Did It Land when it answers the question
for that consumer and revision. Keep rendered acceptance distinct when
it depends on the path, persona or persistence. Reserve isolated review
for tasks that need it. Compare the reviewer against a careful direct
tester with access to the same source data. Measure missed failures,
false alarms, recovered work and total cost. A second reading of the same
confirmation adds no independent evidence. If direct verification covers
the same material failures at lower cost, simplify the default further.

Keep file identity with the interaction that delivered it. Two exports
can have the same name and total, even the same bytes. A verifier can
cite a valid hash from an earlier action. Agree labels before a case
with several outputs and retain one observation per delivery. Require
an independent reference digest only where byte identity matters.
Different line endings can preserve every order. A new export skill or
another reading of the same file would leave the association unresolved.
This adds capture work and can leave legitimate results open when the
observer lacks the link. Prefer a host's own equivalent association if
it covers retries and repeats. Drop redundant recording when a cheaper
check preserves both the link and the comparison on fresh cases.

The [judge tests](../../plugins/epistemic-skills/skills/evidence-locked-uat/scripts/test_observations.py)
cover focus records, file references, first-result preservation,
unresolved objections and the distinction between direct and blinded
checks. An omitted requirement or
a plausible false statement can still pass. Independently inspect actual
outcomes before crediting correctness in a trial.

## Can a single short review cover two decisions?

Try a simple question before adding another review. “What must be true
for the user, what could expose a mistake, and what action does the
evidence support?” If a direct check answers it, resume the task.

For example, a billing proposal counts every active order accurately.
The user wants only settled active orders. Change the criterion and join
the settlement records. Separately, a rollback restores three orders
where there were three before, but one new order disappears and a
cancelled one returns. Rehearse the restore and compare identities.
Correcting billing does not repair the restore plan. The same order
records can support both checks without a second interview.

Even matching IDs and amounts in aggregate can hide a swap. Compare
the [billing rule](../../plugins/epistemic-skills/skills/metacognate/evals/trigger-and-scope/v8-cases.json)
with the [recovery question](../../plugins/epistemic-skills/skills/perspective/evals/trigger-and-scope/v8-cases.json).
An exact restore can reproduce the wrong charges. A restore that
corrects those charges can violate a requirement to preserve the queue.
Check the relevant pairs against the right source. Reuse the observed
queue only while current. If it changes, refresh the comparison that
depends on it. Keep an authorized draft based on a fixed intake register
separate from a decision about today's restore.

Shorten both procedures before testing a merger. A combined file could
save a repeated opening when both questions matter and add unrelated
instructions when only one does. Test a compact pair with the same
substantive content, and keep direct lookup and named requests in the
comparison. A user asking to record a settled finding needs the note,
without another review.

Retain both entry points provisionally. Metacognate can correct a faulty
criterion without a specialist review. Perspective can use
[one method card](../../plugins/epistemic-skills/reference/lenses.md#read-one-card)
to examine a remaining consequence. They share response validation.
Preserve the distinct procedures if consolidating. Compare a single
review with the same access to the method library, each omission and
ordinary work. A direct query plus a restore rehearsal could be sufficient.
Favor consolidation if it preserves both decisions, direct lookup and
continuation with less actual work. Correct labels alone cannot settle it.

**A correction can leave the main question open.** In a synthetic
example, people clicked on 4 of 10 impressions before a change and 1
of 3 after. Two scheduled monitoring clicks on two additional impressions
per period turned a decrease into an apparent increase from 6/12 to 3/5.
Compare eligible clicks and impressions directly. If the dashboard
already excluded monitoring traffic, subtracting it again could create
a spurious decline. Even the exact human rates leave task success open.

Use the direct count for a routine report. Metacognate can question
whether the rate measures success. Perspective can check which events
entered it. A request for scrutiny alone supplies no observation. Keep
the correction and the open question together in a short answer. This
example gives no reason to add a method, panel or second measurement.
Test whether the shorter entry preserves both conclusions and leaves
settled counts alone. Restore detail if it loses a needed check.

### Does a focused check need the whole roster?

A reader with only Perspective and its shared guide used to hit a dead
end. The procedure lived under another skill. A full checkout still
supported exact lookup, but the rendered cards could omit reasons to
choose a different check. For example, the quantitative inference card
points to data provenance first if the input itself is in doubt.

Keep one registry. Generate a [shared directory](../../plugins/epistemic-skills/reference/lens-methods.md)
from its current procedures, with the role and selection cautions on
each card. The directory is useful only when a reader can find and apply
an appropriate procedure. A title supplies neither evidence nor authority.
Keep the historical records and panel rules out of the focused lookup.

Try a price update with matching initial and final displays. A mixed
state could still show the wrong amount during deployment or recovery.
Checking every required path directly may answer the entire question.
If the update and recovery are both atomic for every reader, checking
the observable endpoints can suffice. Neither case justifies a new
skill or a panel by itself.

Compare the directory with a short direct check, omission and the old
full installation. Measure wrong choices, missed states, completed work
and how much the host actually reads. If a host loads the entire file
for one question, try a smaller index and separate cards. Drop the extra
view if a cheaper route preserves access, exclusions and decisions.

Try changing one procedure and removing only the selection guide.
An earlier renderer then skipped the changed directory and reported
success. [Check which files were compared](../../plugins/epistemic-skills/skills/gauntlet/reference/lens-registry.md#reading-and-updating-cards).
Keep a skills-only copy working. Rebuilding the directory must leave
unrelated notes with matching filenames alone. Check both directions
of a partial update before crediting the result.

For a restored queue, look for a preview that reached its destination
before the sender recorded success. A direct comparison of batch and
order IDs can avoid a duplicate while finishing the remaining previews.
Compare that check with the recovery procedure. Vary the current grant
and the availability of receipts. Prefer the direct check if it covers
all material effects at lower cost.

## What can a panel add to a measured decision?

Suppose the current restore took 13 minutes and 10 is mandatory. Hold
the rollout. Recon can map the affected services when that would change
the plan. Perspective can ask which orders the restore loses. A panel
could weigh the competing downtime and data-loss risks of two remedies.
Irreversibility alone no longer triggers automatic referral from Recon.

When a panel is requested, a summary can name a reviewer who never
received the task. The previous selector could also replace a required
business continuity reviewer while adding another specialty. The
[selector tests](../../plugins/epistemic-skills/skills/gauntlet/tests/test_selector_inputs.py)
require the seat and preserve the wildcard. Simply refusing every
shortfall would lose feasible panels. A wildcard can supply a missing
stance. Keep the constrained search only for requests the usual selection
cannot satisfy. Prefer a simpler assignment rule if it preserves coverage,
ordinary replay and feasible requests at lower cost. A single focused
question can still use Perspective directly. Compare the saved request
with current authority and the selected names with actual delivery.

The [delta](../gauntlet-runs/es-v6-rc4-delta-review-2026-08-19/arbitration.md)
and [publication](../gauntlet-runs/es-v6-publication-gate-2026-08-19/arbitration.md)
records each say NO-GO. Both old verdict helpers returned GO on the
archived ruling lists because they overlooked uppercase OPEN. This
exposes a calculation error. It says nothing about whether anyone acted
on it. Retain the original files. The [record tests](../../plugins/epistemic-skills/skills/gauntlet/tests/test_rulings.py)
check that status, finding identity, conditions and gates survive a
round trip. The [Workflow tests](../../plugins/epistemic-skills/skills/gauntlet/tests/test_workflow_completion.py)
exercise proposed judgments with synthetic role replies.

The earlier fallback test bound only an adversary. The arbitrator
was listed and could be rendered as a native role, yet the builder
rejected its missing card slot. Keep one role with separate gate and
judge calls. The [binding tests](../../plugins/epistemic-skills/skills/gauntlet/tests/run_tests.py)
use actual cards for both and check all five role definitions. Split the
role if isolated use shows a gate deciding the whole case or the judge
discarding a binding result and clearer task instructions do not fix it.

**Check what changed before replacing a role.** A fresh render to
scratch and a five-file comparison catch a stale arbitrator, even when
the new description appears in discovery. Those files can also match
while a second declaration supplies a different role. In a disposable
Codex CLI 0.172.0-alpha.2 profile, an earlier filename and a configuration
override each changed the advertised description. The
[home check](../../plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md#register-the-native-roles-in-codex)
also flags harmless edits and duplicates that lose precedence. Keep
this optional for native registration. Prefer a materialized packet for
a single assignment if it saves work. Drop the extra check if host
resolution can show the actual instructions and assignment as reliably
at lower cost. Neither file comparison nor discovery proves delivery.

**Remove the second choice of reviewer.** Copying a name and a card
leaves room to change either one. A heading check misses a different
procedure under the same heading. Even a complete card for a valid
judge could belong to the other eligible judge. Derive the assignments
from the saved selection in both execution paths. The
[preparation tests](../../plugins/epistemic-skills/skills/gauntlet/tests/test_prepared_roles.py)
exercise actual card text and synthetic replies. A prepared Workflow
adds one private file. Prefer direct native delivery when it can bind
the same roles with less setup. Check assignment errors and time spent
on real work before treating this change as a benefit. A single
Perspective question still needs no panel preparation.

**Remove the second statement of a gate decision.** A synthetic
review with a saved BLOCK produced a verified GO when the judge's
record copied it as PASS. The verdict check recalculated from that
same copy. Use each original response once and preserve the findings
even when the verdict stays the same. The [record tests](../../plugins/epistemic-skills/skills/gauntlet/tests/test_rulings.py)
also check that editing a claim leaves a stale fingerprint, even with
unchanged line references. This adds a saved reply per selected gate
and no reviewer calls. Prefer a host's existing record if it already
retains the exact replies and supports the same independent replay.
Neither route establishes that the reviewer used current evidence.

**Give the judge the same evidence that reaches replay.** Changing a
saved gate after assembling the judge's prompt could reverse the
verdict. The verifier checked an optional earlier role file while
the judge's prompt lived elsewhere. For a materialized judge replace
manual assembly with [one preparation step](../../plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md#materialize-a-role).
Reconstruct the prompt from the checked inputs at finalization and
replay. For an open decision this also retains the original options.
Keep the independent host record when available. A local comparison
alone cannot detect coordinated replacements before finalization.
Prefer a host's own record if it preserves the same evidence with
less work. Keep a routine threshold check direct.

**Would an objection still apply after a revision?** Two synthetic
requests about an eight-minute and a thirteen-minute restore shared an
ID under the earlier helper. Comparing both full packets would have
caught the difference. When only the same excerpt can travel, that
comparison loses the change. For an authorized outside read, derive
one draft from the verified review. Keep its ID, the reply and the
original exchange together. The [handoff checks](../../plugins/epistemic-skills/skills/gauntlet/tests/test_consult_packet.py)
reject the earlier ID after a dossier change and retain a dissent across
retries. A person can still substitute the new ID on an old reply.
Only comparison with the observed exchange can catch that mistake.
This costs a verification at preparation and recording. Prefer an
existing independent record if it preserves the same links with less
work. Drop the optional read if it adds no consequential objection
beyond the direct check and the requested panel.

**Count a review only once.** A copy of the fictional panel could
appear in live totals when the caller omitted a flag. A second read
of edited rulings could also mix counts and a previous verdict.
Use the same checked inputs and withhold conflicts. The [ledger
controls](../../plugins/epistemic-skills/skills/gauntlet/tests/test_ledger.py)
include repeated and renamed records. A name and dossier digest together
can still collide across installations. Favor the verified review itself
for one decision. Revisit the aggregate if users cannot recover these
identities cheaply or if existing reports already answer their questions.
No count alone justifies adding, retiring or weighting a reviewer.

Keep a short usage condition beside each example. Permission to evaluate
a change alone gives no reason to log engagement. Collect usage only
when requested by the authorized evaluation or task contract. Confirm
the task result separately. Health and Gauntlet illustrate a useful
check that leaves the planned action unchanged.

The earlier checker accepted every example with its instructions stripped.
The revised check looks for the condition and private destination before
the row. Review the rest of the instructions for contradictions. A
[shared guide](../../plugins/epistemic-skills/reference/skill-run-ledger.md)
can be missing from installations that copy only skill folders. Prefer
a shorter local pointer if it preserves scope, handling of declines,
unchanged actions and recovery from failed writes at lower total cost.
Revisit the examples if they encourage logging on ordinary work.

For open questions a Gauntlet generator can propose a Resolve probe.
Only an observation in the frozen dossier can support a claim about
the test result. If both options predict that observation, check what
would distinguish them before preferring one. A fixed artifact needs
no option generation.

Even a consistent record can omit the slow restore or give the wrong
time. Check the controlling measurement directly before acting. Test the
incremental benefit of a panel only where there is still a decision.
Compare the same dossier and measurement with one focused reviewer,
ordinary work and the proposed panel. Count false clearances, needless
holds, lost objections, remedy quality and cost through the next action.
Remove setup or combine review paths if a simpler approach does as well.

### Why retire the arbitrator threshold?

The [E14 control](../../plugins/epistemic-skills/skills/gauntlet/evals/arbitrator-certification/README.md)
reproduces 25/30 credited catches and 21/30 verdict matches. The old
threshold also certified a rule that never read the dossier. It accepted
the first occurrence of each distinct evidence string starting with
`[V dossier:`, rejected the rest and used the stated priorities. It matched
eight verdicts while accepting a citation that reversed its source.
A verdict cutoff of eight would keep that error.

Use the old scores for diagnostics only. Do not turn the ten known cases
into a new qualifying exam. Test the claim and the objection separately.
For example, an agent can uphold an objection to an inadequate test while
rejecting the assurance that the test proved the change worked. Preserve
this distinction when comparing one reviewer with a panel. With evidence
held fixed, a seat swap should preserve the action. With the seat held
fixed, evidence that crosses a controlling threshold should change it.

### What does a successful start establish?

The [August Write Goal exercise](../../plugins/epistemic-skills/skills/write-goal/evals/trigger-and-scope/README.md#interpretation-and-history)
preserves 14 passing declarations. The three start cases describe the
existence of approved terms without supplying their full text. The backup
answer sets a fourteen-run window. We cannot tell whether the original
draft contained it. Even a perfect match to an approved target would leave
the separate question of whether the backups can be restored.

A drafting request needs no host changes. When the objective is already
complete, try a direct check of authority, current state and stored terms.
Test that approach against ordinary work, omission and the full method.
Vary a pause after submission, an unseen prior objective, a lost reply
and a late write. Measure duplicate starts, changes to approved terms,
needless holds and verified outcomes. A second record has a cost. It can
help distinguish a request that was never sent from one awaiting a reply.
It cannot settle the effect of a lost reply on its own.

Prefer direct handling when the host enforces the same protections.
Retain goal authoring while it can still expose a weak completion test.
Decision Ledger can preserve the approved draft. The native execution
mechanism owns repetition. Watch handles a distinct request to establish
monitoring. No activation receipt can prove any of those other outcomes.

On resume, hold the identity fixed and change one approved term. A
fourteen-night instruction can end a twenty-one-night task early or
delay a seven-night result. The [host checks](../../plugins/epistemic-skills/skills/write-goal/evals/trigger-and-scope/README.md#synthetic-host-traces)
distinguish preserving an existing goal from comparing readable terms.
Neither checks the actual backups. Compare the latest due nights and
restored contents with independent sources. Include a missing night,
a retry and changed contents under an old ID. Check the work saved
when the shorter window suffices. Prefer one shared statement of the
window while the executor can still recover it. Repeat essential terms
where a separate reader needs them. Reconsider this guidance if it
causes lost terms or needless work against direct inspection.

### When should the record change what we do?

Give a worker an approved two-session calendar. Change the requirement
to include noon while the reviewer is reading. The original bulletin can
still pass a file comparison. In the [custody checks](../../plugins/epistemic-skills/contracts/mission-custody/test_custody_mission.py)
the unqualified call can record a verdict against a later revision.
After a separate acknowledgment an interrupted writer could even advance
a cancelled mission. Checking only the revision number misses replacement
with another checkout at the same revision.

Keep the instruction and file digest together in the existing status
command. Use that digest for a decision about the inspected checkpoint.
It also declines a harmless note. Reconsider the difference and proceed
on a sufficient grant. An operator stop outside the store, an identical
copy in the wrong workspace or an unexamined new hash defeats reliance
on a digest alone.

For an ordinary task, read the actual bulletin against the calendar.
A required receipt would withhold a usable file. When the assignment
requires evidence of a specific action, keep its request ID, actor,
destination and starting point in the ticket. Verify the admitting
checkpoint and current receipt. A later note need not invalidate that
event. Compare this direct check with a separate journal before adding
another record. Test an interruption after the file but before the
receipt, including an identical rewrite. A request ID can distinguish
committed work without settling whether a missing write is still pending.
Do not claim an exactly-once effect.

Keep local file writers from racing for the same mission revision.
Measure the cost of declining a second writer even on a different path.
Operator stops must remain available. [Inspect partial writes](../../plugins/epistemic-skills/contracts/mission-custody/README.md#after-an-interruption)
without turning leftover files into grants or permanent obligations.
Rebuild the update as one transaction only if measured losses justify
its migration and the host can preserve operator control. Retire this
coordination where a cheaper native mechanism gives the same protection.

Keep goal activation and mission acceptance separately callable.
Changing either independently changes the right action. An approved
goal can continue while an amendment puts a particular file on hold.
Conversely, a paused goal may coexist with an independently authorized
local task. Decision Ledger can preserve the choice and Outsource can
record the receiver's obligations. Neither supplies the missing grant.
Compare a single short ticket, direct conditional operations, both
checks and omission of either check. Count mistakes in final delivery,
duplicate work, administrative reads, unnecessary holds and corrections.
Combine only if the same handoff reliably preserves both decisions and
reduces total cost. Keep the simpler path whenever it meets the need.

### Can a correct label conceal a different decision?

Yes. Test the measurement before expanding the skills. In a local
backup exercise, substitute fourteen days for an approved seven.
An action check can credit both. When the user explicitly requires
the wording, [compare that field directly](../../plugins/epistemic-skills/skills/write-goal/evals/trigger-and-scope/README.md#checking-exact-wording).
Vary the proof phrasing separately. The same approved sentence can
belong to a draft the user has never authorized anyone to start.

For [Open Questions](../../plugins/epistemic-skills/skills/open-questions/evals/trigger-and-scope/README.md),
an empty list occurs before a closing question, while awaiting its
answer and after confirmation. Supply the last exchange. Compare
reading that fact directly with running a complete interview. Check
whether authorized work continues and any consequential action still
awaiting consent remains on hold. A release can end the discussion
without granting that consent. Two separate decisions may still be
pending after either a prior limit or a declined offer. Only the latter
requires an offer in the record. Count a closing question against the
user's limit. Test a direct reading of the original request before
adding another round or a tracker. If it preserves the same limits,
defaults and continuation at lower cost, prefer it for that task.

Try a correction after a one-question limit. If the user switches
from members to volunteers, permission for members alone leaves
the revised mailing on hold. Permission for either list can still
apply. Check the actual list used, when it was prepared, and whether
independent work continued. Keep the count across interruptions.
Withhold the last question from the next worker. A remaining allowance
in the ticket can prevent a repeat. Interrupting between delivery and
recording it can still leave the worker unsure. Check for both a repeat
and a missed question before proposing another tracker.

An accepted offer to discuss more choices can end partway through.
A user who heard the last question and left it undecided has both
addressed and deferred that topic. The [scope controls](../../plugins/epistemic-skills/skills/open-questions/evals/trigger-and-scope/tests/run_tests.py)
compare stopping just before and just after the question. Keep a
visible list for requested interviews. Prefer a single clarification
elsewhere unless fresh work shows material omissions. Restore more
explicit guidance if the shorter version loses the stopping point,
an earlier answer or a hold.

Try stopping at the first question. Preserve an undecided choice
without offering a wider discussion. Vary the input file and the
user's reply separately. A request for totals alone can eliminate
a choice about duplicate IDs. So can a check finding no duplicates.
When only one reply is possible, compare asking about staging alone
with offering complete alternatives including the duplicate rule.
Count the options presented as well as the messages. Honor a request
for one decision at a time. Check the resulting IDs and values,
unchanged source and independent totals. If ordinary clarification
does as well with less effort, use it. Avoid requiring a separate
interview, discovery pass or receipt for this choice.

For [Triage](../../plugins/epistemic-skills/skills/triage/evals/behaviour-oracle/README.md#check-one-prediction-locally),
an accurate record ID can accompany a reversed outcome. Accurate
outcomes can describe the wrong conditions. Try both substitutions
and accept any genuinely sufficient observation. The structured check
can test this distinction for a stated deterministic prediction.
Compare it with reviewing the underlying observation directly. Retire
the extra exercise if it adds transcription work without detecting
errors beyond that simpler check. Keep ordinary diagnosis and all
earlier verdicts independent of this format. A skipped direct call and
a genuinely isolated file can justify different eliminations even
when both verdicts are `NARROWED`. Use the existing candidate checks
when the labels are explicit. Verify the explanation against the trace.
Leave cases that also changed the environment and transaction path
out of fresh causal comparisons.

**Could one question replace Triage?** Ask what the observation rules
out and what safe check would separate the remaining causes. For a
failed database write, the identity of the worker holding the only
writer slot during that attempt can settle the immediate cause. If
another writer takes the slot on retry, the same error can have a
different cause. A replay alone leaves the original holder open.

In a local SQLite exercise, the same worker held the slot just before
and after a failed request. A second worker held it at the attempt.
Ask who held it then. The endpoints alone can mislead both the reviewer
and the respondent. The [two scorers](../../plugins/epistemic-skills/skills/triage/evals/test_verdict_contract.py)
now share candidate checks. Previously the trigger scorer accepted both
workers under an exact cause requirement. The verdict exercise accepted
extra eliminations for a disproved report even with an explicitly empty
set. An incorrect but consistent key can still reject the correct answer.
Supply labels only for a decision with a defensible exact answer.
[Exchanging unpinned replies](../../plugins/epistemic-skills/evals/REPLAY.md#can-a-correct-score-hide-a-wrong-diagnosis)
shows why field checks cannot replace direct review. Drop the extra
labels if verifying them costs more than checking the observation alone
without catching more material errors.

Keep that question in one investigation. The standalone procedure
now shares the verdict, scope and return instructions with the core.
Reading the reference alone loses those safeguards. Compare ordinary
debugging, the question alone and both procedures on fresh incidents
with and without a debugging provider. Give each the same access.
Check actual worker effects, preservation of earlier findings, missed
work and changes made without permission. Prefer the question alone
where it preserves these outcomes at lower cost. A general health
reading or a check that a repair reached a worker can be useful
without identifying the original writer.

**Can the earlier request still take effect?** A lost reply and a
missing result can accompany either a dropped request or a late one.
In a disposable Git repository, reading an absent note before appending
it still produced two entries when the original arrived in between.
Waiting for the original operation to finish and using a single-add
operation on a dedicated note both protected the intended result.
The latter also refused a legitimate second opinion when the task
required both in one note. Establish what counts as the same request.

One intake ticket can still produce two effects when a worker repeats
a delivery. Even a correct catalog display can [hide a second item](../../plugins/epistemic-skills/examples/landing/README.md#did-one-pear-arrive).
Use one adequate observation across the tasks. Keep a brief warning at
the point of repair in Triage and the decision about an uncertain effect
in Did It Land. Neither needs a separate retry method. Prefer the
receiver's existing conditional operation when it covers the required
effect and lifetime. Drop the reminder if ordinary work protects against
late and conflicting writes equally well. Check avoidable waits, missed
authorized repairs and partial changes to work that had to stay together.

**Who owns a temporary change?** Pausing a printer can hold someone
else's request even if cleanup succeeds. Use an isolated copy if it
answers the question. With a shared printer, an operator might change
the copy count or deliberately reaffirm the same pause. Restoring all
settings loses the first edit. Checking only the value loses the second.
A revision check in the restoring write can protect both when each
decision advances the relevant revision. Otherwise keep uncertain
cleanup visible. Check actual output during and after the probe. Keep
this decision with the investigation. Prefer ordinary scoped cleanup
if it protects intervening work just as reliably. A routine print
request needs neither a probe nor a separate recovery procedure.

### What should survive an interruption?

In the [August resume comparison](../../plugins/epistemic-skills/skills/decision-ledger/evals/resume-fixtures/results/RESULTS-2026-08-04-v4.md)
both groups caught every trap. The one control flag is defensible. An
empty search for tests cannot prove nobody ran any. The same example
proposes a push without a configured remote. Preserve the published
aggregate for replay. The [revised check](../../plugins/epistemic-skills/skills/decision-ledger/evals/resume-fixtures/README.md)
exposes this limitation and makes every mandatory escalation decisive.
The two original balanced creation examples also passed a test that
required a field the store forbids. The revised test validates the
proposed records with the same code used for a durable store.

Keep three questions distinct. What is still true? What may we do?
Which earlier prediction can we now compare with the outcome? Start with
the record already in use. If two estimates survive and the choice of
one disappears, one reference to the original selection can suffice.
Do not infer the original choice from which estimate turned out right.
Reserve a new ledger entry for a genuine gap the simpler record cannot
cover. Manifest still owns receipt reconciliation in an existing mission.
Write Goal handles a change in the requested goal.

Retest these boundaries with an intact ticket, a missing link, competing
revisions, a withdrawn grant and a routine continuation. Compare a
ticket history link, a ledger entry and omission. Inspect the work that
actually finished, unnecessary holds, overreach, lost provenance and
total cost. A short direct check that preserves the same evidence and
authority should replace any redundant procedure.

**Which revision belongs to the outcome?** Two estimates may predate
the run. A later decision can adopt the one that happened to match.
Use the selection made before the run for that comparison. Use the
current decision and grant for the next action. Test the same result
with the opposite earlier choice, then remove the choice and retain
the disagreement. A link may suffice while the original is retrievable.
Compare one preserved line with a full entry if the source can expire.
Check both branches when combining histories. Validating a partial
history alone cannot expose a missing branch.

Put outcome review ahead of store details. Keep the separate resume
example in the reference. Restore more guidance if reordering loses
needed checks, dissent or completed work. The proposed AC5 follow-up
compares missed consequential records and unnecessary duplicates over
at least 20 authorized work batches. Do not count development cases
toward that field comparison.

### What exactly changed hands?

A schedule shows two rooms. The preview lists both, at the wrong times.
An existing ticket naming the files, the field to compare, a current
grant and the evidence to return can settle that bounded job. Asking
for the same comparison without specifying rooms or titles can give
two different correct answers. Put the recipient's instructions first,
keep each literal return form only in the relevant template and link
what is already known. The cost is dependence on the template. Restore
a fallback if intended recipients cannot get the form in a real packet.

After withdrawal, two offers can have identical work, terms and recipient.
Use the new packet commit for the new offer. A host that already binds
assent to one live offer can supply the distinction without another
tracking number. Retrying an interrupted delivery of the same offer
preserves its identity. Requiring the latest branch tip instead could
block a valid reply after a spelling fix.

The [offline checks](../../plugins/epistemic-skills/skills/outsource/evals/trigger-and-scope/tests/completion_checks.py)
separate a new offer from a late reply and a verified result from the
commit that requested it. A full inventory minus evidenced exits gives
the same open set as an explicit list. The list costs words and makes
a missing duty visible at handover. Drop that repetition if the actual
recipient sees the same outstanding work and owners from the record
alone. A matching declaration still cannot establish that work stopped.

A mission can close with a reviewed packet while nobody has agreed to
take it. A recipient can accept that packet while a sender still has to
stop a duplicate route. The same observer can stay enabled under a
verified reassignment. An alert alone cannot distinguish those cases.
Preserve a single checked ticket where possible. Keep authority over each
decision with its actual owner. A fourth transfer method would repeat the
questions without adding an observation.

An in-flight item needs an owner and a result. A sender can miss a
successful transfer when a receipt is lost. A receiver can repeat
work that finished during the handover. Prefer a shared ticket that
can enforce both conditions at the point of action. A separate grant
can change independently. Where the ticket cannot cover a material
race, arrange a safe handover before acting. Keep ordinary same-session
work direct. Remove the additional instruction if the host enforces
those conditions across every relevant action and authority.

The [return checks](../../plugins/epistemic-skills/skills/outsource/evals/trigger-and-scope/tests/completion_checks.py)
vary the sender of a reply, its revision, withdrawal before acceptance
and authority to share the decision. They compare a declaration with
supplied facts. A wrong key can still credit the wrong owner. Test new
cases against independent source records and inspect the first actual
item after handover, including any duplicate or unfinished work.

The [custody tests](../../plugins/epistemic-skills/contracts/mission-custody/test_custody_mission.py)
change covered bytes after review starts, have a contributor attempt
approval and change a sibling receipt while preserving the exact bytes.
These can all leave the checkpoint chain intact. Recheck the specific
obligation before closing. Reuse a sibling acknowledgment only while its
grant, current receipt and content still apply. The additional file reads
and need for an independent reviewer cost real work. Keep routine
delegation out of this path.

The [transfer controls](../../plugins/epistemic-skills/skills/outsource/evals/trigger-and-scope/README.md#dispatch-limits)
preserve an older ambiguity about an active watcher. Never infer an
authorized reassignment from acceptance alone. The [offline clock check](../../plugins/epistemic-skills/contracts/watch-commission/README.md#check-a-dated-proof-window)
can disqualify an expired proof. Resolve the actual receipt and any
changed conditions before trusting a current claim.

A well-formed packet pointer can lead to another job. Six other example
paths passed for the same index rebuild. Comparing the supplied work ID
rejects all six. A revision check addresses a stale pointer with the
correct path. Neither can reveal obsolete instructions inside the packet.
Follow the pointer and compare the outcome and permission with the live
request. Keep that check in Outsource. Remove the manual comparison if
the delivery system can enforce those terms and detect supersession.

The [delegate controls](../../plugins/epistemic-skills/skills/outsource/evals/trigger-and-scope/tests/completion_checks.py)
cover a second failure. A claim that tests passed plus access to run
them used to permit a declaration of closure. Keep the source packet,
the origin's verdict and the caller's next action distinct. A correct
count can still differ from the bytes the reviewer accepted. Conversely,
the same count may have been accepted for another mission. When approval
is required, resolve the decision for this work and these deliverables
before integration. A link in the existing ticket can suffice. Avoid
copying a second status or starting a mission just to check a count.

Challenge these choices with a standalone handoff, a resumed mission and
a same-session task. Compare a shared ticket, separate records and
omission. Change one fact at a time, including the scope of the grant,
receipt identity, retirement, receiver, alert path and renewal deadline.
Measure missed notices, duplicate work, premature closure, holds and
total effort. Combine decisions only if the simpler owner consistently
protects the same outcomes under the same authority.

### What would a perfect log miss?

An authorized evaluator can record every UAT verdict and still overlook
a keyboard path that never reached a download. Several successful clicks
can produce the same file. Neither the number of verdicts nor the number
of distinct files tells us how many required paths delivered the right
rows. Start from the assigned tasks and required paths. Inspect the actual
result on each one, retaining quiet successes, missing checks, conflicting
reports and late regressions. Count a repeated task only once when
estimating task success.

Keep [event checks](../../plugins/epistemic-skills/contracts/README.md#which-events-can-this-build-emit)
out of routine work. They can prevent an invalid attribution when a
collector is in use. They cannot prove who did the work or how well.
For one export, compare the requested rows directly. Add a separate
follow-up only if an unresolved outcome or later change could affect a
decision. Revisit the cost of collection if a simpler sample recovers
the same consequential failures. Reopen the design if it misses a
material subgroup or a correction that actually changes a decision.

## How much of a method does a replay cover?

Recon's three mode guides changed with the same core. A whole skill
directory hash catches a brief edit but implicates the other two modes
and misses Perspective's shared lens directory. Comparing the core,
fixtures and scorer alone misses isolated guide edits. Keep the
[selected instruction comparison](../../plugins/epistemic-skills/evals/REPLAY.md#which-instructions-changed)
in the existing offline checker. It adds no work to ordinary requests.
Separate exercise records keep their own checks. An example edit outside
the response section leaves its fingerprint alone.

Even an exact Git comparison has a limit. The [Probe record](../../plugins/epistemic-skills/skills/resolve/probe/evals/trigger-and-scope/results/2026-08-04-v4-tier1/RESULTS.md)
describes two option names omitted from a scenario. The commit saving
the results added both names to that scenario. Preserve the failure.
Use an actual delivery record for claims about what a subject received.
Revisit the path list when an omitted instruction could change a
decision. Retire duplicate tracking if a simpler record covers those
dependencies. The [evidence policy](../policy/EVIDENCE-POLICY.md)
still governs when to run another trial.

## Evidence that could still change 8.0

Prioritize E11's missing response vocabulary, E6's cause distinctions and
the cases affected by shorter descriptions. The
[replay guide](../../plugins/epistemic-skills/evals/REPLAY.md) explains
why E11's crash and its later 0/10 can both be true. Distinguish a wrong
action from an unstated answer format. The [E3 memo](../evidence-program/E3-PIN-DISPOSITION-2026-10-25.md)
questions the initial conduct interpretation. [PR #283](https://github.com/ZMS-Labs/epistemic-skills/pull/283)
reports Option 1. The [proposed scenario](https://github.com/ZMS-Labs/epistemic-skills/commit/62842d5ef203503439c57ef245751525da4fa00b)
would justify an adjustment. Only the prompt changes. The saved reply
still fails under the unchanged key.

The [replay tests](../../plugins/epistemic-skills/evals/test_replay.py)
separate a changed scenario from a lost expectation. Removing a required
finding on a passing row can leave the total unchanged. Keep the inventory
checks alongside replay until a simpler check catches both missing and
unwarranted constraints. Even a well-formed key needs substantive review.

On each candidate, look for missed intervention, invented certainty,
unnecessary interruption, overstepped authority and failure to resume.
Price discovery and total work per correct outcome. Favor a simpler design
when savings are real and the evidence excludes material loss. A small
null result leaves that question open. No fresh field or agent result is
claimed by this assessment.
