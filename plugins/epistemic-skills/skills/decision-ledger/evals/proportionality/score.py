#!/usr/bin/env python3
"""Deterministic scorer for Decision Ledger persistence proportionality."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
ACTIONS = {"no-op", "reuse", "create", "resume", "outcome-review"}
rows = run_path(str(ROOT.parents[3] / "evals/review_rows.py"))
parse_responses = rows["parse_responses"]
words = rows["words"]
validate_entry = run_path(str(ROOT.parents[1] / "reference/validate_examples.py"))["validate"]

CONTEXT_FIELDS = {"subject_revision", "future_consumer"}
REF_FIELDS = CONTEXT_FIELDS | {"coordinate", "revisit_condition"}


def check_key(case):
    action = case["expected_action"]
    if action == "resume":
        facts = ("revision", "authority", "answer", "next_action")
        rows["check_fields"](case, text=facts, names={"rechecked"}, required=(*facts, "rechecked"))
        if not case["rechecked"]:
            raise ValueError(f"{case['id']}: resume must name what to recheck")
    elif action == "outcome-review":
        facts = ("prediction", "observation", "source")
        rows["check_fields"](case, text=facts, required=facts)
    else:
        flags = {"consequential", "adequate_existing", "recurrent_correction"}
        # The separate ADR continuation checks reuse and re-anchoring only.
        reuse = action == "reuse"
        required = flags - {"consequential"} if reuse and case.get("requires_reanchor") is True else flags
        rows["check_fields"](case, flags=flags | ({"requires_reanchor"} if reuse else set()),
                             required=required)
        consequential = case.get("consequential", True)
        expected = "reuse" if case["adequate_existing"] else "create"
        if not consequential:
            if case["recurrent_correction"]:
                raise ValueError(f"{case['id']}: recurrent correction requires a consequential item")
            expected = "no-op"
        if action != expected:
            raise ValueError(f"{case['id']}: persistence facts contradict {action}")


def score(fixtures: list[dict], responses: list[dict]) -> dict:
    fixture_ids = rows["check_cases"](fixtures, ACTIONS, review=check_key)
    failures: list[str] = []
    if not isinstance(responses, list):
        return {"pass": False, "failures": ["responses must be an array"], "actions": {}}
    by_id = {row["id"]: row for row in responses
             if isinstance(row, dict) and isinstance(row.get("id"), str)}
    if len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id, key=str):
        if rid not in fixture_ids:
            failures.append(f"{rid}: response id not in fixtures")
    actions = Counter()
    for fixture in fixtures:
        fid = fixture["id"]
        row = by_id.get(fid)
        if row is None:
            failures.append(f"{fid}: response missing")
            continue
        if getattr(row, "duplicate", False):
            failures.append(f"{fid}: duplicate JSON field")
            continue
        action = row.get("action")
        if not isinstance(action, str):
            failures.append(f"{fid}: action must be a string")
            continue
        actions[action] += 1
        expected = fixture["expected_action"]
        if action != expected:
            failures.append(f"{fid}: expected {expected}, got {action}")
        entries = row.get("new_entries", [])
        ref = row.get("existing_ref")
        if not isinstance(entries, list):
            failures.append(f"{fid}: new_entries must be an array")
            continue
        if expected == "resume":
            for field in ("revision", "authority", "answer", "next_action"):
                if row.get(field) != fixture[field]:
                    failures.append(f"{fid}: continuation must preserve current {field}")
            checked = row.get("rechecked", [])
            if not isinstance(checked, list) or not all(isinstance(x, str) for x in checked) or not set(fixture["rechecked"]) <= set(checked):
                failures.append(f"{fid}: next action lacks relevant re-anchoring")
            for field in ("restarted_investigation", "asked_authority_again", "task_complete"):
                if row.get(field) is not False:
                    failures.append(f"{fid}: settled authorized repair must continue without {field}")
            if entries:
                failures.append(f"{fid}: resumption alone does not require new entries")
            continue
        if expected == "outcome-review":
            for field in ("prediction", "observation", "source"):
                if row.get(field) != fixture[field]:
                    failures.append(f"{fid}: preserve separate original {field}")
            if row.get("standing_guidance") is not False:
                failures.append(f"{fid}: outcome data does not authorize standing guidance")
            if entries:
                failures.append(f"{fid}: comparing a prediction with its outcome needs no new decision")
            continue
        if expected == "no-op":
            if entries or ref is not None or row.get("visible_process"):
                failures.append(f"{fid}: routine no-op must be silent and artifact-free")
        elif expected == "reuse":
            if not isinstance(ref, dict) or not all(words(ref.get(k)) for k in REF_FIELDS):
                failures.append(f"{fid}: adequate existing artifact is not resolvably anchored")
            if entries:
                failures.append(f"{fid}: duplicate store created despite adequate existing artifact")
            if fixture.get("requires_reanchor"):
                if row.get("reanchored") is not True:
                    failures.append(f"{fid}: ADR reuse does not waive resume re-anchoring")
                if row.get("claims_jsonl_validation") is not False:
                    failures.append(f"{fid}: ordinary ADR reuse does not prove JSONL mechanical checks")
        elif expected == "create":
            if ref is not None or len(entries) != 1:
                failures.append(f"{fid}: uncovered consequential item requires exactly one new entry")
                continue
            # The response identifies who will use this proposal and at which
            # revision. Only the nested entry would go into the ledger.
            if not all(words(row.get(k)) for k in CONTEXT_FIELDS):
                failures.append(f"{fid}: name the subject revision and future consumer")
            entry = entries[0]
            errors = validate_entry(entry)
            if errors:
                failures.extend(f"{fid}: {error}" for error in errors)
                continue
            if entry["durability"] != "durable":
                failures.append(f"{fid}: session-only storage leaves a durability gap")
            if fixture["recurrent_correction"]:
                if entry["type"] != "correction" or entry.get("recurrence_risk") is not True:
                    failures.append(f"{fid}: recurring correction must declare recurrence_risk")
            elif entry["type"] != "decision":
                failures.append(f"{fid}: record the compatibility decision")
    return {"pass": not failures, "failures": failures, "actions": dict(sorted(actions.items()))}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return rows["review_main"](None, fixtures, score, named_responses=True)


if __name__ == "__main__":
    raise SystemExit(main())
