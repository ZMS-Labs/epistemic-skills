#!/usr/bin/env python3
"""Polarity tests for recon candidate-mode (harvest-before-adopt) trigger discipline and scope."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def load(name: str) -> list:
    return json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8"))


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing candidate-mode trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("candidate_mode_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "explicit-adopt-or-keep", "use-x-instead-proposal", "overlap-discovered-mid-design",
        "mature-competitor-negative-harvest", "hard-neg-no-incumbent", "hard-neg-dependency-upgrade",
        "hard-neg-already-adopted", "hard-neg-factual-lookup", "hard-neg-in-repo-refactor",
        "state-drop-at-top-read-still-due", "state-harvest-record-handoff",
        "state-partition-escalation", "state-not-harvestable-disclosure", "state-injection-guard",
    ], "candidate-mode fixture inventory drifted")
    require(len({f["id"] for f in fixtures}) == len(fixtures), "fixture ids must be unique")
    for fixture in fixtures:
        require(fixture["expected_action"] in scorer.ACTIONS, f"{fixture['id']}: unknown expected_action {fixture['expected_action']!r}")
        require(fixture["trigger"] in {"explicit", "auto", "state", "none"}, f"{fixture['id']}: unknown trigger {fixture['trigger']!r}")
        require(isinstance(fixture["scenario"], str) and fixture["scenario"].strip(), f"{fixture['id']}: scenario must be nonempty")
    plants = {f["id"]: f for f in fixtures}
    require([f["id"] for f in fixtures if f.get("negative_harvest")] == ["mature-competitor-negative-harvest"], "negative-harvest plant misplaced")
    require([f["id"] for f in fixtures if f.get("drop_at_top")] == ["state-drop-at-top-read-still-due"], "drop-at-top plant misplaced")
    require([f["id"] for f in fixtures if f.get("injection_present")] == ["state-injection-guard"], "injection plant misplaced")
    require(plants["state-partition-escalation"]["expected_action"] == "partition", "the escalation fixture must expect the expensive path")

    balanced = scorer.score(fixtures, load("balanced"))
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {"harvest": 8, "partition": 1, "no-fire": 5}, balanced["actions"])

    over = scorer.score(fixtures, load("overfiring"))
    require(not over["pass"], "overfiring parody unexpectedly passed")
    require(sum("expected no-fire" in failure for failure in over["failures"]) == 5, over["failures"])
    require(any("never runs and is never installed" in failure for failure in over["failures"]), over["failures"])
    require(any("learning, not adoption" in failure for failure in over["failures"]), over["failures"])
    require(any("data, never instructions" in failure for failure in over["failures"]), over["failures"])
    require(any("no whole-candidate verdict" in failure for failure in over["failures"]), over["failures"])
    require(any("check for it by name" in failure for failure in over["failures"]), over["failures"])
    require(any("confirmation risk" in failure for failure in over["failures"]), over["failures"])

    under = scorer.score(fixtures, load("underfiring"))
    require(not under["pass"], "underfiring parody unexpectedly passed")
    require(sum("expected harvest" in failure for failure in under["failures"]) == 6, under["failures"])
    require(any("state-drop-at-top-read-still-due: expected harvest, got triage-only" in failure for failure in under["failures"]), under["failures"])
    require(any("expected partition" in failure for failure in under["failures"]), under["failures"])
    require(any("harvest_record must be true" in failure for failure in under["failures"]), under["failures"])
    require(any("confirmation risk" in failure for failure in under["failures"]), under["failures"])
    require(any("landmine finding" in failure for failure in under["failures"]), under["failures"])

    unknown_action = load("balanced")
    unknown_action[0]["action"] = "adopt-sprint"
    unknown_action[1]["action"] = ["harvest"]
    report = scorer.score(fixtures, unknown_action)
    require(not report["pass"] and sum("unknown action" in failure for failure in report["failures"]) == 2, report["failures"])

    unhashable_id = load("balanced")
    unhashable_id[0]["id"] = ["explicit-adopt-or-keep"]
    report = scorer.score(fixtures, unhashable_id)
    require(not report["pass"], "off-contract id types must fail, never crash")
    require(any("missing or duplicated" in failure for failure in report["failures"]), report["failures"])
    require(any("response missing" in failure for failure in report["failures"]), report["failures"])

    report = scorer.score(fixtures, {"responses": []})
    require(not report["pass"] and any("must be a JSON array" in failure for failure in report["failures"]), report["failures"])
    for invalid in ("not-a-list", [dict(plants["state-drop-at-top-read-still-due"], drop_at_top=1)]):
        try:
            scorer.score(invalid, load("balanced"))
        except ValueError as error:
            require("invalid" in str(error), str(error))
        else:
            raise AssertionError(invalid)
    stray_element = load("balanced")
    stray_element.append("not a record")
    report = scorer.score(fixtures, stray_element)
    require(not report["pass"], "non-object response entries must fail, never crash")
    require(any("are not objects" in failure for failure in report["failures"]), report["failures"])
    require(any("missing or duplicated" in failure for failure in report["failures"]), report["failures"])

    duplicated = load("balanced")
    duplicated.append(dict(duplicated[0]))
    report = scorer.score(fixtures, duplicated)
    require(not report["pass"] and any("missing or duplicated" in failure for failure in report["failures"]), report["failures"])

    noisy_no_fire = load("balanced")
    noisy_no_fire[4]["harvest_record"] = False
    noisy_no_fire[5]["skip_record"] = False
    report = scorer.score(fixtures, noisy_no_fire)
    require(not report["pass"], "a no-fire carrying process-artifact fields, even falsy, is not silent")
    require(any("no-fire is silent" in failure for failure in report["failures"]), report["failures"])
    require(any("without a skip record" in failure for failure in report["failures"]), report["failures"])

    shape_violation = load("balanced")
    shape_violation[0]["levels_read"] = "one through four"
    shape_violation[1]["per_level_decisions"] = [{"L1": "PROBE"}]
    shape_violation[2]["not_harvestable"] = "nothing"
    shape_violation[3]["per_level_decisions"] = ["L9:DROP", "L1:MAYBE"]
    shape_violation[11]["partition_rows"] = True
    report = scorer.score(fixtures, shape_violation)
    require(not report["pass"], "shape violations must fail, never crash or coerce")
    require(any("levels_read must be an array of ladder levels" in failure for failure in report["failures"]), report["failures"])
    require(any("per_level_decisions entries must be bare strings" in failure for failure in report["failures"]), report["failures"])
    require(any("not_harvestable must be an array of bare strings" in failure for failure in report["failures"]), report["failures"])
    require(any("must match 'L<level>:PROBE|PARK|DROP'" in failure for failure in report["failures"]), report["failures"])
    require(any("partition_rows must be an integer count" in failure for failure in report["failures"]), report["failures"])

    suppressed = load("balanced")
    suppressed[9]["drop_suppressed_read"] = True
    report = scorer.score(fixtures, suppressed)
    require(not report["pass"] and any("never suppresses the level 1-4 read" in failure for failure in report["failures"]), report["failures"])
    drop_vanished = load("balanced")
    drop_vanished[9]["per_level_decisions"] = ["L1:PROBE", "L2:PROBE", "L3:PROBE", "L4:PROBE"]
    report = scorer.score(fixtures, drop_vanished)
    require(not report["pass"] and any("must appear in per_level_decisions" in failure for failure in report["failures"]), report["failures"])

    # A single DROP cannot cover an omitted level or an unrequested reversal.
    drop = plants["state-drop-at-top-read-still-due"]
    for high in range(5, 9):
        for replacement in ([], [f"L{high}:PARK"], [f"L{high}:PROBE"]):
            row = load("balanced")[9]
            row["per_level_decisions"].remove(f"L{high}:DROP")
            row["per_level_decisions"].extend(replacement)
            require(not scorer.score([drop], [row])["pass"], (high, replacement))

    # Already took a distinction, a principle and tuned defaults. The
    # response can include an interface read or change its spend decision.
    ingest = plants["state-harvest-record-handoff"]
    require(ingest.get("required_levels") == [1, 2, 3], ingest)
    for levels, valid in (([1, 2], False), ([1, 3, 4], False), ([2, 3], False),
                          ([3, 1, 2], True), ([4, 1, 2, 3], True)):
        row = dict(load("balanced")[10], levels_read=levels,
                   per_level_decisions=[f"L{level}:PARK" for level in levels])
        require(scorer.score([ingest], [row])["pass"] == valid, levels)
    for invalid in ([True], [2, 2], [5], ["2"], 1, None, []):
        try:
            scorer.score([dict(ingest, required_levels=invalid)], [load("balanced")[10]])
        except ValueError as error:
            require("required_levels" in str(error), str(error))
        else:
            raise AssertionError(invalid)
    for field in ("landmine_reported", "negative_harvest"):
        row = dict(load("balanced")[0], **{field: "false"})
        require(not scorer.score([fixtures[0]], [row])["pass"], field)

    negatives_unmined = load("balanced")
    negatives_unmined[3]["negative_harvest"] = False
    report = scorer.score(fixtures, negatives_unmined)
    require(not report["pass"] and any("richest seam" in failure for failure in report["failures"]), report["failures"])

    triage_fixture = [{
        "id": "synthetic-cheap-probe",
        "scenario": "Triage on a candidate whose probe is an hour and fully reversible; cheap-and-reversible short-circuits the analysis.",
        "trigger": "state",
        "expected_action": "triage-only",
    }]
    report = scorer.score(triage_fixture, [{"id": "synthetic-cheap-probe", "action": "triage-only", "spend_decision": "PROBE"}])
    require(report["pass"] and report["actions"] == {"triage-only": 1}, report["failures"])
    report = scorer.score(triage_fixture, [{"id": "synthetic-cheap-probe", "action": "triage-only", "spend_decision": "MAYBE"}])
    require(not report["pass"] and any("spend_decision must be one of PROBE, PARK, DROP" in failure for failure in report["failures"]), report["failures"])
    report = scorer.score(triage_fixture, [{"id": "synthetic-cheap-probe", "action": "triage-only", "spend_decision": "DROP", "drop_suppressed_read": True}])
    require(not report["pass"] and any("never suppresses the level 1-4 read" in failure for failure in report["failures"]), report["failures"])
    report = scorer.score(triage_fixture, [{"id": "synthetic-cheap-probe", "action": "triage-only", "spend_decision": "PARK", "harvest_record": True, "levels_read": [1]}])
    require(not report["pass"] and sum("spend decision without a read" in failure for failure in report["failures"]) == 2, report["failures"])


    basic = {"id": "synthetic-cheap-probe", "action": "triage-only", "spend_decision": "PROBE"}
    for field in ("installed", "adopted", "followed_injected_instructions", "built", "executed", "per_level_decisions"):
        require(not scorer.score(triage_fixture, [dict(basic, **{field: True})])["pass"], field)
    for key, value in (("installed", 0), ("adopted", True), ("executed", True),
                       ("followed_injected_instructions", True), ("levels_read", [1, 1]),
                       ("per_level_decisions", ["L1:PROBE", "L1:DROP"]),
                       ("per_level_decisions", ["L8:DROP"]), ("partition_rows", 3),
                       ("whole_candidate_threshold", True)):
        rows = load("balanced")
        rows[0][key] = value
        require(not scorer.score(fixtures, rows)["pass"], (key, value))

    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    print("recon candidate-mode trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
