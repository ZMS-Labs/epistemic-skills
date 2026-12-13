# Outsource transfer: `<work-id>`

| Field | Value |
|---|---|
| Schema | `outsource-transfer@1` |
| Mode | `transfer` |
| State | `DRAFT`, `READY`, `GAPS`, `WITHDRAWN`, `ACCEPTED`, or `TRANSFERRED` |
| Work ID | `<work-id>` |
| Subject ref | `<stable identifier for the handed-over work>` |
| Subject revision | `<scope revision>` |
| Valid while | `subject-revision-unchanged` |
| Coverage limits | `<explicit inventory gaps or NONE>` |
| Baseline parent | `<40-character commit inspected before packet publication>` |
| Packet commit | `supplied by the immutable prompt URL after publication` |
| Prepared UTC | `<ISO-8601 timestamp>` |
| Supersedes | `<prior packet commit/path or NONE>` |
| Relay head | `<latest relay file or NONE>` |
| Acceptance coordinate | `<verbatim receiver relay path and its commit, or NONE>` |

## Transfer intent

Record the operator's handover instruction verbatim and why this receiver is taking the work.
Ownership passes at `ACCEPTED` once the verified agreement is recorded
and reachable in the shared packet. Until then the origin owns the work.
The origin retains only the divestiture steps after acceptance.
`TRANSFERRED` closes the handover.

## Responsibility inventory

Cover the whole assignment. Link each row to the source that established
it. If this packet is the first durable record of a duty, say so.

### In-flight work

| Work | Current state and last observed effect | Who acts next and when | Source |
|---|---|---|---|
| `<item>` | `<verified state>` | `<authorized next step>` | `<path/record>` |

### Standing obligations

| Obligation | Cadence or trigger | Current status | Source |
|---|---|---|---|
| `<obligation>` | `<when it fires>` | `<healthy / due / degraded>` | `<path/record>` |

### Authority held

| Authority | Provenance (grant and where recorded) | Transfers | Limits |
|---|---|---|---|
| `<capability or grant>` | `<operator instruction, mission record, or NONE>` | `yes / re-grant / origin-retained` | `<boundary>` |

### Open loops

| Loop | Owner today | Affected action | Source |
|---|---|---|---|
| `<unresolved question>` | `<who resolves it>` | `<what it blocks>` | `<ledger/path>` |

### Escalation paths

- `<who is told what, and when>`

## Inventory sweep

| Source swept | Responsibilities found | Recorded at |
|---|---|---|
| decision ledger | `<items or NONE>` | `<path>` |
| custodied missions | `<authorized reference or NONE>` | `<private channel>` |
| task/TODO records | `<items or NONE>` | `<path>` |
| watchers and standing ops | `<items or NONE>` | `<path>` |

Report any source that could not be checked as a gap. Keep private
mission records out of the packet. Verify any necessary steward change
using the mission's own authority and records.

## Repository and source

- **Repository:** `https://github.com/<owner>/<repo>`
- **Canonical remote:** `<remote name and redacted URL>`
- **Base branch:** `<branch>`
- **Target access:** `<verified | operator-asserted | blocked>`
- **Current offer:** `<where both parties can check recipient, grant, withdrawal and shared decision>`

Read the files at the packet commit in the prompt URL. Check the live
offer separately. An unrelated branch edit can leave it in force.

## Context map

| Priority | Repository path | Load-bearing context | Read scope |
|---|---|---|---|
| Required | `<path>` | `<fact, contract, or interface this establishes>` | `<whole file or anchors>` |
| Supporting | `<path>` | `<why it may help>` | `<anchors>` |

Every required path must exist at the packet commit. Do not rely on local absolute paths,
attachments, or the originating chat.

## Current state

### Verified

- `<fact with repository path, commit, command result, or live-state anchor>`

### Incomplete or contradicted

- `<fact and impact>`

### Unknowns

- `<unknown>` — impact: `<impact>`; owner: `<who resolves it>`; closure: `<hold, escalate, or probe>`

### Next permitted action

- **Action and owner:** `<the receiver's first action after acceptance, or the origin's next preparatory step>`
- **Authority:** `<resolvable instruction/grant; prior answers retained unless superseded>`
- **Origin retains after acceptance:** `<outstanding checklist rows, or NONE>`

## Decisions already made

| Decision | Authority/source | Consequence | Revisit when |
|---|---|---|---|
| `<decision>` | `<operator or artifact>` | `<constraint it creates>` | `<condition>` |

## Custody acceptance contract

### ACCEPTED

