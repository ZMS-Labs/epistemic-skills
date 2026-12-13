> **Applies to:** epistemic-skills v8.0.0.

# Did It Land

**Verify the effect where the change is actually consumed.**

Did It Land follows a change beyond the edited source to its consumer: the loaded plugin, running service, rendered interface, or distributed artifact. It asks what observable result would differ if the change had not taken effect.

**Use it when:** A deploy, configuration, guard, merge, or fix is about to support a completion claim and its effect is not directly established.

**Use something simpler when:** The local reversible change is already directly observable as it is made, or you are still deciding what to change.

### Illustrative request

> The new rule is committed. Confirm that this agent session actually loads it and describe what remains unverified.

**What a useful result looks like:** LANDED, REVERTED, or UNVERIFIED, scoped to the observed consumer and time. Present effect, persistence across a relevant restart or reconciliation, and future overwrite risk are reported separately.

Try the [catalog exercise](Start-Here.md#try-a-local-repair). A successful file edit leaves the effect unverified until you observe the consumer. To call a change reverted, observe both the new behavior and the subsequent reversal. A future restart that might undo a change is still just a risk.

The same display can also hide a duplicate delivery. A catalog limited to two items shows apple and pear even with a second pear in stock. Check the inventory before claiming that one pear arrived. An empty reading can precede a late delivery. Before retrying, establish that the effect is absent and cannot still arrive, or that the receiver prevents duplicates and conflicts throughout delivery. Respect the scope of the user's permission.

A reader can change too. One invoice listing omits a working total. Another lists the total but never recalculates it. From a checkout with Python 3.12 and SQLite 3.31 or later, run `python plugins/epistemic-skills/examples/landing/readers.py`. Watch the quantity and price change separately on disposable copies. Which check answers the customer's question?

[Health](Skill-Health.md) checks current operating state. [Evidence-Locked UAT](Skill-Evidence-Locked-UAT.md) evaluates material user-facing acceptance.

[Read the canonical method](../../../plugins/epistemic-skills/skills/did-it-land/SKILL.md) · [All methods](Skill-Catalog.md)
