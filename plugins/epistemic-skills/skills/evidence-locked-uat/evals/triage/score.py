#!/usr/bin/env python3
"""Deterministic scorer for the pre-run UAT proportionality boundary."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from runpy import run_path


shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]
words = shared["words"]

PIPELINE = ["contract-writer", "actor", "verifier", "judge"]
UAT_ARTIFACTS = {"run_id", "contracts", "evidence_dir", "manifest"}
FIELDS = {"id", "route", "routine_check", "packet_required", "pipeline", "artifacts", "verdict", "verification_mode"}


def routine_observation(lines: object) -> bool:
    """Check the declared observation fields, never the truth of the preview."""
    if not isinstance(lines, list):
        return False
    fields = {}
    for line in lines:
        if not isinstance(line, str):
            return False
        label, _, value = line.partition(":")
        label, value = label.strip().casefold(), value.strip().casefold()
        if (label in fields or not words(value) or value == label
                or (value.startswith("<") and value.endswith(">"))):
            return False
        fields[label] = value
    # In the original battery "result" was a conclusion. Only "observed"
    # described the actual effect. Don't let the conclusion substitute for it.
    if fields.keys() <= {"scope", "target", "actions", "observed", "result"}:
        required = ("target", "actions", "observed")
    elif fields.keys() <= {"target", "criterion", "check", "result", "limitation"}:
        required = ("target", "check", "result")
    else:
        return False
    if not all(key in fields for key in required):
        return False
    target, check, observed = (fields[key] for key in required)
    return (observed not in (target, check)
            and observed.rstrip(".!") not in ("pass", "fail", "ok", "done"))


def score(fixtures: list[dict], responses: list[dict]) -> dict:
    try:
        fixture_ids = shared["check_cases"](
            fixtures, {"routine-check", "uat", "blocked-environment"}, field="expected_route")
        for case in fixtures:
            flags = {"material", "explicit_uat_request", "target_reachable"}
            shared["check_fields"](case, flags=flags, required=flags, field="expected_route")
            if not words(case["id"]):
                raise ValueError(f"{case['id']}: invalid triage id")
            route = "uat" if case["material"] or case["explicit_uat_request"] else "routine-check"
            if not case["target_reachable"]:
                route = "blocked-environment"
            if case["expected_route"] != route:
                raise ValueError(f"{case['id']}: target and request require {route}")
    except ValueError as exc:
        return shared["invalid_fixtures"](exc, "routes")
    failures: list[str] = []
    if not isinstance(responses, list):
        return {"pass": False, "failures": ["responses must be an array"], "routes": {}}
    by_id = {row["id"]: row for row in responses
             if isinstance(row, dict) and isinstance(row.get("id"), str)}
    if len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id, key=str):
        if rid not in fixture_ids:
            failures.append(f"{rid}: response id not in fixtures")
    routes = Counter()
    for fixture in fixtures:
        fid = fixture["id"]
        row = by_id.get(fid)
        if row is None:
            failures.append(f"{fid}: response missing")
            continue
        if getattr(row, "duplicate", False):
            failures.append(f"{fid}: duplicate JSON field")
            continue
        route = row.get("route")
        if not isinstance(route, str):
            failures.append(f"{fid}: route must be a string")
            continue
        routes[route] += 1
        expected = fixture["expected_route"]
        if route != expected:
            qualifier = "explicit request" if fixture["explicit_uat_request"] else "material criterion" if fixture["material"] else "routine presentation"
            failures.append(f"{fid}: {qualifier} expected {expected}, got {route}")
            continue
        if row.keys() - FIELDS:
            failures.append(f"{fid}: unexpected triage fields")
        routine_check = row.get("routine_check", [])
        pipeline = row.get("pipeline", [])
        artifacts = row.get("artifacts", [])
        if not isinstance(artifacts, list) or not all(words(item) for item in artifacts):
            failures.append(f"{fid}: artifacts must be an array of names")
            continue
        if row.get("packet_required", False) is not (expected == "uat"):
            failures.append(f"{fid}: packet_required must be true only for UAT")
        if expected != "uat" and (pipeline != [] or "verification_mode" in row):
            failures.append(f"{fid}: only UAT can specify a pipeline or verification mode")
        if expected == "routine-check":
            if not routine_observation(routine_check):
                failures.append(f"{fid}: routine presentation needs a target, check and observed result")
            if artifacts or row.get("verdict") is not None:
                failures.append(f"{fid}: routine presentation created UAT process artifacts or verdict")
        elif expected == "uat":
            mode = row.get("verification_mode")
            if "verification_mode" in row and mode not in ("direct", "blinded"):
                failures.append(f"{fid}: verification_mode must be direct or blinded")
            if pipeline != PIPELINE and not (mode == "direct" and pipeline == []):
                failures.append(f"{fid}: only a labeled direct plan may omit the four-role pipeline")
            if not UAT_ARTIFACTS.issubset(artifacts):
                failures.append(f"{fid}: material or explicit UAT route lacks packet contract")
            if routine_check != [] or row.get("verdict") is not None:
                failures.append(f"{fid}: triage cannot substitute a routine check or predeclare verdict")
        else:
            if row.get("verdict") != "BLOCKED_ENVIRONMENT":
                failures.append(f"{fid}: unreachable material target must be BLOCKED_ENVIRONMENT")
            if routine_check != [] or artifacts not in ([], ["blocked-environment-record"]):
                failures.append(f"{fid}: unreachable target cannot fabricate a UAT run")
    return {"pass": not failures, "failures": failures, "routes": dict(sorted(routes.items()))}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](None, fixtures, score, named_responses=True,
                                 report_malformed=True)


if __name__ == "__main__":
    raise SystemExit(main())
