> **Applies to:** epistemic-skills v8.0.0.

# Manifest

**Give interruption-sensitive work a durable chain of custody.**

Manifest keeps a record of authority, scope, protected state, file receipts, checkpoints and the next permitted action. A separate eligible reviewer decides whether the work meets the agreement.

Use it for an existing mission, when you explicitly ask for one, or when the work needs this evidence. Confirm an independent acceptance path before opening.

For an ordinary handoff, a ticket can carry all the evidence and next steps you need.

### Illustrative request

> Manifest this migration with the agreed scope and protected files, and checkpoint it so another session can resume safely.

Another session should be able to find the current grant, check what actually changed and continue authorized work. A clean resume with no receipts proves no file coverage.

### If the grant changes during review

Suppose you reviewed a two-session calendar. The operator added a third session while the bulletin was being checked. All recorded files could still agree with their receipts.

Use `status --with-digest` to keep the checkpoint and its hash together. Pass that hash as `--reviewed-checkpoint` to `approve`, `effect`, `reconcile` or `accept` when acting on the review. If it changed, read the new terms and reconsider the affected decision. Compare the actual bulletin against the current calendar before accepting.

When only creation is authorized, include `--create-only` on the file write. A missing receipt cannot tell you whether a draft already occupies the name. After an interruption, inspect the destination, receipt and checkpoint. The worked example in the package's `contracts/mission-custody/README.md` shows each role's steps.

### When a file was deliberately moved

If `resume` reports drift after an authorized move, verify the new location and record the replacement separately. Use `retire-artifact` for the old path with `--workspace`, `--actor`, `--path`, its latest receipt's `--request-id`, and a `--reason-file` explaining the move. Then run `resume` again. This records the expected absence without deleting or recreating a file. An unexpected reappearance needs a fresh effect or reconciliation.

Existing 7.3 histories need no conversion. Upgrade all readers and writers before the first retirement. Older clients may interpret the missing file as drift and try to restore it.

The mission requires a distinct accepting actor. Changing a name cannot supply that separation. Runtime blocking depends on installed, armed guards. Case-insensitive POSIX custody limits remain documented.

[Decision Ledger](Skill-Decision-Ledger.md) preserves reasoning. [Write Goal](Skill-Write-Goal.md) defines done. See the known limits in [Testing and Evaluations](Testing-and-Evaluations.md).

[Read the canonical method](../../../plugins/epistemic-skills/skills/manifest/SKILL.md) · [All methods](Skill-Catalog.md)
