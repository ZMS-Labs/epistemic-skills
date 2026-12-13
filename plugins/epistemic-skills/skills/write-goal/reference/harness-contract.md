# Native harness contract

Use the selected interface for the requested operation. A complete objective
and clear start authority can go directly through these checks. Drafting,
approving wording or inspecting status gives no permission to activate.

## Match the request to the host

Inspect the current tool schema, capabilities or installed help for this
invocation path. Use current official documentation for unresolved facts.
Reuse pertinent observations while the version, interface and behavior
still match. Recheck changed or contradictory details. Keep only the source,
version or date and facts needed for continuation in an existing task record.
Separate observations, documentation and unknowns.

Check what the user requires of this host.

| Requested effect | What to establish before starting |
|---|---|
| Store an objective | Where it will live, which executor can read it and whether writing also starts work |
| Start or repeat work | What invokes the executor, which goal it will use, concurrency limits and how it stops |
| Wake on a schedule | An authorized scheduler with the required timing, target and lifetime |
| Continue after interruption | Which state and references the executor can recover on that resume path |

A loop can serve a loop-only request. Storage alone cannot establish that
anything will run. If a required property is unavailable or unknown, keep
the contract and report the limit. A separate scheduling request needs its
own supported mechanism. Never create an extra recurring job as a fallback.

## Check existing state and permission

Inspect available state before writing. Compare the intended target, full
objective, completion terms and current status. Check the latest instruction
again immediately before any write, including corrections and retries.

- **Matching active goal.** Compare stored terms with the latest agreement,
  including separate completion fields. Reuse a confirmed match. A stale
  term can shorten or extend the work. Report conflicts and preserve the
  existing goal unless the necessary change is authorized.
- **Paused goal.** Preserve the pause unless the user has requested
  resumption. A request to edit the draft or replace stored text alone
  cannot authorize a setter that also resumes execution.
- **Different goal.** Preserve it unless replacement is authorized. For a
  requested second goal, verify the host supports an independent slot. If
  a material choice remains, ask only about that conflict.
- **Unknown state.** Honor conditions such as “only if there is no goal.”
  A missing reader cannot prove emptiness. A prior uncertain submission
  requires reconciliation before another write.

### Which change did the user authorize?

Use the narrowest documented operation that can preserve the user's
condition at the write. This matters whenever another session could
change the same record. Inspect the actual host. These examples describe
possible capabilities.

| Instruction | Relevant condition |
|---|---|
| Start in any empty slot | Creation refuses an occupied slot. An earlier empty read cannot make replacement safe. |
| Replace the assignment I just reviewed | Check the exact assignment and version at the update. The same name and text can recur on a different assignment. |
| Resume this paused job | Check that it is still that job and the requested change is still a resumption. A new pause may have its own reason. |
| Use work already running under these terms | Read the identity, current status and essential terms. Reuse a confirmed match without restarting it. |

An extra read can catch a change that has already landed. It leaves
a gap before the write. If a necessary condition cannot be enforced,
hold the affected operation and explain what would enable it. A strict
version check can also decline a harmless note. Reassess the difference
before deciding whether to try again. Do not turn a one-time authorization
into permission to replace whichever version is now current.

Check permission separately. Even a conditional update cannot observe
a stop that has not reached the service. Follow the interruption procedure
as soon as it arrives. Preserve any separate mission or handoff obligations.

### Codex examples by interface

Check the operations actually exposed in this session. Other installations,
including Kimi, can have different names, fields and effects.

**Separate read and create.** With `get_goal` and `create_goal`, inspect the
current goal first. Use the supported operation for the authorized transition.
If a conflict appears between inspection and creation, reread the state
before acting. Never overwrite a newly discovered goal to force creation.

**Thread setter without a reader.** Some interfaces expose
`set_goal({objective})` to set and activate the current thread's goal.
It can replace a goal and resume a paused one. Review the visible thread,
previous submissions, acknowledgments and intervening instructions. If
the user expressly requests setting and activating this objective and no
conflict or unmet condition is known, submit once with proof and stopping
conditions inline. Disclose that prior state could not be independently
inspected. An unseen objective could be replaced. When preserving a prior
goal matters, require evidence of a safe transition or instructions that
cover that risk. Never use the setter to discover state.

If the only reply is `{"status":"active"}`, report “The host acknowledged
an active goal on this thread. I couldn't read back the stored objective
or verify a schedule.” That response supplies no identity or evidence of
later execution or persistence.

## Encode without changing the goal

Preserve the outcome, priority, proof and integrity checks, provenance,
scope, cost limits, protected state, action and verification loop, and
stopping conditions. Use a separate completion field where supported.
Otherwise keep the proof inline. Send only supported fields. Omit optional
token, time and iteration budgets unless the user requested them. Report
any requested limit the host cannot apply. If a required budget is
unsupported or a mandatory host limit forces a material tradeoff, resolve
that before submitting. Never invent a user budget.

Check the actual field and whole-request limits in their documented units.
Count prefixes, wrappers, escaping and separators when the host counts them.
Distinguish Unicode code points, UTF-16 code units and UTF-8 bytes.
A token limit requires the relevant tokenizer.

Unknown limits stay unknown. Remove repetition and formatting first. Use a
versioned reference only after checking that the actual executor can retrieve
and use it now and on any required resume path. Keep essential terms inline.
If the contract cannot fit, return the draft with the precise limitation.

## Submit and inspect

Invoke the supported mechanism once for the authorized operation. Read back
identity, native status, stored objective and completion fields wherever
available. Match the intended goal and compare all essential terms. Allow
only documented harmless normalization, such as a specified newline change.

| Evidence | Next action |
|---|---|
| Definite conflict with another assignment | Inspect the current state. Reuse an authorized match or preserve the conflict. Try a different operation only when the new facts and permission justify it. |
| Definite validation rejection with no write | Fix the representation within scope. Retry only with a specific correction and a bounded attempt limit. |
| Timeout, lost response or uncertain effect | Inspect without writing. Reuse a confirmed match. Reconcile pending requests before any retry. |
| Acknowledgment only | Report exactly what the host accepted and the missing readback. Preserve submitted text separately from any stored copy. |
| Changed, truncated or missing terms | Identify the mismatch and any running risk. Use a supported, authorized correction and check again. Otherwise flag the damaged contract and hold dependent work. |
| Matching stored terms | Report the observed identity and status. A stored draft may still need an authorized start. |

**An empty read after a timeout is inconclusive.** The first write might
still arrive or the reader might lag. Use an authoritative request status
or receipt if available. Retry only if the attempt definitively ended
without taking effect, cannot take effect later and the grant still holds.
Otherwise report the uncertainty and hold any duplicate start. Carry that
uncertainty across interruptions.

Preserve the native identity if supplied, the contract and outstanding work
in an existing task record when needed across interruptions. Report actual
effects separately for activation, scheduling, execution and completion.
The executor remains responsible for the agreed proof.

## Interruptions

Stop affected work and retries immediately on a pause, cancellation or
redirect. If a call was in flight, check what took effect. Use a supported
control for the requested transition and verify the result where possible.
If the host cannot pause a running goal, say so clearly and identify what
may still run. Never report that the host stopped without evidence.

If `stop_goal` exists, respect its actual outcome definitions, thresholds and
who may invoke it. A pause cannot justify declaring completion or blockage.
An old activation grant cannot override a later pause. Before resuming,
verify the current instruction covers the same goal and requested changes.

## Verification limits

A local size calculation cannot establish the host's quota or whether it
accepted the request. Check the host's response and verify the actual task
outcome separately.
