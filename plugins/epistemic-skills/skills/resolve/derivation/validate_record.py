#!/usr/bin/env python3
"""Stdlib structural validator for formal-rigor-record@2.

This validates the envelope and cross-field invariants. It never attests that
the derivations are true.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


FAMILIES = {f"P{i}" for i in range(1, 10)}
TIERS = {"standard", "high-assurance"}
COVERAGE_STATES = {"fired", "not-applicable", "unmapped"}
RESULT_STATES = {"established", "refuted", "conditional", "incomplete"}
OUTCOMES = {"dominance", "pareto-set", "conditional", "underdetermined", "reversal", "reversible-probe"}
REQUIRED_NEVER_ATTESTS = {
    "derivation-correctness-by-envelope",
    "empirical-fact-without-observation",
    "gauntlet-independence",
}
RECORD_FIELDS = {
    "record", "subject", "valid_while", "coverage_limits", "rigor",
    "decision_frame", "coverage", "derivations", "empirical_closure",
    "synthesis", "never_attests",
}
SOURCE_FIELDS = {"primary_theory", "official_product_docs"}
DERIVATION_FIELDS = {
    "id", "module", "construct", "sources", "model", "preconditions",
    "fact_mapping", "steps", "result", "counterexample", "residual_mismatch",
}


def unique_fields(pairs: list[tuple[str, Any]]) -> dict:
    """A repeated field could silently replace a source declaration."""
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def _mapping(value: Any, path: str, errors: list[str]) -> dict:
    if not isinstance(value, dict):
        errors.append(f"{path}: expected object")
        return {}
    return value


def _list(value: Any, path: str, errors: list[str]) -> list:
    if not isinstance(value, list):
        errors.append(f"{path}: expected array")
        return []
    return value


def _required(obj: dict, fields: set[str], path: str, errors: list[str]) -> None:
    for field in sorted(fields - set(obj)):
        errors.append(f"{path}.{field}: missing")


def check_sources(record: dict) -> tuple[dict[str, set[str]], list[str]]:
    """Return official documentation IDs by derivation, never other source lists."""
    errors: list[str] = []
    official: dict[str, set[str]] = {}
    for field in sorted(record.keys() - RECORD_FIELDS):
        errors.append(f"$.{field}: unexpected record field")
    for index, item in enumerate(_list(record.get("derivations"), "$.derivations", errors)):
        if not isinstance(item, dict):
            continue  # Both callers report malformed derivation rows.
        path = f"$.derivations[{index}]"
        for field in sorted(item.keys() - DERIVATION_FIELDS):
            errors.append(f"{path}.{field}: unexpected derivation field")
        sources = _mapping(item.get("sources"), f"{path}.sources", errors)
        _required(sources, SOURCE_FIELDS, f"{path}.sources", errors)
        for field in sorted(sources.keys() - SOURCE_FIELDS):
            errors.append(f"{path}.sources.{field}: unexpected source field")
        for field in sorted(SOURCE_FIELDS & sources.keys()):
            key = f"{path}.sources.{field}"
            ids = _list(sources[field], key, errors)
            if any(not isinstance(pin, str) or not pin.strip() for pin in ids):
                errors.append(f"{key}: expected non-blank source IDs")
            elif len(set(ids)) != len(ids):
                errors.append(f"{key}: duplicate source ID")
        derivation_id = item.get("id")
        if not isinstance(derivation_id, str) or not derivation_id.strip() or derivation_id in official:
            errors.append(f"{path}.id: expected a unique non-blank derivation ID")
        elif not errors:
            official[derivation_id] = set(sources["official_product_docs"])
    return ({} if errors else official), errors


def check_alternatives(value: Any, errors: list[str], *, require_null: bool = False) -> set[str]:
    """Collect exact IDs. A fixture can require a fork even for a single proposal."""
    path = "$.decision_frame.alternatives"
    alternatives = _list(value, path, errors)
    if not alternatives:
        errors.append(f"{path}: at least one option is required")
    ids = set()
    status_quo = 0
    for index, item in enumerate(alternatives):
        key = f"{path}[{index}]"
        option = _mapping(item, key, errors)
        name = option.get("id")
        if not isinstance(name, str) or not name.strip() or name in ids:
            errors.append(f"{key}.id: expected a unique non-blank alternative ID")
        else:
            ids.add(name)
        if option.get("kind") == "null-option":
            status_quo += 1
        elif option.get("kind") != "option":
            errors.append(f"{key}.kind: expected option or null-option")
        if not isinstance(option.get("description"), str) or not option["description"].strip():
            errors.append(f"{key}.description: expected a non-blank description")
    if len(alternatives) == 1 and status_quo:
        errors.append(f"{path}: single-option justification must name the proposed option")
    if (require_null or len(alternatives) > 1) and status_quo != 1:
        errors.append(f"{path}: a decision fork requires exactly one null-option")
    return ids


def check_selection(value: Any, ids: set[str], errors: list[str]) -> dict:
    """A status quo ID (even the string "null") is a choice. JSON null is not."""
    synthesis = _mapping(value, "$.synthesis", errors)
    _required(synthesis, {"outcome", "selected_option"}, "$.synthesis", errors)
    outcome = synthesis.get("outcome")
    choice = synthesis.get("selected_option")
    if not isinstance(outcome, str) or outcome not in OUTCOMES:
        errors.append("$.synthesis.outcome: invalid outcome")
    if choice is not None and (not isinstance(choice, str) or choice not in ids):
        errors.append("$.synthesis.selected_option: expected an exact alternative ID or null")
    if outcome == "dominance" and choice is None:
        errors.append("$.synthesis.selected_option: dominance must name an alternative")
    if outcome in ("pareto-set", "underdetermined", "reversible-probe") and choice is not None:
        errors.append(f"$.synthesis.selected_option: {outcome} selects no option")
    return synthesis


def validate_record(value: Any) -> list[str]:
    errors: list[str] = []
    record = _mapping(value, "$", errors)
    if errors:
        return errors
    if record.get("record") != "formal-rigor-record@2":
        errors.append("$.record: expected formal-rigor-record@2")
    _required(record, RECORD_FIELDS, "$", errors)

    subject = _mapping(record.get("subject"), "$.subject", errors)
    _required(subject, {"ref", "revision"}, "$.subject", errors)
    if not isinstance(subject.get("ref"), str) or not subject.get("ref"):
        errors.append("$.subject.ref: expected non-empty string")
    revision = subject.get("revision")
    if revision is not None and (not isinstance(revision, str) or not revision):
        errors.append("$.subject.revision: expected non-empty string or null")
    valid_while = _list(record.get("valid_while"), "$.valid_while", errors)
    if revision is None and "subject-revision-unchanged" in valid_while:
        errors.append("$.valid_while: null revision cannot claim subject-revision-unchanged")
    if revision is not None and "subject-revision-unchanged" not in valid_while:
        errors.append("$.valid_while: pinned revision requires subject-revision-unchanged")
    coverage_limits = _list(record.get("coverage_limits"), "$.coverage_limits", errors)
    if revision is None and not coverage_limits:
        errors.append("$.coverage_limits: null revision requires an explicit freshness limit")

    rigor = _mapping(record.get("rigor"), "$.rigor", errors)
    _required(rigor, {"tier", "trigger", "tier_reason"}, "$.rigor", errors)
    if not isinstance(rigor.get("tier"), str) or rigor.get("tier") not in TIERS:
        errors.append("$.rigor.tier: expected standard or high-assurance")
    for field in ("trigger", "tier_reason"):
        if not isinstance(rigor.get(field), str) or not rigor.get(field):
            errors.append(f"$.rigor.{field}: expected non-empty string")

    frame = _mapping(record.get("decision_frame"), "$.decision_frame", errors)
    _required(frame, {
        "question", "system_boundary", "actors", "alternatives",
        "hard_constraints", "authorized_objectives", "priority_rule",
        "assumptions", "empirical_premises", "uncertainty_posture",
    }, "$.decision_frame", errors)
    option_ids = check_alternatives(frame.get("alternatives"), errors)
    priority = _mapping(frame.get("priority_rule"), "$.decision_frame.priority_rule", errors)
    if not priority.get("kind") or not priority.get("authority_ref"):
        errors.append("$.decision_frame.priority_rule: kind and authority_ref are required")

    coverage = _list(record.get("coverage"), "$.coverage", errors)
    rows = [row for row in coverage if isinstance(row, dict)]
    families = [row.get("family") for row in rows]
    if len(coverage) != 9 or not all(isinstance(f, str) for f in families) or set(families) != FAMILIES:
        errors.append("$.coverage: expected exactly one row for each P1-P9")
    unmapped_families: list[str] = []
    for index, row in enumerate(rows):
        path = f"$.coverage[{index}]"
        _required(row, {"family", "status", "modules", "reason"}, path, errors)
        status = row.get("status")
        modules = _list(row.get("modules"), f"{path}.modules", errors)
        if not isinstance(status, str) or status not in COVERAGE_STATES:
            errors.append(f"{path}.status: invalid coverage state")
        if status == "fired" and not modules:
            errors.append(f"{path}.modules: fired family requires a module")
        if status != "fired" and modules:
            errors.append(f"{path}.modules: non-fired family cannot name modules")
        if not isinstance(row.get("reason"), str) or not row.get("reason"):
            errors.append(f"{path}.reason: expected non-empty string")
        if status == "unmapped" and isinstance(row.get("family"), str):
            unmapped_families.append(row["family"])
    for family in unmapped_families:
        if not any(family in str(limit) for limit in coverage_limits):
            errors.append(f"$.coverage_limits: unmapped {family} requires a named limit")

    _, source_errors = check_sources(record)
    errors.extend(source_errors)
    derivations = record.get("derivations")
    if not isinstance(derivations, list):
        derivations = []
    for index, item in enumerate(derivations):
        path = f"$.derivations[{index}]"
        derivation = _mapping(item, path, errors)
        _required(derivation, DERIVATION_FIELDS, path, errors)
        if not _list(derivation.get("preconditions"), f"{path}.preconditions", errors):
            errors.append(f"{path}.preconditions: at least one is required")
        if not _list(derivation.get("fact_mapping"), f"{path}.fact_mapping", errors):
            errors.append(f"{path}.fact_mapping: at least one is required")
        result = _mapping(derivation.get("result"), f"{path}.result", errors)
        if not isinstance(result.get("state"), str) or result.get("state") not in RESULT_STATES or not result.get("statement"):
            errors.append(f"{path}.result: valid state and statement are required")

    empirical = _mapping(record.get("empirical_closure"), "$.empirical_closure", errors)
    if empirical.get("state") not in ("not-required", "pending", "observed", "post-hoc-weaker", "blocked"):
        errors.append("$.empirical_closure.state: invalid state")
    _list(empirical.get("tests"), "$.empirical_closure.tests", errors)

    synthesis = check_selection(record.get("synthesis"), option_ids, errors)
    _required(synthesis, {"basis", "conditions", "concessions", "recovery_moves"}, "$.synthesis", errors)
    if unmapped_families and synthesis.get("outcome") == "dominance":
        errors.append("$.synthesis.outcome: dominance forbidden with unmapped terrain")

    never_attests = _list(record.get("never_attests"), "$.never_attests", errors)
    if not all(isinstance(item, str) for item in never_attests) or not REQUIRED_NEVER_ATTESTS <= set(never_attests):
        errors.append("$.never_attests: required non-attestation boundaries missing")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.record.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1
    errors = validate_record(value)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("formal-rigor-record@2: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
