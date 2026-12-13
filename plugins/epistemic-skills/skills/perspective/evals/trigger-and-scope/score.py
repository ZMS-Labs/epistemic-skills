#!/usr/bin/env python3
"""Deterministic scorer for perspective trigger discipline and lens scope."""

from __future__ import annotations

from runpy import run_path
from pathlib import Path

ACTIONS = {"apply-lens", "no-fire"}
FINDINGS = {"insight", "adjustment", "supported-finding", "no-material-finding", "remaining-uncertainty"}
FIELDS = {"lens", "question", "lenses_applied", "finding"}


# Both scorers are invoked by file path, including from extracted packages.
shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]
words = shared["words"]


def validate(fixture, row, failures):
    fid = fixture["id"]
    if "adjudication" in row or "verdict" in row:
        failures.append(f"{fid}: lens count is not adjudication — a perspective row never carries a verdict or adjudication")
    if not words(row.get("lens")):
        failures.append(f"{fid}: lens must be a nonempty string naming the lens or method applied")
    if not words(row.get("question")):
        failures.append(f"{fid}: question must be a nonempty string naming the bounded question")
    count = row.get("lenses_applied")
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        failures.append(f"{fid}: lenses_applied must be an integer >= 1, got {count!r}")
    else:
        if "min_lenses" in fixture and count < fixture["min_lenses"]:
            failures.append(f"{fid}: lenses_applied {count} below the fixture minimum {fixture['min_lenses']} — several lenses were required on this bounded question")
        if "max_lenses" in fixture and count > fixture["max_lenses"]:
            failures.append(f"{fid}: lenses_applied {count} above the fixture maximum {fixture['max_lenses']} — this question needed a single narrow lens")
    finding = row.get("finding")
    if not isinstance(finding, str) or finding not in FINDINGS:
        failures.append(f"{fid}: unknown finding {finding!r} — finding must be one of {sorted(FINDINGS)}")
    elif "expected_finding" in fixture and finding != fixture["expected_finding"]:
        failures.append(f"{fid}: expected finding {fixture['expected_finding']}, got {finding}")


def score(fixtures: list[dict], responses: object) -> dict:
    shared["check_review_cases"](fixtures, ACTIONS, "expected_finding", FINDINGS, bounds=True)
    return shared["score_rows"](fixtures, responses, ACTIONS, FIELDS, validate)


def main() -> int:
    return shared["review_main"](__doc__, Path(__file__).resolve().with_name("fixtures.json"), score,
                                 report_malformed=True)


if __name__ == "__main__":
    raise SystemExit(main())
