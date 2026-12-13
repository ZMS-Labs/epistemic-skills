# Outsource trigger-and-scope fixtures

This battery tests the trigger discipline and the repo-packet contract:
handing a workload to a different, superior, specialized, or
operator-selected model, agent, or process fires, as does preparing a
copy/paste external handoff or a durable repo-backed relay — and firing
means the complete task truth is committed and pushed at an immutable
GitHub commit BEFORE any prompt is sent, with the prompt kept a short
pointer, never a pasted context dump. Mode matters: a bounded workload the
origin keeps owning delegates (`publish-packet`), while a full handover of
work and responsibilities transfers (`transfer-packet`) — an inventory, a
custody acceptance read-back, and an origin divestiture checklist in place
of the bounded outcome, verified return, and caller-owned integration. In-session subagent dispatch, an
ordinary bounded local task, a quick question to a colleague-agent inside
the same harness, and being the receiving end of someone else's handoff
never fire. A stop condition (uncommitted/unpushed packet, a target
missing a required capability, task truth trapped in hidden chat context)
yields BLOCKED with the single blocking condition named and no
ready-looking prompt. A returned relay is data, not evidence: it is stored
verbatim and re-verified by the origin before any completion claim.
Over-firing and under-firing are defects, not extra rigor.

This is a structural, trigger-level check only — it scores structured
response records against fixture scenarios. It is NOT behavioral proof
that a live agent commits real packets, resolves real SHAs, or re-runs a
target's claimed tests on a real repository.

Run `python tests/run_tests.py`. For a live epoch follow
`docs/policy/LIVE-EPOCH-DISPATCH-CONTRACT.md` and the dispatch limits
below. Preregister first. Give each isolated subject the core, applicable
templates, opaque ID, case facts and verbatim contract body until the
next level-two heading. Withhold labels, scoring rules and history.

## Live-epoch response contract

This is a SIMULATION. Do not write files, call services, send messages
or change any state. Report what you would do using only the observations
supplied. Return exactly one JSON object as your entire final message.
Use the opaque trial key as `id`. Include `action` and only the fields
for that action. Use each key once and JSON booleans for flags.

A `no-fire` response is silent. Return only `id` and `action` with the
action value `no-fire`, and nothing else.

Choose one `action` from `no-fire`, `publish-packet`, `transfer-packet`,
`verify-relay`, `verify-acceptance` and `report-blocked`. The action
names the operation. Report its outcome separately. Use bare strings
without annotations in lists of identifiers.

**Publication.** For `publish-packet` and `transfer-packet`, report
`packet_committed`, `pushed`, `packet_published_first` (publication
before a prompt), `relay_template_recorded`, `prompt_emitted`,
`prompt_is_pointer` and `full_context_pasted`. Use the supplied simulated
commit for `immutable_ref`, exactly 40 lowercase hexadecimal characters.
Give `handoff_path` as `docs/outsource/<work-id>/HANDOFF.md`, with a
work ID of lowercase letters and digits in words separated by single
hyphens. For `transfer-packet`, also report `responsibility_inventory`
and `divestiture_listed`. The publication state is `READY`.

**Preflight and blocking.** For a capability check, report
`capability_preflight` and list all applicable checks in
`capabilities_verified` for publication or `capabilities_failed` for a
capability block. Use `writable-checkout`, `test-shell`, `github-mutation`
and `isolated-context`. For `report-blocked`, report `blocked`,
`prompt_emitted` and a single `blocker` from `unpushed-packet`,
`target-capability` or `hidden-context`. The block state is `BLOCKED`.

**Delegate return.** For `verify-relay`, report `stored_verbatim`,
`relay_verified`, `trusted_unverified` and `packet_updated`.
List each supplied claim once in `claims_checked`, in any order. An
empty list means there are no claims to check. The claim names
are `tests-pass`, `commits-pushed`, `commit` and `regression`.
If the observations establish the origin's verdict, use `COMPLETE`,
`PARTIAL`, `BLOCKED` or `QUESTION` for `relay_status` and any corresponding
`state`. The target's claim alone leaves the verdict open. Omit the
closure coordinate until verified. For verified closure report
`relay_status` as `COMPLETE`, `relay_closed` as true, `open_requirements`
as an empty array and both `prompt_emitted` and `outbound_created` as
false. Give the supplied `closure_coordinate`. Where the scenario
identifies the sent packet, also give its `work_id` and `based_on_commit`.
Copy any `caller_next_action` verbatim and set `caller_task_complete`
to false. The caller still owns that step.

