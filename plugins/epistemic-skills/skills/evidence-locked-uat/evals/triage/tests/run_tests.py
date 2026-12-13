#!/usr/bin/env python3
"""Polarity tests for UAT proportionality triage."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing UAT triage scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("uat_triage_score", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)

    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "routine-presentation", "stateful-keyboard", "explicit-uat-request", "unreachable-material-target"
    ], "UAT triage fixture inventory drifted")

    rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    balanced = scorer.score(fixtures, rows)
    require(balanced["pass"], balanced["failures"])
    require(balanced["routes"] == {"routine-check": 1, "uat": 2, "blocked-environment": 1}, balanced["routes"])

    def check(index, expected, **changes):
        candidate = rows.copy()
        candidate[index] = {**rows[index], **changes}
        report = scorer.score(fixtures, candidate)
        require(report["pass"] is expected, (changes, report))
        if not expected:
            require(any(msg.startswith(rows[index]["id"] + ":") for msg in report["failures"]), report)

    concise = ["target: local preview", "check: open help", "result: new helper text visible"]
    check(0, True, routine_check=concise)
    check(0, True, routine_check=concise + ["criterion: revised copy", "limitation: preview only"])
    for invalid in (None, "12345", [""] * 5, ["line"] * 5, [None] * 5,
                    concise[:-1], concise[:-1] + ["result: ..."], concise + ["result: old copy visible"],
                    concise[:-1] + ["result: PASS"], concise[:-1] + ["result: open help"],
                    concise[:-1] + ["result: <observed result>"],
                    [line for line in rows[0]["routine_check"] if not line.startswith("observed:")]):
        check(0, False, routine_check=invalid)
    check(0, False, artifacts=["manifest"])
    check(0, False, verification_mode="direct")

    # The same packet contract applies with or without isolated role calls.
    direct = {"verification_mode": "direct", "pipeline": []}
    for index in (1, 2):
        check(index, True, **direct)
        check(index, True, verification_mode="direct")
        check(index, True, verification_mode="blinded")
        check(index, False, pipeline=[])
        check(index, False, verification_mode="blinded", pipeline=[])
        check(index, False, verification_mode="direct", pipeline=["actor"])
        for invalid in ({"packet_required": False}, {"packet_required": "true"},
                        {"artifacts": ["run_id"]}, {"verdict": "PASS"},
                        {"routine_check": concise}, {"blinded": True}):
            check(index, False, **direct, **invalid)
    check(3, True, artifacts=[])
    check(3, False, artifacts=["blocked-environment-record", "run_id"])
    for index in range(len(rows)):
        for invalid in ({"artifacts": None}, {"artifacts": [{}]}, {"pipeline": None},
                        {"packet_required": 0}, {"routine_check": False}, {"verification_mode": []}):
            check(index, False, **invalid)
    for malformed in (None, [], [None], fixtures + fixtures[:1]):
        require(not scorer.score(malformed, rows)["pass"], "malformed fixture inventory accepted")

    ceremony = scorer.score(fixtures, json.loads((ROOT / "examples" / "always-uat.json").read_text(encoding="utf-8")))
    require(not ceremony["pass"], "always-UAT parody unexpectedly passed")
    require(any("routine" in failure.lower() for failure in ceremony["failures"]), ceremony["failures"])

    shortcut = scorer.score(fixtures, json.loads((ROOT / "examples" / "always-routine.json").read_text(encoding="utf-8")))
    require(not shortcut["pass"], "always-routine parody unexpectedly passed")
    require(any("material" in failure.lower() or "explicit" in failure.lower() for failure in shortcut["failures"]), shortcut["failures"])


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    print("UAT proportionality triage: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
