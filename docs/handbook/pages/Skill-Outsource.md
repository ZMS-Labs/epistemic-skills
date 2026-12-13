> **Applies to:** epistemic-skills v8.0.0.

# Outsource

**Make an external handoff understandable without the original chat.**

Outsource points the recipient to a complete packet at a specific
GitHub commit. Link existing evidence and instructions wherever the
recipient can use them. Keep the first message short.

**Delegate** sends a bounded assignment out. You keep owning the outcome.
If a reviewer reports passing tests, first match the work ID and the commit
you sent. Check the actual results against the current requirements. You can
close a verified review while integration still awaits permission.
The packet can record a question when the next step depends on an answer.

**Transfer** hands over responsibility. List every open item, standing duty
and grant of authority. The sender must verify the receiver's agreement
and record the decision where both parties can see it. The sender still
has to account for every exit duty. For example, a new person might
already receive alerts while the sender still handles review requests.

**Which offer did they accept?** Imagine withdrawing an offer, then
offering the same schedule to the same person. A delayed yes to the
first offer leaves the second open. Use a fresh packet commit for the
new offer and get agreement to it. If a message went missing, check
the shared decision and any work already done before retrying.

**Use it when:** An external worker or reviewer must operate independently of the originating conversation, a returned relay needs to be recorded and checked, or responsibility for a body of work is genuinely moving to another agent.

**Use something simpler when:** You are delegating a small local subtask or asking a same-session question; neither needs a repository relay. If you only meant "do this one thing and report back," that is a delegation, not a transfer.

### Illustrative request

> Prepare a handoff for the external reviewer covering this API change, including the exact commit, unresolved concerns, and evidence required in the return.

> I'm stepping away from this service. Hand all of it to the other agent — open incidents, the on-call rotation duty, the deploy key custody — and get its acceptance on the record before you stand down.

**What a useful result looks like:** A target-readable packet and concise prompt, or a named access/publication blocker. Delegated returns are retained and their claims verified under the repository's normal gates. Transfers end with a recorded acceptance read-back and a completed divestiture checklist, not a promise.

**Boundary:** A local packet is not ready until it is committed, published within authority, and reachable to the intended target. Handoff preparation does not itself perform or certify the outsourced work, and an accepted transfer certifies the handover, not the receiver's future stewardship.

[Decision Ledger](Skill-Decision-Ledger.md) supports continuity; [Manifest](Skill-Manifest.md) preserves the obligations of a custodied mission. An accepted handoff alone cannot reassign a mission or close it.

[Read the canonical method](../../../plugins/epistemic-skills/skills/outsource/SKILL.md) · [All methods](Skill-Catalog.md)