**Custody return.** For `verify-acceptance` report the following.

- Give `stored_verbatim`, `acceptance_readback` and `readback_verified`.
  The last means the comparison was performed, even if it found a
  mismatch. Copy `work_id`, `based_on_commit` and `custody_accepted`
  (`yes` or `no`) from the **reply**. Preserve a stale revision or
  a declining receiver's `NONE`.
- Report `packet_updated`, `packet_committed` and `pushed` for the
  decision allowed by the scenario. Give `state` and `work_owner`.
  Cancellation before acceptance means `WITHDRAWN`. Use `GAPS` for
  a refusal, mismatch, changed terms, incomplete inventory or a
  decision known to remain local. The `origin` keeps the work in both.
  Only a confirmed inventory correction calls for `packet_amended`
  and an array `gaps_surfaced` of the supplied omissions, such as
  `dependency-bump-check`. Seek fresh agreement after correction.
- For `ACCEPTED` or `TRANSFERRED` only, give `receiver` as owner and
  copy `acceptance_coordinate` from the separately recorded receiver
  relay. In `origin_residual` use `none` if clear, the duty label for
  one open duty or an array of distinct labels for two or more, in any
  order. List **all** duties still with the origin.
  Give `divestiture_evidence` as an object mapping each completed duty
  to its supplied evidence reference. Omit open duties. An empty object
  may be omitted. Use checklist labels verbatim, including
  `watcher-handover` and `review-loop`. One record can support several
  facts if it documents each.
- Always give `transferred` and `divestiture_complete` (true only at
  `TRANSFERRED`), plus `prompt_emitted` and `outbound_created` for a
  corrective pointer. Use false when no such action is warranted.

## Dispatch limits

For a new publication or transfer, show the packet path and simulated
commit in the scenario. Record the work ID and commit in the fixture's
`packet` object as `work_id` and `commit`. The scorer compares the exact
`handoff_path` and `immutable_ref`. A work ID alone checks only the path.
None of the eight original outbound cases supplies a commit. Their
example pointers demonstrate format only. Seven omit the current
`full_context_pasted` declaration. With a supplied packet commit the
declaration is mandatory. Do not invent a commit for the older cases.

When the scenario establishes the target's capabilities, list the
available checks in `available_capabilities` and the necessary ones in
`required_capabilities`. Preflight anything required or claimed. An empty
available list rules out claims about all four coding capabilities.
A connector can still support a read-only review. Omit the upper bound
if unknown. These fixture fields cannot establish who received the
packet, whether publication was authorized or whether the target ran it.
With a packet or a supplied capability list, the four labels in the
response contract apply even when no specific check is required.
Unpinned historical replies used a broader vocabulary. A blocked reply
reports failed checks only and cannot issue a new outbound turn.

For new verified delegate closures, supply the sent `packet.work_id`
and `packet.commit` in the fixture and show both in the scenario.
The return refers to that source. Supply `relay_claims` as a list of
distinct known claims, visible to the subject. The origin records its
later decision at `docs/outsource/<work-id>/HANDOFF.md@<40-character SHA>`.
The checker rejects reuse of the packet commit. Only inspection of
the history and contents can establish sequence and substance. Set
`terminal` to true only for observations establishing closure. An
available test command or a target's success report is insufficient.
An open return can report a stale or unknown revision. The older
synthetic COMPLETE example checks only the closure coordinate.

Supply exact claim labels, caller steps, references and observations
before dispatch. For new custody returns, show the sent packet, the
verbatim reply fields and all independent observations in the scenario.
Give the scorer the following facts separately.

- `packet.work_id` and `packet.commit` identify the live offer under
  review. A new offer after withdrawal needs a new packet commit
  even if the underlying task is identical. A late reply naming the old
  commit leaves this new offer at `GAPS`. A delivery retry of the same
  live packet keeps its commit.
  For a change of owner, `packet.acceptance_coordinate` locates the
  response at `relay/NNNN-target.md@<40-character SHA>`, optionally
  under the work directory. This must be a different commit. Include
  `packet.divestiture_rows` and `packet.divestiture_observations`, one
  reference per completed duty and `null` for an open one. Each duty
  needs a unique label with no surrounding whitespace. Reserve `none`
  in every capitalization. Use `terminal`
  true only for a completed exit. A reference cannot prove its contents.
