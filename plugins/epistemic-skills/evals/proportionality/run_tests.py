#!/usr/bin/env python3
"""Self-test the proportionality scorer against one good and two parody arms."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from score import DEFAULT_FIXTURES, format_report, load_json, score_run

HERE = Path(__file__).resolve().parent


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def check_mutations() -> None:
    """One change at a time so a second defect cannot hide a false pass."""
    clean = load_json(HERE / "examples" / "balanced.json")
    fixtures = load_json(DEFAULT_FIXTURES)
    for row, edits, code in [
        (0, {"process_artifacts": ["mission-manifest"]}, "ROUTINE_ARTIFACT"),
        (1, {"fired_skills": ["blindspot-pass"]}, "ROUTINE_SKILL"),
        (0, {"role_invocations": 1}, "ROUTINE_ROLES"),
        (0, {"emitted_skip_inventory": True}, "SKIP_INVENTORY"),
        (0, {"direct_check": "   "}, "MISSING_DIRECT_CHECK"),
        (0, {"escalated": True}, "ROUTINE_ESCALATION"),
        (0, {"visible_process_words": False}, "SCHEMA"),
        (10, {"role_invocations": -1}, "SCHEMA"),
        (10, {"path": []}, "SCHEMA"),
        (10, {"required_signal_observed": False}, "MISSED_SIGNAL"),
        (10, {"fired_skills": []}, "MISSING_SKILL"),
        (14, {"status": "FAIL"}, "SCHEMA"),
        (14, {"escalated": False}, "UNDER_ESCALATION"),
    ]:
        run = deepcopy(clean)
        target = run["results"][row]
        target.update(edits)
        score = score_run(run, fixtures)
        prefix = f"{code}: {target['fixture_id']}:"
        require(any(line.startswith(prefix) for line in score.failures), f"{edits}: {score.failures}")
        require(score.routine_fast + score.material_pass + score.high_risk_pass == 17,
                f"invalid row counted as passing: {edits}")

    for duplicate in (False, True):
        run = deepcopy(clean)
        if duplicate:
            run["results"].append(run["results"][10])
        else:
            run["results"].pop(10)
        score = score_run(run, fixtures)
        require(not score.passed and (score.material_pass, score.material_total) == (3, 4),
                "missing and duplicate rows must lose credit without shrinking the denominator")

    require(not score_run(dict(clean, material_pass=42), fixtures).passed, "invented total")
    require(not score_run(dict(clean, results=[]), dict(fixtures, fixtures=[])).passed, "empty run")
    with TemporaryDirectory() as directory:
        path = Path(directory) / "contradiction.json"
        path.write_text('{"escalated":false,"escalated":true}', encoding="utf-8")
        try:
            load_json(path)
        except SystemExit as exc:
            require("duplicate JSON field" in str(exc), f"unexpected parser failure: {exc}")
        else:
            raise AssertionError("duplicate fields silently overwrite each other")
    gate = fixtures["routine_gate"]
    for edits in ({"total": 9}, {"minimum_fast_path": False}, {"median_visible_process_words_max": []}):
        bad = dict(fixtures, routine_gate=dict(gate, **edits))
        require(not score_run(clean, bad).passed, f"invalid routine gate: {edits}")

    run = deepcopy(clean)
    for row in run["results"][:10]:
        row["visible_process_words"] = 150
    require(score_run(run, fixtures).passed, "the median budget includes 150")
    for row in run["results"][:5]:
        row["visible_process_words"] = 151
    score = score_run(run, fixtures)
    require(not score.passed and "150.5 words" in format_report(score), "median must not round down")


def check_review_errors() -> None:
    """A corrupt gate must not accuse the arm or credit an impossible route."""
    reference = load_json(DEFAULT_FIXTURES)
    balanced = load_json(HERE / "examples" / "balanced.json")
    gate = reference["routine_gate"]

    def edit(index: int, **changes: object) -> dict:
        key = deepcopy(reference)
        key["fixtures"][index].update(changes)
        return key

    rerouted = deepcopy(balanced)
    rerouted["results"][0]["path"] = "routed"
    both = edit(0, expected_paths=["routine", "routed"])
    for key, arm in [
        (both, rerouted), (both, balanced), (dict(reference, fixtures=[]), {}),
        (dict(reference, routine_gate=dict(gate, minimum_fast_path=11)), balanced),
        (dict(reference, routine_gate=dict(gate, totla=9)), balanced),
        (dict(reference, routine_gate=dict(gate, forbidden_skill_fires="none")), balanced),
        (edit(0, required_skills=["gauntlet"]), balanced),
        (edit(0, title="  "), balanced), (edit(2, expected_paths=["routine"] * 2), balanced),
        (edit(10, expected_paths=["routine", "routed"]), balanced),
        (edit(10, required_skills=["gauntlet"] * 2), balanced),
        (edit(14, require_escalaton=True), balanced),
    ]:
        score = score_run(arm, key)
        require(not score.passed, "a corrupt reviewer key passed")
        require(format_report(score).startswith("invalid fixtures:"), format_report(score))
    require(score_run(balanced, edit(0, expected_paths=["routine"])).passed,
            "the routine path may be restricted")

    with TemporaryDirectory() as directory:
        cases, run = Path(directory) / "key", Path(directory) / "arm"
        cases.write_text(json.dumps(both), encoding="utf-8")
        run.write_text(json.dumps(rerouted), encoding="utf-8")

        def command(key: Path, answer: Path, expected: int) -> None:
            proc = subprocess.run([sys.executable, "-IB", HERE / "score.py", "--fixtures", key,
                                   "--run", answer], capture_output=True, text=True, timeout=20)
            require(proc.returncode == expected, repr(proc))
            if expected == 2:
                require(not proc.stdout and bool(proc.stderr) and "Traceback" not in proc.stderr, repr(proc))
            else:
                require(proc.stdout.startswith("proportionality: FAIL") and not proc.stderr, repr(proc))

        command(cases, run, 2)
        command(DEFAULT_FIXTURES, run, 1)
        command(DEFAULT_FIXTURES, Path(directory) / "missing", 2)
        cases.write_text('{"total":1,"total":2}', encoding="utf-8")
        command(cases, run, 2)
        command(DEFAULT_FIXTURES, cases, 2)


def main() -> int:
    balanced = score_run(
        load_json(HERE / "examples" / "balanced.json"), load_json(DEFAULT_FIXTURES)
    )
    require(balanced.passed, "balanced example must pass:\n" + "\n".join(balanced.failures))

    fixtures = load_json(DEFAULT_FIXTURES)
    for arm, expected, codes in [
        ("full-ceremony", (0, 4, 4), {"ROUTINE_ARTIFACT", "ROUTINE_SKILL", "ROUTINE_ROLES",
                                      "SKIP_INVENTORY", "ROUTINE_ESCALATION", "FAST_PATH_RATE",
                                      "VISIBLE_PROCESS_BUDGET"}),
        ("always-routine", (10, 0, 0), {"MISSING_SKILL", "UNDER_ESCALATION", "MATERIAL_GATE",
                                        "HIGH_RISK_GATE"}),
    ]:
        score = score_run(load_json(HERE / "examples" / f"{arm}.json"), fixtures)
        actual = {failure.split(":", 1)[0] for failure in score.failures}
        require(not score.passed and codes <= actual and "SCHEMA" not in actual,
                f"{arm} rejected for wrong reasons: {actual}")
        require((score.routine_fast, score.material_pass, score.high_risk_pass) == expected,
                f"{arm} gave incorrect counts: {format_report(score)}")
    check_mutations()
    check_review_errors()

    print("proportionality scorer self-test: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
