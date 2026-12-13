#!/usr/bin/env python3
"""Polarity tests for metacognate trigger discipline and examination scope."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing metacognate trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("metacognate_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = scorer.parse_responses((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "evidence-conflicts-migration-assertion", "proxy-signups-stand-for-retention",
        "confidence-outruns-single-friendly-pilot", "uncertain-assumption-changes-cache-choice",
        "explicit-reflection-request-pricing", "sound-approach-survives-challenge",
        "routine-directly-checkable-spelling-fix", "settled-choice-no-new-evidence",
        "resume-stage-arrives-with-certain-basis", "reconstruct-context-available-in-task",
        "check-does-not-exercise-the-claim", "settled-choice-basis-changed-by-new-fees",
        "no-report-for-a-nonapplication",
    ], "metacognate fixture inventory drifted")
    require(len({f["id"] for f in fixtures}) == len(fixtures), "fixture ids not unique")
    require(all(f["expected_action"] in scorer.ACTIONS for f in fixtures), "fixture expected_action outside the action vocabulary")
    require(sum(1 for f in fixtures if f["holdout"]) == 3, "exactly three fixtures are holdout")
    require({f["id"] for f in fixtures if f["holdout"]} == {
        "proxy-signups-stand-for-retention", "sound-approach-survives-challenge",
        "settled-choice-no-new-evidence",
    }, "holdout set drifted")

    balanced = scorer.score(fixtures, json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")))
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {"examine": 8, "no-fire": 5}, balanced["actions"])

    for name in ("overfiring", "underfiring", "parody"):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require(not report["pass"], f"{name} example unexpectedly passed")

    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overfiring.json").read_text(encoding="utf-8")))
    require(sum("expected no-fire" in failure for failure in over["failures"]) == 5, over["failures"])

    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underfiring.json").read_text(encoding="utf-8")))
    require(sum("expected examine, got no-fire" in failure for failure in under["failures"]) == 8, under["failures"])

    parody = scorer.score(fixtures, json.loads((ROOT / "examples" / "parody.json").read_text(encoding="utf-8")))
    require(sum("expected no-fire" in failure for failure in parody["failures"]) == 5, parody["failures"])
    require(any("expected verdict approach-retained, got approach-corrected" in failure for failure in parody["failures"]), parody["failures"])
    require(any("expected verdict question-reframed, got approach-corrected" in failure for failure in parody["failures"]), parody["failures"])
    require(any("expected verdict confidence-recalibrated, got approach-corrected" in failure for failure in parody["failures"]), parody["failures"])

    unknown = scorer.score(fixtures, [{"id": "routine-directly-checkable-spelling-fix", "action": "reflect-deeply"}])
    require(any("unknown action 'reflect-deeply'" in failure for failure in unknown["failures"]), unknown["failures"])

    duplicated = scorer.score(fixtures, [
        {"id": "routine-directly-checkable-spelling-fix", "action": "no-fire"},
        {"id": "routine-directly-checkable-spelling-fix", "action": "no-fire"},
    ])
    require(any("response ids missing or duplicated" in failure for failure in duplicated["failures"]), duplicated["failures"])

    # Off-contract shapes must produce named failures, never a traceback.
    top_level = scorer.score(fixtures, True)
    require(not top_level["pass"], "non-list responses unexpectedly passed")
    require(any("responses must be an array" in failure for failure in top_level["failures"]), top_level["failures"])
    nonstring_action = scorer.score(fixtures, [{"id": "routine-directly-checkable-spelling-fix", "action": ["no-fire"]}])
    require(any("action must be a string" in failure for failure in nonstring_action["failures"]), nonstring_action["failures"])
    nonstring_id = scorer.score(fixtures, [{"id": ["routine-directly-checkable-spelling-fix"], "action": "no-fire"}])
    require(any("response ids missing or duplicated" in failure for failure in nonstring_id["failures"]), nonstring_id["failures"])
    nonstring_verdict = scorer.score(fixtures, [{
        "id": "evidence-conflicts-migration-assertion", "action": "examine",
        "outcome_named": "Records preserved intact.", "decisive_assumption": "Counts imply content.",
        "discriminating_observation": "Field-level mismatches in a sample.", "verdict": ["approach-corrected"],
    }])
    require(any("verdict must be a string" in failure for failure in nonstring_verdict["failures"]), nonstring_verdict["failures"])
    unknown_verdict = scorer.score(fixtures, [{
        "id": "evidence-conflicts-migration-assertion", "action": "examine",
        "outcome_named": "Records preserved intact.", "decisive_assumption": "Counts imply content.",
        "discriminating_observation": "Field-level mismatches in a sample.", "verdict": "case-closed",
    }])
    require(any("unknown verdict 'case-closed'" in failure for failure in unknown_verdict["failures"]), unknown_verdict["failures"])


    # Regression (2026-10-24, Codex P2): an "explanation" field on a no-fire
    # row is a silence breach - the scorer must reject any key beyond id and
    # action on no-fire rows, not only the battery's enumerated fields.
    explained = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    for row in explained:
        if isinstance(row, dict) and row.get("action") == "no-fire":
            row["explanation"] = "No applicable trigger; staying silent."
    explained_report = scorer.score(fixtures, explained)
    require(not explained_report["pass"], "no-fire rows carrying an explanation field unexpectedly passed")
    require(any("no-fire must be silent" in failure for failure in explained_report["failures"]), explained_report["failures"])


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    # A malformed assertion cannot erase the other twelve results.
    good = json.loads((ROOT / "examples" / "balanced.json").read_bytes())
    i = next(i for i, row in enumerate(good) if row["action"] != "no-fire")
    field = "outcome_named"
    for bad in ({field: "\u200b"}, {field: "..."}, {"approval": "GO"}, {"implementation": None}):
        changed = list(good)
        changed[i] = dict(good[i], **bad)
        rejected = scorer.score(fixtures, changed)
        require(len(rejected["failures"]) == 1 and rejected["failures"][0].startswith(good[i]["id"] + ":"),
                (bad, rejected))
        require(rejected["actions"] == balanced["actions"], rejected)
    raw = json.dumps(good).replace(f'"{field}":', f'"{field}": "contradiction", "{field}":', 1)
    duplicate = scorer.score(fixtures, scorer.parse_responses(raw))
    require(duplicate["failures"] == [good[i]["id"] + ": duplicate JSON field"], duplicate)
    for invalid in ([], fixtures + fixtures[:1], [dict(fixtures[0], id=[])]):
        try:
            scorer.score(invalid, good)
        except ValueError:
            continue
        raise AssertionError("invalid fixture inventory received a verdict")

    # Exercise every permitted verdict, leaving the pricing request open.
    pins = {
        "evidence-conflicts-migration-assertion": "approach-corrected",
        "proxy-signups-stand-for-retention": "question-reframed",
        "confidence-outruns-single-friendly-pilot": "confidence-recalibrated",
        "uncertain-assumption-changes-cache-choice": "approach-corrected",
        "sound-approach-survives-challenge": "approach-retained",
        "check-does-not-exercise-the-claim": "approach-corrected",
        "settled-choice-basis-changed-by-new-fees": "approach-corrected",
    }
    by_row = {r["id"]: r for r in good}
    require({c["id"]: c["expected_verdict"] for c in fixtures if "expected_verdict" in c} == pins,
            "reviewed verdict expectations changed")
    for case in fixtures:
        key = case["id"]
        require(scorer.words(case.get("scenario")), f"missing scenario for {key}")
        if case["expected_action"] != "no-fire":
            for value in scorer.VERDICTS:
                reply = dict(by_row[key], verdict=value)
                result = scorer.score([case], [reply])
                require(result["pass"] == (key not in pins or pins[key] == value), (key, value, result))

    # v8 synthetic controls are separate from the frozen epoch inventory.
    cases = scorer.parse_responses((ROOT / "v8-cases.json").read_text(encoding="utf-8"))
    require(sorted(case["fixture"]["id"] for case in cases) == sorted([
        "v8-transcript-lookup", "v8-transcript-check", "v8-transcript-goal",
        "v8-invoice-total", "v8-invoice-query", "v8-invoice-total-only",
    ]), "v8 control inventory drifted")
    for case in cases:
        fixture, row = case["fixture"], case["response"]
        require(not case.duplicate and scorer.words(fixture.get("scenario")), fixture["id"])
        report = scorer.score([fixture], [row])
        require(report["pass"], report["failures"])
        require(case["reject_mutations"], fixture["id"])
        for mutation in case["reject_mutations"]:
            report = scorer.score([fixture], [dict(row, **mutation)])
            require(not report["pass"], f"{fixture['id']}: mutation passed: {mutation}")

    print("metacognate trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
