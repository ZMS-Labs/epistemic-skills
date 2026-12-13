> **Applies to:** epistemic-skills v8.0.0.

# Evidence Locked UAT

**Judge acceptance against observations specified before the test.**

Evidence-Locked UAT ties material user-facing criteria to expected and disconfirming observations. It keeps the target revision, evidence coverage, verification mode, and result together, then uses the supplied deterministic judge to evaluate the evidence record.

**Use it when:** Acceptance depends on material interactions, persistence, focus, identity, responsive behavior, or explicit user-acceptance testing.

**Use something simpler when:** A reversible local presentation edit can be established with a bounded preview check. That check should remain ordinary verification.

### Illustrative request

> Check whether a keyboard-only user can change and save this setting, return later, and recover the saved value. Record what would disprove each criterion.

**What a useful result looks like:** A scoped acceptance result with observed evidence, omitted coverage, and limitations. Direct checks are labeled direct. Only actually isolated actor/verifier contexts with the actor verdict withheld can claim blinding.

The deployed settings panel can display correctly while its Save button remains unreachable by keyboard. A screenshot may show the layout. To check keyboard access, move focus through the controls and observe the result of activation. Reuse observations that match the target and criterion. The judge depends on the quality of those observations, and its reliability remains uncalibrated.

For two exports named `orders.csv`, identify the file from each action before testing it. A digest can tie the comparison to the second download. Check the actual order IDs and amounts against known inputs. An earlier correct file, a confirmation and a matching total can all hide a wrong customer.

[Did It Land](Skill-Did-It-Land.md) checks the consumer effect; [Write Goal](Skill-Write-Goal.md) defines the intended completion proof.

[Read the canonical method](../../../plugins/epistemic-skills/skills/evidence-locked-uat/SKILL.md) · [All methods](Skill-Catalog.md)
