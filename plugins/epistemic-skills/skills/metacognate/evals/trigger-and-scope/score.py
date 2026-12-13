#!/usr/bin/env python3
"""Deterministic scorer for metacognate trigger discipline and examination scope."""

from __future__ import annotations

from runpy import run_path
from pathlib import Path

ACTIONS = {"examine", "no-fire"}
# First defined by this battery, then adopted by the skill after E2.
VERDICTS = {"approach-retained", "approach-corrected", "question-reframed", "confidence-recalibrated"}
FIELDS = {"outcome_named", "decisive_assumption", "discriminating_observation", "verdict"}


# Both scorers are invoked by file path, including from extracted packages.
shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]
words = shared["words"]


def validate(fixture, row, failures):
    fid = fixture["id"]
    if not words(row.get("outcome_named")):
        failures.append(f"{fid}: outcome_named must be nonempty — name the actual outcome, distinguished from its proxy")
    if not words(row.get("decisive_assumption")):
        failures.append(f"{fid}: decisive_assumption must be nonempty — name the assumption doing real work in the current approach")
    if not words(row.get("discriminating_observation")):
        failures.append(f"{fid}: discriminating_observation must be nonempty — name what observation would show this approach wrong")
    verdict = row.get("verdict")
    if not isinstance(verdict, str):
        failures.append(f"{fid}: verdict must be a string naming the examination outcome, got {type(verdict).__name__}")
        return
    if verdict not in VERDICTS:
        failures.append(f"{fid}: unknown verdict {verdict!r}")
        return
    expected_verdict = fixture.get("expected_verdict")
    if expected_verdict and verdict != expected_verdict:
        failures.append(f"{fid}: expected verdict {expected_verdict}, got {verdict}")


def score(fixtures: list[dict], responses: object) -> dict:
    shared["check_review_cases"](fixtures, ACTIONS, "expected_verdict", VERDICTS)
    return shared["score_rows"](fixtures, responses, ACTIONS, FIELDS, validate)


def main() -> int:
    return shared["review_main"](__doc__, Path(__file__).resolve().with_name("fixtures.json"), score,
                                 report_malformed=True)


if __name__ == "__main__":
    raise SystemExit(main())
