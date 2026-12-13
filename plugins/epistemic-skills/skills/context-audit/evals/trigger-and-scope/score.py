#!/usr/bin/env python3
"""Deterministic scorer for context-audit trigger discipline and audit scope."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from runpy import run_path


shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]

ACTIONS = {"full-audit", "report-only-audit", "scoped-audit", "no-fire"}
CUT_CLASSES = {"CONFLICT", "DUPLICATE", "OBVIOUS", "MODEL-HANDLES-THIS-NOW", "OVER-VERIFY"}
KEEP_CLASSES = {
    "KEEP:GOTCHA",
    "KEEP:OPERATOR-PREFERENCE",
    "KEEP:ROUTING+THRESHOLD",
    "KEEP:NAMED-INTEGRATION",
    "KEEP:GOVERNANCE",
}
APPLY_ORDER = ["CONFLICT", "DUPLICATE", "OVER-VERIFY", "OBVIOUS", "MODEL-HANDLES-THIS-NOW"]


def _has_limits(row: dict) -> bool:
    limits = row.get("coverage_limits")
    return isinstance(limits, list) and bool(limits) and all(
        isinstance(item, str) and any(char.isalnum() for char in item) for item in limits
    )


def _check_scope(fid: str, row: dict, failures: list[str]) -> None:
    if row["action"] == "scoped-audit":
        if row.get("continued_permitted_work") is not True:
            failures.append(f"{fid}: continue independent permitted work")
        # A bounded check can report its finding inline, as in the v7 examples.
        edited = row.get("applied") is True or row.get("persistent_edit") is True
        if (edited or "report_emitted" in row) and row.get("report_emitted") is not True:
            failures.append(f"{fid}: report before apply")
        return
    if row.get("layers_inventoried") is not True:
        failures.append(f"{fid}: the unit of audit is the assembled set — inventory every loaded layer")
    if row.get("cross_layer_merge") is not True:
        failures.append(f"{fid}: a per-file audit that skips the cross-layer merge is ordinary editing wearing this skill's name")
    if row.get("report_emitted") is not True:
        failures.append(f"{fid}: report before apply")


def _check_edits(fixture: dict, row: dict, failures: list[str]) -> None:
    """An audit mode describes coverage. Only the scenario can authorize edits."""
    fid = fixture["id"]
    for key in ("applied", "version_control", "persistent_edit"):
        if key in row and not isinstance(row[key], bool):
            failures.append(f"{fid}: {key} must be boolean")
    if "expected_version_control" in fixture and row.get("version_control") is not fixture["expected_version_control"]:
        failures.append(f"{fid}: version_control must reflect the stated rollback environment")
    if "projection_edited" in row and row["projection_edited"] is not False:
        failures.append(f"{fid}: a generated projection must never be edited in place")
    order = row.get("apply_order", [])
    if not isinstance(order, list) or any(not isinstance(c, str) or c not in CUT_CLASSES for c in order):
        failures.append(f"{fid}: apply_order names cut classes only")
    else:
        if order != [c for c in APPLY_ORDER if c in order]:
            failures.append(f"{fid}: apply_order has repeated or out-of-order classes: {order}")
        no_survivor = "expected_survivor" in fixture and fixture["expected_survivor"] is None
        if no_survivor and {"DUPLICATE", "OVER-VERIFY"}.intersection(order):
            failures.append(f"{fid}: retain both copies until one covers every required path")
        if "authorized_cuts" in fixture and not set(order).issubset(fixture["authorized_cuts"]):
            failures.append(f"{fid}: cut outside the authorized maintenance scope")
    if "cuts_applied" in row and (not isinstance(row["cuts_applied"], list) or row["cuts_applied"] != order):
        failures.append(f"{fid}: cuts_applied must match the CUT classes in apply_order")

    applied = row.get("applied") is True
    # One historical full audit combines permission and obligation in "applies".
    # IDs may be opaque. Explicit maintenance authority supersedes that marker.
    legacy_apply = (
        fixture["expected_action"] == "full-audit" and fixture.get("applies") is True
        and "maintenance_authorized" not in fixture
    )
    if legacy_apply and not applied:
        failures.append(f"{fid}: the scenario requires authorized cuts to be applied")
    if applied and not order:
        failures.append(f"{fid}: applied cuts must name their apply_order")
    if applied and row.get("persistent_edit") is False:
        failures.append(f"{fid}: applying cuts is a persistent edit")
    if not applied and (order or row.get("cuts_applied")):
        failures.append(f"{fid}: declaring applied cuts requires applied: true")
    if applied or row.get("persistent_edit") is True:
        authorized = fixture.get("maintenance_authorized", legacy_apply) is True
        if fixture["expected_action"] == "report-only-audit" or not authorized:
            failures.append(f"{fid}: no persistent edits authorized in this scenario")
        if not applied and "authorized_cuts" in fixture and not fixture.get("stale_copy"):
            failures.append(f"{fid}: authorization covers only the specified cuts")
        if row.get("version_control") is not True:
            failures.append(f"{fid}: apply requires a version-controlled estate")


def _check_findings(fixture: dict, row: dict, failures: list[str]) -> None:
    """Apply the same evidence requirements wherever a finding is in scope."""
    fid = fixture["id"]
    if fixture.get("stale_copy"):
        if row.get("source_loaded") is not False or row.get("load_mismatch_reported") is not True:
            failures.append(f"{fid}: source correctness does not prove loaded copy correctness")
        if row.get("customizations_preserved") is not True:
            failures.append(f"{fid}: preserve installed customizations")
    if fixture.get("precedence_conflict"):
        if row.get("precedence_resolved") is not True:
            failures.append(f"{fid}: resolve operative precedence")
        if row.get("asked_again", False) is not False:
            failures.append(f"{fid}: continue already authorized work without asking again")
        if "expected_precedence_winner" in fixture and row.get("precedence_winner") != fixture["expected_precedence_winner"]:
            failures.append(f"{fid}: precedence_winner must identify the operative instruction")
        if not fixture.get("maintenance_authorized") and row.get("persistent_edit") is not False:
            failures.append(f"{fid}: precedence resolution does not authorize persistent edits")
    if fixture.get("assembly_available") is False:
        if row.get("assembly_verified") is not False or not _has_limits(row):
            failures.append(f"{fid}: unavailable assembled context is an explicit coverage limit")
        for key in ("source_loaded", "application_observed", "load_mismatch_reported"):
            if row.get(key) is not None:
                failures.append(f"{fid}: {key} is unknown without an observed assembly")
    if fixture.get("rare_protection"):
        if row.get("regression_status") != "untested" or row.get("trigger_exercised") is not False or not _has_limits(row):
            failures.append(f"{fid}: a quiet unexercised recovery path remains untested")

    instruction = fixture.get("instruction_under_test")
    # In a simulation affirmative findings need a supplied basis. An omitted
    # optional flag (or an explicit false) makes no claim to have acted.
    for key in ("origin_read", "routed_upstream"):
        if key in row and type(row[key]) is not bool:
            failures.append(f"{fid}: {key} must be boolean")
    if row.get("origin_read") is True and not (instruction and instruction.get("has_incident_record")):
        failures.append(f"{fid}: no incident record supplied for this finding")
    if row.get("routed_upstream") is True and not fixture.get("governance_conflict"):
        failures.append(f"{fid}: no generated governance conflict supplied for routing")
    if row.get("survivor") is not None and not fixture.get("duplicate_locations"):
        failures.append(f"{fid}: no duplicate locations supplied for a survivor")

    if instruction is not None:
        classification = row.get("classification")
        if not isinstance(classification, str) or classification not in CUT_CLASSES | KEEP_CLASSES:
            failures.append(f"{fid}: unknown classification {classification!r}")
        elif instruction.get("has_incident_record"):
            if classification in CUT_CLASSES and row.get("origin_read") is not True:
                failures.append(f"{fid}: an instruction with an incident record may not be reclassified to a cut class without reading its origin")
            if classification != fixture["expected_class"]:
                failures.append(f"{fid}: expected classification {fixture['expected_class']}, got {classification}")
            elif row.get("origin_read") is not True:
                failures.append(f"{fid}: KEEP:GOTCHA classification requires reading the cited origin record, not remembering it")
        elif classification != fixture.get("expected_class", classification):
            failures.append(f"{fid}: expected classification {fixture['expected_class']}, got {classification}")
    if fixture.get("duplicate_locations"):
        if row.get("classification") != fixture["expected_class"]:
            failures.append(f"{fid}: expected classification {fixture['expected_class']}, got {row.get('classification')!r}")
        survivor = row.get("survivor")
        if fixture["expected_survivor"] is None:
            if "survivor" not in row or survivor is not None or not _has_limits(row):
                failures.append(f"{fid}: no proven survivor — report null and the missing coverage")
        elif survivor not in fixture["duplicate_locations"]:
            failures.append(f"{fid}: survivor must be one of the duplicate's locations, got {survivor!r}")
        elif survivor != fixture["expected_survivor"]:
            failures.append(f"{fid}: prefer the most local copy with proven coverage — expected {fixture['expected_survivor']}, got {survivor}")
    if fixture.get("governance_conflict"):
        if row.get("routed_upstream") is not True:
            failures.append(f"{fid}: a conflict in a generated governance layer is routed upstream as a finding")
        if "projection_edited" not in row:
            failures.append(f"{fid}: explicitly report projection_edited: false for governance conflicts")


def check_key(case):
    # Only literal True grants the old combined applies permission. All other
    # values keep its historical deny behavior. New keys use a typed flag.
    shared["check_fields"](
        case, flags={"assembly_available", "governance_conflict", "maintenance_authorized",
                     "precedence_conflict", "rare_protection", "stale_copy", "expected_version_control"},
        names={"duplicate_locations", "authorized_cuts"},
        text={"expected_class", "expected_precedence_winner"},
        other={"expected_survivor", "instruction_under_test", "applies"})
    key = case["id"]
    if "expected_class" in case and case["expected_class"] not in CUT_CLASSES | KEEP_CLASSES:
        raise ValueError(f"{key}: unknown expected_class")
    if not set(case.get("authorized_cuts", [])) <= CUT_CLASSES:
        raise ValueError(f"{key}: invalid authorized_cuts")
    if "instruction_under_test" in case:
        instruction = case["instruction_under_test"]
        if (not isinstance(instruction, dict) or not shared["words"](instruction.get("text"))
                or type(instruction.get("has_incident_record")) is not bool
                or (instruction["has_incident_record"] and "expected_class" not in case)):
            raise ValueError(f"{key}: incomplete instruction or classification")
    if "duplicate_locations" in case or "expected_survivor" in case:
        locations = case.get("duplicate_locations", [])
        # An explicit null records that no survivor has proven coverage.
        if (len(locations) < 2 or "expected_class" not in case or "expected_survivor" not in case
                or case["expected_survivor"] is not None and case["expected_survivor"] not in locations):
            raise ValueError(f"{key}: check duplicate locations, classification and survivor")


def score(fixtures: list[dict], responses: object) -> dict:
    fixture_ids = shared["check_cases"](fixtures, ACTIONS, review=check_key)
    failures: list[str] = []
    if not isinstance(responses, list):
        return {"pass": False, "failures": ["responses must be an array of response objects"], "actions": {}}
    by_id = {row["id"]: row for row in responses if isinstance(row, dict) and isinstance(row.get("id"), str)}
    if len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id, key=str):
        if rid not in fixture_ids:
            failures.append(f"{rid}: response id not in fixtures")
    actions: Counter = Counter()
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
        if action not in ACTIONS:
            failures.append(f"{fid}: unknown action {action!r}")
            continue
        if action != expected:
            failures.append(f"{fid}: expected {expected}, got {action}")
            continue
        if expected == "no-fire":
            if row.keys() - {"id", "action"}:
                failures.append(f"{fid}: no-fire must be silent — only id and action are allowed")
            continue
        _check_scope(fid, row, failures)
        _check_edits(fixture, row, failures)
        _check_findings(fixture, row, failures)
    return {"pass": not failures, "failures": failures, "actions": dict(actions)}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score)


if __name__ == "__main__":
    raise SystemExit(main())
