# Skill engagement records

**Ordinary use needs no run ledger, including for a decline.** The v5
design decision D7 (issue #104, §2) called for a local line on every
engagement. In 8.0, collect one only when an authorized evaluation or
existing task evidence contract calls for engagement data. Follow the
skill's evidence instructions. The `epistemic` usage guide creates no
ledger of its own.

## Keep the task evidence

Produce the proof the task requires. For example, a material Gauntlet
panel needs its [private review record](../skills/gauntlet/runs/README.md)
and verification even when nobody collects usage data. Its optional
`ledger@2` aggregate uses Gauntlet's `runs/ledger.jsonl` after verification.
Keep any separate `skill-run@1` lines in a distinct private file.

An engagement line cannot replace a verdict, mission receipt or
[decision entry](../skills/decision-ledger/SKILL.md#persist-once).
Keep skill-run lines out of `.ledger/entries.jsonl`.
[Event collection](epistemic-data-collection.md) has its own eligibility
rules. None of these records grants permission to act or publish.

## When collection applies

Use the skill's private `runs/ledger.jsonl` unless its instructions specify
a separate destination. Append one [`skill-run@1`](../contracts/skill-run-ledger.schema.json)
JSON object per line. Use the actual ISO 8601 append time in `ts`, the
canonical `skill` name and the observed boolean `action_changed`. A useful
check can leave the next action unchanged.

| `decision` | `discipline_engaged` |
|---|---|
| `fired` | Name of the discipline or instrument actually used |
| `declined` | `null` |

Omit `example` for live data. Only synthetic examples marked
`"example": true` belong in the shipped documentation and
`runs/ledger.example.jsonl`. Never commit live files.
Omit optional `notes` unless needed. Exclude prompts, transcripts,
user prose, raw outputs, secrets, private paths, exact model IDs and
session IDs from every field. No external calibration call is needed.

## Append safely

Use one writer. For concurrent runs, serialize append, flush and sync
or use separate private files and merge once under a single writer.
Preserve prior lines, including malformed ones. Flag any damage and
append new valid records without rewriting history.

If an authorized append fails, report the gap to the evaluation or task
owner. Never claim the record was saved. Continue independent work. Only
hold a dependent step if its evidence contract requires the missing
record. Missing optional telemetry never blocks the task.
