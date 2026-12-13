> **Applies to:** epistemic-skills v8.0.0.

# Triage

**Distinguish an observed cause from a plausible story.**

Triage investigates one known failure using evidence that would differ between competing explanations. When the systematic-debugging skill from [Superpowers](https://github.com/obra/superpowers), a separate open-source skills library, is available and applies, the agent loads and uses it within the same investigation. A standalone procedure is available otherwise.

**Use it when:** Behavior is wrong or unexpected and the cause is not yet adequately established.

**Use something simpler when:** A direct error already settles the cause, or a current, adequate diagnosis exists and the remaining task is to apply its repair.

### Illustrative request

> The saved preference disappears after reload. Diagnose the cause, fix it within this task, and verify the original behavior.

### What the evidence supports

| What you observed | What you can say |
|---|---|
| The user reports the problem, but no check distinguishes the possible causes. | `UNKNOWN`. State the symptom and what to check next. |
| The commit record for this request shows the preference changed from the old value to the new one on the right account. | `NARROWED`. The write succeeded. A later overwrite, a stale cache and a display defect remain possible. |
| The affected reload used a cached response containing the old value. Bypassing only that entry on the same data displays the right value. | `CAUSE`. Name the stale entry and the comparison that isolated it. |
| The original save and reload traces show the expected value on the reported account. The screenshot belongs to a different account. | `NOT-BROKEN`. State what you verified and the scope. |

For an unknown or narrowed diagnosis, name a safe check that could change the verdict. If it is practical and authorized, make that check. The agent identifies the debugging method it used and continues through an authorized repair and verification when the evidence supports them.

Finding the right value later cannot establish which request wrote it. If you have the commit record and the next cache probe times out, keep `NARROWED` for that save and report the access limit. A timeout on its own would leave the cause `UNKNOWN`.

A missing save reply can hide a completed write. Before repeating it, check whether the original request can still take effect or a later choice could be overwritten. Keep an assessment within scope. Use existing repair authority to finish and verify the fix.

[Health](Skill-Health.md) establishes the state of a system; [Did It Land](Skill-Did-It-Land.md) verifies that the repair reached the intended consumer.

[Read the canonical method](../../../plugins/epistemic-skills/skills/triage/SKILL.md) · [All methods](Skill-Catalog.md)