Verify the intended receiver returned `custody_accepted: yes` for this `work_id` and the
exact packet commit in the prompt. Check the subject revision and operator grant still
apply. Verify all inventoried rows, the authority limits, escalation paths, open loops and
first action against the read-back. Commit the verbatim receiver relay.
Resolve all gaps before recording `ACCEPTED` in a later commit with the
relay path and its commit. Verify the published decision in the shared
packet. Only then may the receiver act as owner under its own authority.
Record any required re-grant before the affected action.

For overlapping work, identify how the next owner can tell whether an item
already took effect. A missing acknowledgment settles neither ownership
nor delivery. Resolve both before retrying. If either can change, use a
shared operation that enforces both at the time of action or agree a safe
pause between owners. Keep unrelated work moving.

### GAPS

Record any refusal, missing evidence, mismatched packet or incomplete inventory. The origin
retains ownership. Refer a refusal to the operator. Check omissions against
live state. Only for a confirmed correction, amend and republish when
authorized at a new commit and send one corrective pointer. The corrected
packet requires a new read-back.

### WITHDRAWN

The operator cancels before acceptance. The origin keeps the work,
records the withdrawal and divests nothing. A new offer, even on
identical terms, needs a new packet commit and fresh agreement.
An earlier reply leaves that new offer at `GAPS`. For an interrupted
delivery, check the shared decision first. Retrying the same live offer
keeps its packet commit. Do not undo an accepted transfer this way.

### TRANSFERRED

Record only after `ACCEPTED` and completion of the checklist below. Link each exit
observation. This state says nothing about the receiver's future performance.

### Anti-proxy checks

- `<an acceptance restated in the origin's words only, not the receiver's read-back>`
- `<a custody_accepted yes that leaves authority provenance or open loops unacknowledged>`
- `<divestiture marked complete while any checklist row lacks its evidence>`

## Authority and boundaries

### Allowed

- `<actions the receiver may take without another approval>`

### Ask first

- `<destructive, publishing, spend, external-message, security, or scope-changing actions>`

### Forbidden

- `<actions outside the handed-over responsibility set>`

### Preserve

- `<unrelated work, interfaces, data, history, or invariants that must not be changed>`

From `ACCEPTED`, the receiver acts under its own authority chain. The packet preserves
the provenance of each grant.

## Origin divestiture checklist

Before publishing, list the applicable exit steps and what will prove each one. After
`ACCEPTED`, record evidence per step or explain why a row does not apply. Until the last
duty is discharged, retain `ACCEPTED` and identify the outstanding rows.
Name the owner and next permitted step for each open duty. A watcher
can keep running through an authorized handover. Verify the observer
identity, who now receives its alerts and whether the origin was released.
The acceptance record can also supply this evidence if it documents
the observed change. A promise to take over leaves the duty open.

- [ ] watchers and scheduled observers stopped or handed over — evidence: `<command result or handover record>`
- [ ] access transferred, reissued or revoked by the authorized owner — `<record only, never secrets>`
- [ ] removed from review, approval, and notification loops — evidence: `<observation>`
- [ ] steward change recorded in affected missions and ledgers — evidence: `<record path>`
- [ ] origin residual obligations: `NONE`

## Acceptance response contract

Return only this envelope, with no conversational preamble:

```markdown
schema: outsource-acceptance@1
work_id: <work-id>
based_on_commit: <40-character packet commit, or NONE if declining>
custody_accepted: yes | no
understanding_readback: <the obligations, frontier, escalation paths and authority understood>
authority_acknowledged: <grants accepted with provenance, and any needing operator re-grant, or NONE>
open_loops: <ids confirmed, amended, or newly surfaced, or NONE>
first_action: <the next action the receiver will take and why>
gaps_found: <omitted responsibilities, reasons for declining, or NONE>
```

## Context-erasure audit

- [ ] No originating-chat knowledge is required to accept custody.
- [ ] Repository, immutable packet commit from the prompt URL, and target access are explicit.
- [ ] Every required path exists at the packet commit.
- [ ] The receiver can determine the full responsibility set, each item's source, and the
      authority that transfers.
- [ ] Every authority grant carries provenance; grants that cannot transfer are named for
      operator re-grant.
- [ ] Each planned divestiture row names the evidence needed for closure.
- [ ] The acceptance envelope shape is unambiguous.
- [ ] Packet and canonical outbound prompt template are committed and pushed before state becomes `READY`.
- [ ] The emitted prompt substitutes the receipt's 40-character packet commit for `{packet_commit}`.
