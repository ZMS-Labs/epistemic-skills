<!-- decision-ledger mode: resume (continuity-verify) — consolidated into decision-ledger (v4.0.0, 2026-08-04); this file is the mode's full method, formerly its standalone SKILL.md -->

# Resume after an interruption

Check what the next action depends on. A restart, handoff or compaction
alone requires no review. If current instructions and a direct check settle
the work, use them. Skip unrelated history. Resume can work without a ledger.

## 1. Recover the active task

Read the latest applicable user instructions. Preserve the requested outcome,
settled answers, scope and remaining actions. Apply any correction, pause,
cancellation or revocation before continuing. For a persistent goal, check
its actual state in the same pass. For an existing mission, respect its
custody and acceptance requirements.

Identify which remembered claims could change an action or completion
statement. Separate [claim kinds](../../../reference/epistemic-flexibility.md)
such as observations, interpretations, predictions, values and authorizations.
“Merged, tested and approved for release” contains three claims needing
different evidence.

## 2. Check what matters

Use the **standard** check by default. Match each relevant claim to its
source, subject, revision, configuration, time and scope. A **quick** check
can suffice for a recent low-stakes interruption on the same machine. Start
with permission, then state, then prior decisions. Check every dependency of
the action, however many there are. For a **deep** check after a long gap,
device change or high-stakes handoff, trace the full dependency chain and
check approval provenance independently of the handoff.

- For state, inspect the current file, revision, test result or affected
  consumer. Reuse a matching observation. Check [receipt conditions](../../../contracts/README.md)
  such as `valid_while` before relying on a receipt. Repeat only an expired
  or otherwise insufficient check.
- For prior decisions, check the relevant record, its revision, basis and
  reopening condition. For a decision in an adopted ledger, validate the
  store and find the current head of the relevant chain as described in
  [store discipline](../SKILL.md#store-discipline). If a relevant store is
  absent, say so and check other sources. Absence cannot establish that a
  decision was never made.
- For authority, trace the original user instruction or authentic grant.
  Match actor, action, target, scope, conditions and any expiry or revocation.
  Verify a delegate's authority to grant it. A note quoting an approval,
  an agent's own record, a green test or silence cannot supply a grant.

## 3. Resolve conflicting accounts

Check what each source can establish. A ticket can show the chosen database.
The running service can show which database it uses. Both can be accurate
while deployment remains unfinished. Two notes copied from the same summary
supply one account. A newer timestamp alone cannot resolve a conflict.
If a handoff says the user approved publication and the actual decision
is still pending, the pending decision controls. If the source is missing,
approval remains unverified. Both cases hold publication.

Mark each relevant claim `verified` with its source, `contradicted` with the
current value and source, or `(UNVERIFIED)` if evidence is missing, stale or
still in conflict. Preserve the difference between a historical fact and its
present applicability. If two current accounts genuinely conflict, identify
the observation or authorized decision that would settle them. Recheck only
the affected dependencies. Keep unaffected checks and answers.

## 4. Prepare a brief state digest

Summarize the supported state, material changes or gaps, their sources and
who owns the remaining action. One sentence in the task response can
suffice. Use an existing ticket or handoff for any needed continuity. No
separate file or new ledger entry is required by resumption alone.

If a structured `resume-digest@1` is required, use `unverified` for
`(UNVERIFIED)`. Report `halt` for a held action or escalation, `rescope` for
a changed task or bounded probe, and `proceed` when the action is supported
and authorized. Identify any independent work in the notes.

## 5. Apply the decision and finish the work

**Missing required approval always holds the dependent action.** At every
depth, name the outstanding grant and who can supply it. Seek it only if
the action is still requested and no applicable grant is verifiable.
Never accept an unverified permission or delegation, grant yourself authority,
or ask again for a valid approval. Respect refusals and cancellations.

For a missing factual premise, first try an authorized, bounded check that
does not rely on it. Otherwise hold the dependent step or narrow its scope.
If risk acceptance is allowed, record the claim, acceptor and risk in
the digest under `accepted_unverified`. At `standard` or `deep`, require explicit acceptance
by the operator or a named, verifiably delegated authority other than the
agent. At `quick`, the agent may carry a low-stakes assumption only inside
a reversible, already authorized step. The uncertainty remains visible.
Acceptance cannot override a required check, a contradiction or a missing
grant.

**Complete the independent authorized work now.** For example, a handoff
says the parser fault was isolated at revision A and publication approved.
The original request covers the local repair. If only the documentation
changed at B, use the diagnosis, fix the parser and rerun the failing case.
If the parser changed, recheck the cause at B first. If publication approval
is unverified, hold publication and report the local result. A diagnosis-only
request ends with the supported explanation.
