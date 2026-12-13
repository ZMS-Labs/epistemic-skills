> **Applies to:** epistemic-skills v8.0.0.

# Context Audit

**Inspect the instructions the agent actually receives.**

Context Audit examines interactions among project rules, user guidance, skill descriptions, hooks, memory, and other accessible instruction layers. Its useful unit is the assembled context: two individually sensible files can still give conflicting directions.

**Use it when:** Active layers disagree, you explicitly request an instruction audit, or a model change makes an old guardrail worth testing again.

**Use something simpler when:** You only want prose editing, a better prompt for one task, or a review of an unfamiliar project.

### Illustrative request

> Find why the agent keeps asking for permission after I have already authorized this task. Trace the conflicting instruction layers.

**What a useful result looks like:** A scoped inventory, supported conflict or duplication findings, and a reviewable proposed change with rollback and regression conditions. It distinguishes source files, installed copies, observed loading, and actual application.

Before removing an apparent duplicate, verify that the remaining copy reaches the agent before the decision on every relevant path. For example, a reminder delivered after tool selection is too late to help choose the tool. If you cannot verify coverage or restore the original, return the finding and leave the instructions in place.

[Metacognate](Skill-Metacognate.md) examines reasoning; [Did It Land](Skill-Did-It-Land.md) checks whether a corrected instruction reached its consumer.

[Read the canonical method](../../../plugins/epistemic-skills/skills/context-audit/SKILL.md) · [All methods](Skill-Catalog.md)
