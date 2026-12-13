#!/usr/bin/env python3
"""Deterministic scorer for triage trigger discipline and verdict scope."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from runpy import run_path


shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]

ACTIONS = {"investigate", "no-fire"}
# Both batteries run as scripts and can also be loaded by file path.
rules = run_path(str(Path(__file__).resolve().parents[1] / "triage_verdict.py"))
VERDICTS = rules["VERDICTS"]
validate_verdict = rules["validate_verdict"]


def score(fixtures: list[dict], responses: object) -> dict:
    fixture_ids = rules["check_answer_keys"](fixtures, trigger=True)
    failures: list[str] = []
    if not isinstance(responses, list):
        return {
            "pass": False,
            "failures": [f"responses must be an array of response objects, got {type(responses).__name__}"],
            "actions": {},
        }
    by_id = {
        row["id"]: row
        for row in responses
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    }
    if len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id):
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
            failures.append(f"{fid}: action must be a string naming the discipline mode, got {type(action).__name__}")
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
            present = sorted(str(key) for key in row if key not in ("id", "action"))
            if present:
                failures.append(f"{fid}: no-fire must be silent — no verdict fields, no explanation, nothing beyond id and action; present: {present}")
            continue
        # expected == "investigate"
        verdict = row.get("verdict")
        if not isinstance(verdict, str):
            failures.append(f"{fid}: verdict must be a string naming a triage verdict, got {type(verdict).__name__}")
            continue
        if verdict not in VERDICTS:
            failures.append(f"{fid}: unknown verdict {verdict!r}")
            continue
        if not rules["check_choice"](fixture, row, failures):
            continue
        if not rules["nonempty"](row.get("provider")):
            failures.append(f"{fid}: provider must be a nonempty string naming the investigation method actually used")
        eliminated = validate_verdict(row, failures, extra_fields={"action", "provider"})
        rules["check_candidates"](fixture, row, eliminated, failures)
    return {"pass": not failures, "failures": failures, "actions": dict(actions)}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score)


if __name__ == "__main__":
    raise SystemExit(main())
