---
name: manifest
description: Use for existing missions or work needing durable proof of authority and independent acceptance. Honor "manifest this" and /manifest. Skip well-documented routine handoffs.
metadata:
  event-kinds: [continuity-reanchor]
  eligible-when: [evaluation-case, sampled-field-incident]
  outcome-sources: [deterministic-fixture, field-observation]
  collection-mode: observational
  sentinel-fixture: manifest-unaccepted-read-as-complete.json
---

# Manifest — mission custody

Use an existing mission, honor “manifest this” or `/manifest`, or open
custody for work needing durable proof of authority, progress and
independent acceptance. A shift change can stay in a ticket that already
carries the evidence, owner and next step. More agents, a goal or the
word “resume” alone add no duty.

Acknowledge use briefly. Keep `mission-custody@1` records in the
workspace under `missions/<id>/`. Check persistence, access and privacy.
This repository ignores `missions/`. Sharing a receipt grants no access
or permission. Keep private instructions out of public history.

## Identify the mission

Use Python with the [custody CLI](../../contracts/mission-custody/custody_cli.py)
from this verified package. Old versions of `verify` can **start review**.
Never probe an uncertain client on a live mission or drop a flag to retry.
If the tools or store are unavailable, report the gap. Keep fallback
notes session-bounded and continue independent work.

Pass `--workspace <root> --actor <your stable identity>`. Use `missions`
to locate the status, approval, steward and frontier. Match the workspace
and ID to the request. On a known mission pass `--mission <id>`, which
overrides `ZMS_MISSION_ID`. Exit 2 means usage error or refusal.

**Keep a decision with the terms you inspected.** Use `status --with-digest`
for the checkpoint and its `checkpoint_sha256`. Read the grant, amendments,
frontier and unresolved verdicts. For `approve`, `effect`, `reconcile`
and `accept` based on that review, pass `--reviewed-checkpoint <that hash>`.
If the checkpoint changed, assess what changed before deciding again.
A fresh hash alone cannot renew an old decision. Honor later instructions
even if the hash still matches. Stop on revocation and surface
`AUTHORITY_REVOKED`.

## Open and authorize

Confirm an independent acceptor is available at the required tier before
opening. Otherwise name the gap and leave custody unopened. Never invent
a second identity.

```text
open --mission-id <kebab-id> --instruction-file <file> --operator <ref>
     --steward <your actor> --scope-in <included> --scope-out <excluded>
     --permission <allowed> --protected <state> --tier <tier>
```

Capture instructions verbatim. Use UTF-8 files for grants, notes and
reasons. Repeat flags as needed, including `--hold-if`, `--stop-if`,
`--escalate-if` and `--cost`. An empty declaration is unbounded. Fill
each one or record why the operator left it empty.

Set the tier to `declared-role-separation` or `operator-accepted` as
required. For the latter, reserve the operator for acceptance and assign
stewardship and artifact work to others. See [prior conflicts](../../contracts/mission-custody/README.md#before-an-independent-pass).

Opening creates a draft. Run `approve` only when the existing instruction
or explicit confirmation covers the envelope and stop rules. Reuse a
sufficient grant. Record additional operator grants verbatim with
`amend --text-file <file>` before relying on them. Neither command can
authenticate consent or create permission.

## Resume and advance

For **inspection only**, use `resume --check`. Match its mission ID,
revision and digest with your review. Exit 0 covers only the listed
observations. Exit 3 means attention is needed or coverage is empty.
Inspect any `uncommitted_receipts`. A null list means the scan failed.

When authorized to record findings, use `resume` directly. It can write
a checkpoint even on repeat. Inspect the resulting status.

- **Exit 0** covers current receipted files and retirements. With zero
  receipts it proves no coverage. Check unresolved duties separately.
  For possible gaps between writes, run `audit` and investigate.
- **Exit 3** means drift. Check live state. Use `reconcile --path <path>
  --content-file <file> --request-id <new-id>` to restore authorized bytes.
  For a lost receipt, use `acknowledge-loss --request-id <lost-id>`
  and restore coverage with a fresh effect as needed.
- **Authorized deletion or rename.** Upgrade all shared clients before
  the first retirement. Confirm absence and record any replacement
  separately. After drift, use `retire-artifact --path <old-path>
  --request-id <last-receipt-id> --reason-file <file>`. This records
  expected absence without deleting anything. Resume after repair.

Advance one authorized step. `effect --path <relative-path> --content-file
<file> --request-id <new-id>` **writes the file**. For creation alone,
add `--create-only` to `effect` or `reconcile`. Without it an existing
file can be replaced. Check permission and the actual destination,
including before the first receipt. For remote or separate work, use
`note --text-file <file>` with independently verified evidence.

**After an interruption**, check the destination, intended request ID,
receipt and checkpoint before retrying. A write can outlive a refusal.
When a specific event matters, check which revision first recorded it,
who wrote it and whether it still governs that path. Preserve uncertain
evidence and [resolve the affected step](../../contracts/mission-custody/README.md#after-an-interruption).

## Hand off or close

Update `frontier --text-file <file>` when the next action changes and
before a pause. Link the required outcome and proof, grant, completed
work and revisions, unresolved questions and next authorized action
with its owner. Include the target and request ID for pending effects.
A handoff cannot change the steward, release a duty or accept work.

For a missing fact, return the condition, affected steps, mission ID
and frontier to the task owner. Do not invoke another skill from this
role. Hold only dependent work. The caller remains responsible for
continuing authorized work and resuming when the answer suffices.

1. **Prepare.** `verify` checks the checkpoint chain. Exit 4 reports a
   break. Use `begin-verification` when ready and authorized to move
   an active mission into review.
2. **Review independently.** A different session that did none of
   the work checks the current grant, contributors, receipts and actual
   outcome at the destination. Include unreceipted work. Resolve open
   duties before PASS.
3. **Check scope.** Review uncompared prose. Mixing prose with patterns
   in `scope.in` disables the include comparison. Supply `--scope-ack
   <path>` per authorized crossing and `--scope-ack linked:<path>` per
   checked multiply linked disclosure. Neither covers the other or
   expands authority. A mention in an amendment proves no grant.
4. **Record.** The acceptor uses `accept --acceptor <own actor> --tier
   <tier> --verdict <verdict> --reason-file <file>` with the reviewed
   hash. Only the named operator can pass at operator tier. PASS closes,
   FAIL reopens and INCONCLUSIVE leaves the mission open. For FAIL,
   [verify the remedy](../../contracts/mission-custody/README.md#after-an-interruption)
   before clearing the duty and returning for review.
5. **Confirm.** Check the returned revision and the completed entry in
   `missions` with the old binding cleared. A verdict file alone cannot
   establish closure.

## Limits

Scope is advisory during execution. An installed `custody_hook.py` can
enforce configured `authority.actuator_guards` in `enforce` mode across
approved active missions. An unreadable mission loses its own coverage
while healthy siblings still apply. Version 8 rechecks current receipts
and retired paths before PASS and refuses contributor self-approval.
Identity is declared. Checks cannot capture a simultaneous snapshot
or cover unrecorded work. See [contract and host limits](../../contracts/mission-custody/README.md).

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
This cannot replace mission receipts.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"manifest","decision":"fired","discipline_engaged":"manifest","action_changed":true,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.
