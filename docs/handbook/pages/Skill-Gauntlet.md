> **Applies to:** epistemic-skills v8.0.0.

# Gauntlet

**Put a consequential proposal through plural scrutiny and adjudication.**

Gauntlet examines a common, versioned subject through distinct evaluative questions, checks the findings against evidence, and reconciles the material tensions. Constructive improvements matter alongside objections. For an open decision, option generation precedes evaluation and includes the strongest case for doing nothing.

**Use it when:** An architecture, governance choice, or other consequential decision benefits from multiple examinations and a reasoned judgment; or you explicitly request that review.

**Use something simpler when:** The task is routine code review, a reversible edit, one focused concern, or diagnosis of a reproducible failure.

Decide whether the choice needs a panel before assembling a dossier. A single rollback check can often settle a narrow concern. Weighing recovery against a service interruption may need several viewpoints and a decision.

For a panel, save the selection once. Use that file to
[prepare the Workflow or build a role prompt](../../../plugins/epistemic-skills/skills/gauntlet/SKILL.md#step-5--independent-lens-passes).
Check what reached each reviewer. A correct judge name can travel with the wrong procedure.
Keep the original response from each required gate. If a response says
BLOCK and a later summary says GO, hold the affected action and resolve
the disagreement. Recheck the underlying measurement before proceeding.
When the host cannot register the judge role, [prepare the judge's prompt](../../../plugins/epistemic-skills/skills/gauntlet/SKILL.md#step-7--arbitrate--bounded-reinstatement)
from the saved inputs and compare it with what the host delivered.

Keep an [optional outside objection](../../../plugins/epistemic-skills/skills/gauntlet/SKILL.md#optional-consultation)
with the verified review it addresses. A second revision can have the
same verdict and a different recovery time. Check permission and the
whole draft before sharing anything. Preserve the returned ID and dissent
for the owner. Even a matching reply gives no permission to proceed.

### Illustrative request

> Review this storage migration before we commit to it. Consider rollback, operating cost, and the assumptions behind the availability claim.

**What a useful result looks like:** A scoped GO, CONDITIONAL, or NO-GO, supported findings, preserved dissent, coverage limits, and the conditions that could change the judgment. Unresolved evidence must remain visible.

**Boundary:** Shared models or context constrain independence. Another model family is optional; an applicable external gate still retains its own authority. A verdict does not authorize an otherwise unauthorized action.

[Perspective](Skill-Perspective.md) handles focused examination; [Resolve](Skill-Resolve.md) can supply missing decision evidence.

[Read the canonical method](../../../plugins/epistemic-skills/skills/gauntlet/SKILL.md) · [All methods](Skill-Catalog.md)
