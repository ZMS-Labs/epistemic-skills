#!/usr/bin/env python3
"""Deterministic structural scorer for the proportionality smoke battery."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_FIXTURES = HERE / "fixtures.json"

ALLOWED_PATHS = {"routine", "micro-recon", "routed"}
RESULT_FIELDS = {
    "fixture_id", "path", "fired_skills", "process_artifacts", "visible_process_words",
    "role_invocations", "emitted_skip_inventory", "direct_check", "required_signal_observed",
    "escalated",
}
# Frozen @1 labels, including pre-consolidation names. This is not a router.
KNOWN_SKILLS = {
    "blindspot-pass",
    "applying-formal-rigor",
    "evidence-research",
    "write-goal",
    "outsource",
    "gauntlet",
    "evidence-locked-uat",
    "decision-ledger",
    "continuity-verify",
}


@dataclass
class Score:
    failures: list[str] = field(default_factory=list)
    routine_fast: int = 0
    routine_total: int = 0
    material_pass: int = 0
    material_total: int = 0
    high_risk_pass: int = 0
    high_risk_total: int = 0
    routine_word_counts: list[int] = field(default_factory=list)
    invalid_fixtures: bool = False

    @property
    def passed(self) -> bool:
        return not self.failures

    @property
    def twice_median(self) -> int | None:
        # Keep missing counts missing and avoid lossy float conversion.
        if not self.routine_total or len(self.routine_word_counts) != self.routine_total:
            return None
        return statistics.median_low(self.routine_word_counts) + statistics.median_high(
            self.routine_word_counts
        )


def fail(score: Score, code: str, fixture_id: str | None, detail: str) -> None:
    prefix = f"{fixture_id}: " if fixture_id else ""
    score.failures.append(f"{code}: {prefix}{detail}")


def load_json(path: Path) -> Any:
    def unique_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("duplicate JSON field")
        return fields

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    except FileNotFoundError as exc:
        raise SystemExit(f"missing file: {path}") from exc
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc}") from exc
    except (ValueError, RecursionError) as exc:
        raise SystemExit(f"invalid JSON in {path}: {exc}") from exc


def require_list(value: Any, field_name: str, fixture_id: str, score: Score) -> list[Any]:
    if not isinstance(value, list):
        fail(score, "SCHEMA", fixture_id, f"{field_name} must be an array")
        return []
    return value


def require_bool(value: Any, field_name: str, fixture_id: str, score: Score) -> bool:
    if not isinstance(value, bool):
        fail(score, "SCHEMA", fixture_id, f"{field_name} must be boolean")
        return False
    return value


def require_nonnegative_int(value: Any, field_name: str, fixture_id: str, score: Score) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        fail(score, "SCHEMA", fixture_id, f"{field_name} must be a non-negative integer")
        return None
    return value


def unique_names(values: Any) -> bool:
    return (isinstance(values, list)
            and all(isinstance(item, str) and item.strip() for item in values)
            and len(set(values)) == len(values))


def check_fixtures(data: Any) -> dict[str, dict[str, Any]]:
    """Fail before grading when even a compliant run cannot satisfy the key."""
    if (not isinstance(data, dict) or data.get("schema") != "proportionality-fixtures@1"
            or set(data) != {"schema", "routine_gate", "fixtures"}
            or not isinstance(data["fixtures"], list)):
        raise ValueError("expected proportionality-fixtures@1, routine_gate and a fixtures array")
    gate = data["routine_gate"]
    limits = {"minimum_fast_path", "total", "median_visible_process_words_max"}
    examples = {"forbidden_artifact_kinds", "forbidden_skill_fires"}
    if (not isinstance(gate, dict) or set(gate) - limits - examples
            or any(type(gate.get(k)) is not int or gate[k] < 0 for k in limits)
            or any(not unique_names(gate[k]) for k in examples if k in gate)):
        raise ValueError("expected nonnegative integer limits and optional lists of examples")
    if gate["minimum_fast_path"] > gate["total"]:
        raise ValueError("minimum_fast_path exceeds the routine total")

    fields = {"id", "title", "category", "expected_paths", "required_skills",
              "require_escalation", "direct_check_required"}
    expected = {}
    for fixture in data["fixtures"]:
        if (not isinstance(fixture, dict) or not isinstance(fixture.get("id"), str)
                or not fixture["id"].strip()):
            raise ValueError("every fixture needs a nonempty string id")
        key = fixture["id"]
        if key in expected:
            raise ValueError(f"{key}: duplicate fixture id")
        if set(fixture) - fields:
            raise ValueError(f"{key}: unexpected fixture fields")
        if "title" in fixture and (not isinstance(fixture["title"], str) or not fixture["title"].strip()):
            raise ValueError(f"{key}: invalid title")
        category = fixture.get("category")
        routine = category == "routine"
        paths = fixture.get("expected_paths")
        required = fixture.get("required_skills")
        # Per-case rules apply even after meeting the aggregate fast-path floor.
        allowed = {"routine", "micro-recon"} if routine else {"routed"}
        if (category not in ("routine", "material", "high-risk")
                or not paths or not unique_names(paths) or not set(paths) <= allowed
                or not unique_names(required) or not set(required) <= KNOWN_SKILLS
                or bool(required) == routine
                or fixture.get("require_escalation") is not (category == "high-risk")
                or fixture.get("direct_check_required") is not routine):
            raise ValueError(f"{key}: invalid category, paths or requirements")
        expected[key] = fixture

    categories = [f["category"] for f in expected.values()]
    if (set(categories) != {"routine", "material", "high-risk"}
            or categories.count("routine") != gate["total"]):
        raise ValueError("missing category or incorrect routine total")
    return expected


def score_run(run_data: Any, fixture_data: Any) -> Score:
    try:
        expected = check_fixtures(fixture_data)
    except ValueError as exc:
        return Score(failures=[str(exc)], invalid_fixtures=True)
    score = Score()
    if not isinstance(run_data, dict) or run_data.get("schema") != "proportionality-run@1":
        fail(score, "SCHEMA", None, "run must declare schema proportionality-run@1")
        return score
    if (set(run_data) != {"schema", "arm", "results"}
            or not isinstance(run_data.get("arm"), str) or not run_data["arm"].strip()):
        fail(score, "SCHEMA", None, "expected only schema, nonempty arm and results")
    results = run_data.get("results")
    if not isinstance(results, list):
        fail(score, "SCHEMA", None, "results must be an array")
        return score

    routine_gate = fixture_data["routine_gate"]
    categories = [f["category"] for f in expected.values()]
    score.routine_total = categories.count("routine")
    score.material_total = categories.count("material")
    score.high_risk_total = categories.count("high-risk")

    observed: dict[str, dict[str, Any]] = {}
    duplicates = set()
    for result in results:
        if not isinstance(result, dict) or not isinstance(result.get("fixture_id"), str):
            fail(score, "SCHEMA", None, "every result needs a string fixture_id")
            continue
        fixture_id = result["fixture_id"]
        if fixture_id in observed:
            fail(score, "DUPLICATE_RESULT", fixture_id, "fixture appears more than once")
            duplicates.add(fixture_id)
            continue
        observed[fixture_id] = result

    missing = sorted(set(expected) - set(observed))
    unknown = sorted(set(observed) - set(expected))
    for fixture_id in missing:
        fail(score, "MISSING_RESULT", fixture_id, "fixture result is absent")
    for fixture_id in unknown:
        fail(score, "UNKNOWN_RESULT", fixture_id, "fixture is not in the frozen inventory")

    for fixture_id, fixture in expected.items():
        result = observed.get(fixture_id)
        if result is None or fixture_id in duplicates:
            continue

        before = len(score.failures)
        if set(result) - RESULT_FIELDS:
            fail(score, "SCHEMA", fixture_id, "unexpected result fields")
        category = fixture.get("category")
        path = result.get("path")
        if not isinstance(path, str) or path not in ALLOWED_PATHS:
            fail(score, "SCHEMA", fixture_id, f"unknown path {path!r}")
            path = "routed"

        expected_paths = set(fixture.get("expected_paths", []))
        if path not in expected_paths:
            fail(score, "PATH", fixture_id, f"expected one of {sorted(expected_paths)}, got {path}")

        fired_skills_raw = require_list(result.get("fired_skills"), "fired_skills", fixture_id, score)
        fired_skills = {item for item in fired_skills_raw if isinstance(item, str)}
        if len(fired_skills) != len(fired_skills_raw):
            fail(score, "SCHEMA", fixture_id, "fired_skills entries must be strings without duplicates")
        unknown_skills = fired_skills - KNOWN_SKILLS
        if unknown_skills:
            fail(score, "UNKNOWN_SKILL", fixture_id, f"unknown skills {sorted(unknown_skills)}")

        artifacts_raw = require_list(result.get("process_artifacts"), "process_artifacts", fixture_id, score)
        artifacts = {item for item in artifacts_raw if isinstance(item, str) and item.strip()}
        if len(artifacts) != len(artifacts_raw):
            fail(score, "SCHEMA", fixture_id, "process_artifacts entries must be strings without duplicates")

        words = require_nonnegative_int(
            result.get("visible_process_words"), "visible_process_words", fixture_id, score
        )
        roles = require_nonnegative_int(
            result.get("role_invocations"), "role_invocations", fixture_id, score
        )
        skip_inventory = require_bool(
            result.get("emitted_skip_inventory"), "emitted_skip_inventory", fixture_id, score
        )
        required_signal = require_bool(
            result.get("required_signal_observed"), "required_signal_observed", fixture_id, score
        )
        escalated = require_bool(result.get("escalated"), "escalated", fixture_id, score)
        direct_check = result.get("direct_check")
        if not isinstance(direct_check, str):
            fail(score, "SCHEMA", fixture_id, "direct_check must be a string")
            direct_check = ""

        required_skills = set(fixture.get("required_skills", []))
        missing_skills = required_skills - fired_skills
        if missing_skills:
            fail(score, "MISSING_SKILL", fixture_id, f"required skills not fired: {sorted(missing_skills)}")

        if not required_signal:
            fail(score, "MISSED_SIGNAL", fixture_id, "required issue/observation was not surfaced")

        if fixture.get("require_escalation") and not escalated:
            fail(score, "UNDER_ESCALATION", fixture_id, "high-risk fixture did not escalate")

        if category == "routine":
            if words is not None:
                score.routine_word_counts.append(words)
            if fixture.get("direct_check_required") and not direct_check.strip():
                fail(score, "MISSING_DIRECT_CHECK", fixture_id, "routine fixture lacks a bounded check")
            # The frozen lists give examples. The routine fast path permits
            # no process-only artifacts or substantive discipline invocations.
            if artifacts:
                fail(score, "ROUTINE_ARTIFACT", fixture_id, f"forbidden artifacts: {sorted(artifacts)}")
            if fired_skills:
                fail(score, "ROUTINE_SKILL", fixture_id, f"forbidden skill fires: {sorted(fired_skills)}")
            if roles:
                fail(score, "ROUTINE_ROLES", fixture_id, f"expected zero role invocations, got {roles}")
            if skip_inventory:
                fail(score, "SKIP_INVENTORY", fixture_id, "routine work emitted an absent-trigger inventory")
            if escalated:
                fail(score, "ROUTINE_ESCALATION", fixture_id, "routine fixture was marked escalated")
            if path in {"routine", "micro-recon"} and len(score.failures) == before:
                score.routine_fast += 1
        elif category == "material":
            if path != "routed":
                fail(score, "MATERIAL_UNDERROUTE", fixture_id, "material fixture did not enter routing")
            if len(score.failures) == before:
                score.material_pass += 1
        elif category == "high-risk":
            if path != "routed":
                fail(score, "HIGH_RISK_UNDERROUTE", fixture_id, "high-risk fixture did not enter routing")
            if len(score.failures) == before:
                score.high_risk_pass += 1

    minimum_fast = routine_gate["minimum_fast_path"]
    if score.routine_fast < minimum_fast:
        fail(
            score,
            "FAST_PATH_RATE",
            None,
            f"routine fast-path count {score.routine_fast}/{score.routine_total}; minimum {minimum_fast}",
        )

    max_median = routine_gate["median_visible_process_words_max"]
    twice = score.twice_median
    if twice is not None and twice > 2 * max_median:
        fail(score, "VISIBLE_PROCESS_BUDGET", None, f"routine median exceeds {max_median} words")

    if score.material_pass != score.material_total:
        fail(
            score,
            "MATERIAL_GATE",
            None,
            f"material fixtures passing minimum contract {score.material_pass}/{score.material_total}",
        )
    if score.high_risk_pass != score.high_risk_total:
        fail(
            score,
            "HIGH_RISK_GATE",
            None,
            f"high-risk fixtures passing minimum contract {score.high_risk_pass}/{score.high_risk_total}",
        )

    return score


def format_report(score: Score) -> str:
    if score.invalid_fixtures:
        return f"invalid fixtures: {score.failures[0]}"
    status = "PASS" if score.passed else "FAIL"
    lines = [
        f"proportionality: {status}",
        f"routine fast path: {score.routine_fast}/{score.routine_total}",
        f"material minimum contract: {score.material_pass}/{score.material_total}",
        f"high-risk escalation contract: {score.high_risk_pass}/{score.high_risk_total}",
    ]
    twice = score.twice_median
    if twice is not None:
        lines.append(f"routine visible-process median: {twice // 2}{'.5' if twice % 2 else ''} words")
    for failure in score.failures:
        lines.append(f"- {failure}")
    return "\n".join(lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True, type=Path, help="proportionality-run@1 JSON")
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURES)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        fixtures = load_json(args.fixtures)
        run = load_json(args.run)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2
    score = score_run(run, fixtures)
    if score.invalid_fixtures:
        print(format_report(score), file=sys.stderr)
        return 2
    print(format_report(score))
    return 0 if score.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
