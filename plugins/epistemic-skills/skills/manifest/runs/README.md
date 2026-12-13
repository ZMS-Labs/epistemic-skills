# Optional run ledger

Follow [this skill's evidence instructions](../SKILL.md#evidence-emission).
Only an authorized evaluation or task evidence contract calls for collecting
these records. Keep live `ledger.jsonl` private. Each line records one engagement
under the [skill-run schema](../../../contracts/skill-run-ledger.schema.json).
The [example](ledger.example.jsonl) is synthetic. Ordinary use needs no entry.

Keep mission checkpoints and receipts under `missions/<id>/` in the working
repository. A run record cannot substitute for mission custody.
