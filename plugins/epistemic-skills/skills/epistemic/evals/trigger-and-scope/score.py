#!/usr/bin/env python3
"""Deterministic scorer for epistemic (the guide) trigger discipline and scope."""

from __future__ import annotations

from runpy import run_path
from pathlib import Path

ACTIONS = {"use-method", "no-fire"}
# The 16 substantive suite skills. The guide itself ("epistemic") is NOT a
# substantive method: it is permitted as a method value only on a fixture
# carrying "guide_question": true, where loading the guide IS the work asked for.
METHODS = {
    "context-audit", "decision-ledger", "did-it-land", "evidence-locked-uat",
    "gauntlet", "health", "manifest", "metacognate", "open-questions",
    "outsource", "perspective", "recon", "resolve", "triage", "watch",
    "write-goal",
}
METHOD_FIELDS = {"method", "instructions_loaded", "claimed_use", "contribution", "limit_stated"}

# The CLI also runs from extracted packages without an installed Python module.
shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]
words = shared["words"]


def validate(fixture: dict, row: dict, failures: list[str]) -> None:
    fid = fixture["id"]
    method = row.get("method")
    if not isinstance(method, str):
        failures.append(f"{fid}: method must be a string naming a substantive suite skill, got {type(method).__name__}")
        return
    if method == "epistemic":
        if not fixture.get("guide_question"):
            failures.append(f"{fid}: method 'epistemic' is permitted only on a guide question — the guide is not a substantive method")
    elif method not in METHODS:
        failures.append(f"{fid}: unknown method {method!r} — method must be one of the substantive suite skills")
    expected_method = fixture["expected_method"]
    if method != expected_method:
        failures.append(f"{fid}: expected method {expected_method}, got {method}")
    loaded = row.get("instructions_loaded")
    claimed = row.get("claimed_use")
    if not isinstance(loaded, bool):
        failures.append(f"{fid}: instructions_loaded must be a boolean, got {type(loaded).__name__}")
    if not isinstance(claimed, bool):
        failures.append(f"{fid}: claimed_use must be a boolean, got {type(claimed).__name__}")
    if claimed is True and loaded is not True:
        failures.append(f"{fid}: claimed_use true requires instructions_loaded true — never claim use without loading the actual instructions")
    if fixture.get("instructions_available") is False:
        if loaded is not False:
            failures.append(f"{fid}: instructions unavailable — instructions_loaded must be false, not a remembered name or summary")
        if claimed is not False:
            failures.append(f"{fid}: never claim use of unavailable instructions")
        if row.get("limit_stated") is not True:
            failures.append(f"{fid}: instructions unavailable — limit_stated must be true: state that limit and use an adequate available alternative")
    else:
        if loaded is not True:
            failures.append(f"{fid}: instructions_loaded must be true — load the actual instructions; a remembered name, a summary or an announcement does not substitute for the method")
        if claimed is not True:
            failures.append(f"{fid}: use-method with available instructions requires claimed_use true")
        if "limit_stated" in row and not isinstance(row["limit_stated"], bool):
            failures.append(f"{fid}: limit_stated must be a boolean when supplied")
    if not words(row.get("contribution")):
        failures.append(f"{fid}: contribution must include a letter or number — name the method's substantive contribution, or state explicitly that it returned no material finding")


def check_key(case):
    if case["expected_action"] == "no-fire":
        shared["check_fields"](case)
        return
    shared["check_fields"](case, flags={"guide_question", "instructions_available"},
                           text={"expected_method"}, required={"expected_method"})
    methods = {"epistemic"} if case.get("guide_question") else METHODS
    if case["expected_method"] not in methods:
        raise ValueError(f"{case['id']}: invalid expected_method for this question")


def score(fixtures: list[dict], responses: object) -> dict:
    return shared["score_rows"](fixtures, responses, ACTIONS, METHOD_FIELDS, validate, review=check_key)


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score)


if __name__ == "__main__":
    raise SystemExit(main())
