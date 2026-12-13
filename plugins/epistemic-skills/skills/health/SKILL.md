---
name: health
description: Assess system health against bounds, including after restart. Flag unknowns. Skip single readings, failure diagnosis and checks of a particular change.
metadata:
  hands-to: [triage, decision-ledger]
  event-kinds: [state-readout]
  eligible-when: [evaluation-case, sampled-field-incident]
  outcome-sources: [deterministic-fixture, independent-adjudication]
  collection-mode: observational
  sentinel-fixture: health-unknown-not-ok.json
---

# Health

**Which subjects are within bounds now, and which could we not check?**
Use this assessment for a system overview, before a consequential change,
after a restart, when something feels wrong or before relying on a health
claim. Read a single requested metric directly. Skip routine reversible
local work. Use Triage for the cause of a known failure and Did It Land
for the effect of a particular change.

## Read once where possible

1. **Define coverage.** Use the requested subjects or the declared
   registry. State scope (`local` by default or `all`) and depth
   (`glance` for cheap local checks or `full` for every declared subject).
   Name intentional exclusions. If the registry is unavailable, report
   coverage as `UNKNOWN` and continue with known subjects. A missing
   entry alone cannot establish irrelevance.
2. **Probe or reuse.** Keep the request, instance, time, status and
   value together. Identify inherited readings and their age. Reuse
   a reading while the target, workload and conditions still match.
   A replacement under the same name needs a fresh reading. Preserve
   failed attempts even if a retry succeeds. Continue with other subjects.
3. **Apply the declared bounds.** For a different bound on the same
   sample, reclassify the value. For a later state, refresh the gaps.
   Report one state per applicable subject, highest priority first.

| State in priority order | What to show |
|---|---|
| `CRITICAL` | Observed hard limit violation with value and limit, or a required service confirmed down |
| `UNKNOWN` | Missing observation or bound and the specific reason, such as unreachable, access denied, tool absent or timeout with elapsed time |
| `WARN` | Observed soft limit violation with value and limit, within the hard limit |
| `OK` | Completed probe within the declared bounds |

**Roll up to the highest priority present.** Keep unknowns visible
beside the OK count, even when there is a critical failure. For example,
with twelve in bounds and three unreachable, report `UNKNOWN`, 12 OK and
3 unknown. A failed probe alone cannot establish an outage.

## Return to the task

Briefly acknowledge Health. Give the scope, time, results and limits.
One response may also prove a change took effect if it distinguishes
the requested behavior. Availability alone leaves that question open.

Pass observations to Triage if a cause is needed. Use Decision Ledger
for a consequential decision that needs a durable record. For future
alerts, check the existing Watch commission before adding an observer.
A healthy reading gives no evidence of alert delivery. An unproved
observer may still be running.

Use only authorized probes. Assessment alone grants no repair authority.
Continue any independently authorized repair and verify it.

## Evidence emission

Log usage only if an authorized evaluation or task contract requests it.
Append one private line to this skill's `runs/ledger.jsonl`.
A useful check can leave the next action unchanged.

```json
{"schema":"skill-run@1","ts":"2026-08-07T00:00:00Z","skill":"health","decision":"fired","discipline_engaged":"health","action_changed":false,"example":true}
```

For live data, omit `example`. Record the actual time, method and whether
the next action changed. For `declined`, set `discipline_engaged` to `null`.
Report any write failure and continue independent work.

## Local overlay

Read an adjacent `LOCAL.md` when present. Keep site-specific subjects,
registries, access details and bounds out of this portable file.
