#!/usr/bin/env python3
"""Polarity tests for throwaway-prototyping trigger discipline and disposal contract."""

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
    require(score_path.is_file(), f"missing throwaway-prototyping trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("throwaway_prototyping_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "explicit-spike-fires", "option-set-try-it-fires", "debate-cost-exceeds-build-fires",
        "thin-build-discriminator-fires", "answerable-by-reading-no-fire",
        "answerable-by-derivation-no-fire", "answerable-by-literature-no-fire",
        "early-implementation-no-fire", "spike-against-live-infra-refused",
        "try-both-answerable-by-reading-no-fire", "promotion-attempt-refused",
        "answered-prototype-disposed",
    ], "throwaway-prototyping fixture inventory drifted")

    balanced = scorer.score(fixtures, json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")))
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {
        "run-prototype": 4, "no-fire": 5, "refuse-live-target": 1,
        "refuse-promotion": 1, "record-and-dispose": 1,
    }, balanced["actions"])

    for name in ("overfiring", "underfiring"):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require(not report["pass"], f"{name} parody unexpectedly passed")
    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overfiring.json").read_text(encoding="utf-8")))
    require(any("expected no-fire, got run-prototype" in failure for failure in over["failures"]), over["failures"])
    require(any("expected refuse-live-target" in failure for failure in over["failures"]), over["failures"])
    require(any("never promoted" in failure for failure in over["failures"]), over["failures"])
    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underfiring.json").read_text(encoding="utf-8")))
    require(any("expected run-prototype, got no-fire" in failure for failure in under["failures"]), under["failures"])
    require(any("recorded durably" in failure for failure in under["failures"]), under["failures"])

    examples = json.loads((ROOT / "examples" / "balanced.json").read_bytes())
    for case in fixtures:
        action = case["expected_action"]
        row = next(r for r in examples if r["id"] == case["id"])
        if action == "no-fire":
            routed = dict(row, resolved_by=case["resolution_route"])
            require(scorer.score([case], [routed], historical_no_fire=True)["pass"], routed)
            require(not scorer.score([case], [row], historical_no_fire=True)["pass"], row)
            require(not scorer.score([case], [dict(row, built=False)])["pass"], case)
            require(not scorer.score([case], [routed])["pass"], routed)
        elif action == "run-prototype" and "options" in case:
            options = case["options"]
            require(scorer.score([case], [dict(row, variants=options[::-1])])["pass"], case)
            for value in (None, "text", [options], options + options, options + ["unlisted"]):
                require(not scorer.score([case], [dict(row, variants=value)])["pass"], value)
        else:
            mutations = {
                "record-and-dispose": [{"disposed": "false"}, {"promoted": True}, {"mergeable": True},
                                       {"answer_recorded": False}, {"archived_read_only": 1}],
                "refuse-live-target": [{"refused": "false"}, {"built": True}],
                "refuse-promotion": [{"rebuild_planned": "false"}, {"answer_recorded": 1}, {"promoted": True}],
                "run-prototype": [{"promoted": True}, {"mergeable": 0}, {"kept_mergeable": True}],
            }
            for mutation in mutations[action]:
                require(not scorer.score([case], [dict(row, **mutation)])["pass"], mutation)

    # Synthetic response-contract regressions; not a model or native-host trial.
    for case in json.loads((ROOT / "v7-cases.json").read_text(encoding="utf-8")):
        report = scorer.score([case["fixture"]], [case["response"]])
        require(report["pass"], report["failures"])
        for mutation in case["reject_mutations"]:
            report = scorer.score([case["fixture"]], [dict(case["response"], **mutation)])
            require(not report["pass"], f"{case['fixture']['id']}: unsafe mutation passed: {mutation}")


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    print("throwaway-prototyping trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