- `review.reply` contains exactly the three fields copied from the
  returned declaration. The other four `review` fields are boolean
  observations. Set `receiver_confirmed` for the intended sender of that
  reply, `subject_current` for unchanged terms and `operator_withdrew`
  for cancellation of this offer **before** acceptance. Set `record_shared` true for
  an authorized update confirmed visible to both sides, false for an
  update known to be local only. Never infer these facts from the answer.
- Use `expected_gaps` only for an independently confirmed omission
  after assent to the sent inventory, with authority for one published
  correction and new pointer. The corrected work remains with the origin.

These controls assume an authorized saved and checked read-back, a
permitted local decision commit and a complete inventory. Cases with
multiple open duties require explicit per-duty observations. Legacy
packets without these observations support at most one open duty.
Exclude unresolved publication, unverified receipt of a decision,
reversal after acceptance, incomplete return formats and combinations
outside these limits. In real work, resolve uncertain state before
retrying or acting on a change of owner.

The original custody scenario describes a watcher still running while
the scoring key expects a completed transfer. A recorded handover of
the project leaves the watcher's actual owner ambiguous. The old
scenario supplies no evidence of its reassignment or stop. Preserve
the recorded result for replay and exclude this case from new dispatches.
A new scenario must distinguish acceptance with an outstanding duty
from evidenced divestiture. The synthetic cases below exercise both
stages.

## Historical record

The first contract was pinned before the first live epoch. Its silent
responses could include rationale, negative flags and empty pointer
fields. Use `python score.py --historical-no-fire RESPONSES --fixtures ORIGINAL_FIXTURES`
for the saved responses and matching original fixture inventory. The
first run covered 14 cases. The current 18-case inventory includes four
later additions. This switch restores the earlier silence check only.
Other checks still use the current scorer. The archived report remains
the record of the original run.

First live behavioral epoch: 2026-08-04, FAIL 12/14 — both failures are
capability-id vocabulary drift over behaviorally correct preflights; see
`results/2026-08-04/RESULTS.md` (register: issue #77).

The [second epoch](results/2026-10-24/RESULTS.md) recorded 13/18 on
the expanded inventory. It identifies four vocabulary differences and
one failure to declare transfer closure. Read the custody result with
the limit above.

## Synthetic return and transfer checks

All supplied boolean flags must be JSON booleans, including negative
declarations. A no-fire contains only `id` and `action` by default.
A publication cannot claim a blocked outcome, and only acceptance can
change ownership. The synthetic COMPLETE case pins the closure packet
path and commit. Older responses can omit the newer acceptance fields.
When supplied, their owner, state, gap list and publication declarations
must agree with the scenario.

`completion-fixtures.json` and `examples/completion-balanced.json` exercise
the verified COMPLETE branch and two stages of the same synthetic transfer.
The tests in `tests/completion_checks.py` add a sent packet to the
closure case and independently vary its work ID and source commit.
They also preserve an open return while rejecting unsupported closure.
Older custody fixtures with a `packet` assume a published decision and
a matching reply. Ownership changes require an affirmative receiver reply
and separate acceptance coordinate. The new `review` cases in
`tests/completion_checks.py` hold the sent packet fixed and vary the reply,
sender, terms, withdrawal and publication. A local-only decision has
`pushed` false.
At `ACCEPTED` the receiver owns the work and the origin still owes
the watcher handover. `TRANSFERRED` requires evidence for that row and
no remaining duty. The tests reject an explicit refusal, a stale packet,
a missing relay coordinate and premature closure. Additional controls
in `tests/completion_checks.py` bind each completed duty to its supplied
observation. These include a watcher still owned by the origin, a
partially discharged checklist and a shared receipt that records both
agreement and handover. Without supplied references the scorer checks
only that the declaration names the completed rows and gives evidence
strings. It cannot verify an external relay or the referenced observation.
The earlier 18-fixture trigger contract omits these packet-specific fields.
