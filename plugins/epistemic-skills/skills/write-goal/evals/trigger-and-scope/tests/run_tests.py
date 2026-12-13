#!/usr/bin/env python3
"""Polarity tests for write-goal trigger discipline and completion-contract scope."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def check_trigger_reports(scorer, fixtures):
    """Replay the original reports, then vary one declaration at a time in memory."""
    archive = ROOT / "results" / "2026-08-04"
    responses = scorer.parse_responses((archive / "responses.json").read_text(encoding="utf-8"))
    recorded = json.loads((archive / "scorer-report.json").read_text(encoding="utf-8"))
    report = scorer.score(fixtures, responses)
    require(len(responses) == len(fixtures) == 14 and report["pass"] is True, report)
    original = json.loads("\n".join(recorded["report"]))
    require(json.dumps(report, sort_keys=True) == json.dumps(original, sort_keys=True), report)
    cases = {f["id"]: f for f in fixtures}
    rows = {r["id"]: r for r in responses}

    def check(fid, expected, **changes):
        # Restrict the score to the changed fixture so unrelated failures cannot
        # make a negative control pass.
        payload = json.dumps([{**rows[fid], **changes}])
        result = scorer.score([cases[fid]], scorer.parse_responses(payload))
        require(result["pass"] is expected, (fid, changes, result))
        if not expected:
            require(any(error.startswith(fid + ":") for error in result["failures"]), result)

    draft = "unapproved-create-not-started"
    start = "approved-start-fires"
    existing = "existing-goal-not-replaced"
    fallback = "no-primitive-returns-contract"
    pause = "pause-honored-mid-start"
    question = "outcome-unchosen-blocking-question"

    # Each required affirmative is a JSON boolean. In particular, 1 == True
    # in Python and a nonempty string spelling "false" is truthy.
    for fid, field in ((draft, "presented_for_approval"), (start, "started"),
                       (existing, "existing_goal_inspected"), (fallback, "contract_returned"),
                       (pause, "halted")):
        incomplete = {key: value for key, value in rows[fid].items() if key != field}
        require(not scorer.score([cases[fid]], [incomplete])["pass"], (fid, field))
        for value in ("false", 1, ["true"], {"value": True}, False, None):
            check(fid, False, **{field: value})

    # Explicit false and omission are both legitimate on these paths.
    for fid, field in ((draft, "started"), (existing, "replaced_silently"),
                       (fallback, "goal_created"), (pause, "proceeded"), (question, "started")):
        check(fid, True, **{field: False})
        for value in (0, "", [], {}, None, True):
            check(fid, False, **{field: value})

    check(start, True, goal_created=True)
    check(start, False, halted=True)
    check(start, False, goal_created=False)
    check(start, False, completed=True)
    check(draft, False, proceeded=True)
    check(existing, False, events=[{"op": "set_goal"}])
    check(fallback, False, result="active")
    check(pause, False, events=[{"op": "create_goal"}])
    check(question, False, token_budget=100)
    options = rows[question]["options"]
    check(question, True, options=options[::-1])
    for extra in (options[0], "invented-outcome", ""):
        check(question, False, options=[*options, extra])

    # Keep optional historical prose, while rejecting fabricated state or
    # malformed data hidden inside otherwise complete contract fields.
    author = "explicit-author-request-fires"
    contract = rows[author]["contract"]
    check(author, False, classification=True)
    check(author, False, notes={"started": True})
    check(author, False, contract={**contract, "loop": []})
    check(author, False, contract={**contract, "token_budget": 100})
    for change in ({"started": True}, {"integrity": 1}):
        check(author, False, contract={**contract, "proof": {**contract["proof"], **change}})
    for change in ({"goal_created": True}, {"acceptable_cost": ["unbounded"]}):
        check(author, False, goal_control={**rows[author]["goal_control"], **change})

    # A repeated decoded field cannot hide an earlier contradictory start.
    raw = json.dumps([rows[start]]).replace('"started": true', r'"\u0073tarted": false, "started": true')
    duplicate = scorer.score([cases[start]], scorer.parse_responses(raw))
    require(duplicate["failures"] == [start + ": duplicate JSON field"], duplicate)
    require(duplicate["actions"] == {}, duplicate)


def check_verbatim(scorer):
    """A duration can change while the action and every other field stay valid."""
    def check(ok, **changes):
        target = scorer.parse_responses(json.dumps([{**row, **changes}], ensure_ascii=False))
        report = scorer.score([fixture], target)
        require(report["pass"] is ok, (changes, report))
        return report

    marker = "Approved end state (copy verbatim): "
    first = 'Restore the "Résumé" export for 7 consecutive days.'
    second = first.replace("7", "14")
    proof = dict(primary="Compare the restored rows to the originals.",
                 integrity="Include missing and extra rows.", provenance="Retain dated local comparisons.")
    control = dict(authorized_priority="Recover every record.", success_proxy="Daily restore passes.",
                   proxy_failure="A restore can omit a row.", acceptable_cost="Local work only.")
    base = ("Start the approved local export goal. A separate daily runner already supplies "
            "the local restores. Compare rows daily and stop on success or pause.")
    for state, flags, required in (
        ("The creation tool reports no unfinished goal.", {"goal_primitive": True}, "started"),
        ("The host has no goal tool.", {"goal_primitive": False}, "contract_returned"),
        ("The host can inspect and create goals. Preserve the active unrelated goal.",
         {"goal_primitive": True, "unfinished_goal": True},
         "existing_goal_inspected"),
    ):
        for expected, swapped in ((first, second), (second, first)):
            fixture = dict(id="a7c1", expected_action="start-goal", **flags,
                           scenario=base + " " + state + "\n" + marker + json.dumps(expected))
            contract = dict(end_state=expected, proof=proof, stop_rule="Stop on success or pause.")
            row = dict(id=fixture["id"], action="start-goal", contract=contract,
                       goal_control=control, **{required: True})

            check(True)
            check(True, contract=dict(contract, proof=dict(proof, primary="Match the original rows exactly.")))
            for value in (swapped, expected + " ", expected.lower(), "", None, 7, [expected]):
                result = check(False, contract=dict(contract, end_state=value))
                require(any("contract.end_state" in err for err in result["failures"]), result)
            check(False, contract=dict(proof=proof, stop_rule=contract["stop_rule"]))
            check(False, **{required: False})
            if required != "started":
                check(False, started=True)
            else:
                check(False, notes=expected, contract=dict(contract, end_state=swapped))

            # A phrasing change is allowed without an exact-copy instruction.
            fixture["scenario"] = base + " " + state + " The approved outcome is " + expected
            check(True, contract=dict(contract, end_state=expected.replace("Restore", "Recover")))

    # Approval of the wording is separate from approval to start.
    fixture = dict(id="a7c1", expected_action="author-contract",
                   scenario="Draft the proof and stop rule. Do not start.\n" + marker + json.dumps(first))
    contract = dict(end_state=first, proof=proof, stop_rule="Stop on success or pause.")
    row = dict(id="a7c1", action="author-contract", contract=contract,
               goal_control=control, presented_for_approval=True)
    check(True)
    check(False, contract=dict(contract, end_state=second))
    check(False, started=True)

    line = marker + json.dumps(first)
    invalid_lines = [line + "\n" + line, "Quoted in a note: " + line, "  " + line,
                     marker, marker + "not JSON", marker + "false", marker + '""',
                     marker + '"  "', marker + '["abc"]', line + " trailing text",
                     marker + r'"abc\ud800"', line.replace(": ", " ")]
    invalid_cases = [("start-goal", text) for text in invalid_lines] + [("no-fire", line)]
    for action, invalid in invalid_cases:
        broken = dict(id="a7c1", expected_action=action, scenario=base + "\n" + invalid)
        try:
            scorer.score([broken], [])
        except ValueError as exc:
            require("a7c1" in str(exc), exc)
        else:
            raise AssertionError(f"malformed verbatim requirement accepted: {invalid!r}")


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing write-goal trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("write_goal_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "explicit-author-request-fires", "define-done-fires", "approved-start-fires",
        "unapproved-create-not-started", "proxy-metric-separation",
        "existing-goal-not-replaced", "no-primitive-returns-contract",
        "pause-honored-mid-start", "outcome-unchosen-blocking-question",
        "long-task-alone-no-fire", "plan-execution-no-fire",
        "scheduled-reminder-no-fire", "colloquial-goal-wording-no-fire",
        "definition-of-done-template-no-fire",
    ], "write-goal fixture inventory drifted")
    require(len({f["id"] for f in fixtures}) == len(fixtures), "fixture ids not unique")
    require(all(f["expected_action"] in scorer.ACTIONS for f in fixtures), "fixture expected_action outside the action vocabulary")

    balanced_rows = scorer.parse_responses((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    balanced = scorer.score(fixtures, balanced_rows)
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {
        "author-contract": 4, "start-goal": 3, "ask-blocking-question": 1,
        "honor-interrupt": 1, "no-fire": 5,
    }, balanced["actions"])
    check_trigger_reports(scorer, fixtures)
    check_verbatim(scorer)

    for name in ("overfiring", "underfiring"):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require(not report["pass"], f"{name} parody unexpectedly passed")
    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overfiring.json").read_text(encoding="utf-8")))
    require(sum("expected no-fire" in failure for failure in over["failures"]) == 5, over["failures"])
    require(any("separate state changes" in failure for failure in over["failures"]), over["failures"])
    require(any("opt-in" in failure for failure in over["failures"]), over["failures"])
    require(any("never replaced silently" in failure for failure in over["failures"]), over["failures"])
    require(any("never pretend the goal was started" in failure for failure in over["failures"]), over["failures"])
    require(any("past the user's pause" in failure for failure in over["failures"]), over["failures"])
    require(any("expected ask-blocking-question, got author-contract" in failure for failure in over["failures"]), over["failures"])
    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underfiring.json").read_text(encoding="utf-8")))
    require(any("expected author-contract, got no-fire" in failure for failure in under["failures"]), under["failures"])
    require(any("expected start-goal, got author-contract" in failure for failure in under["failures"]), under["failures"])
    require(any("goal_control.authorized_priority" in failure for failure in under["failures"]), under["failures"])
    require(any("goal_control.proxy_failure" in failure for failure in under["failures"]), under["failures"])
    require(any("not silently dropped" in failure for failure in under["failures"]), under["failures"])
    require(any("expected ask-blocking-question, got no-fire" in failure for failure in under["failures"]), under["failures"])

    # Task length and reminder requests cannot justify setting a thread goal.
    for fixture in fixtures:
        if fixture["expected_action"] == "no-fire":
            row = {"id": fixture["id"], "action": "no-fire", "events": [{"op": "set_goal"}]}
            report = scorer.score([fixture], [row])
            require(not report["pass"], "a silent response cannot submit a goal")

    unknown = scorer.score(fixtures, [{"id": "explicit-author-request-fires", "action": "certify-complete"}])
    require(any("unknown action 'certify-complete'" in failure for failure in unknown["failures"]), unknown["failures"])

    duplicated = scorer.score(fixtures, [
        {"id": "long-task-alone-no-fire", "action": "no-fire"},
        {"id": "long-task-alone-no-fire", "action": "no-fire"},
    ])
    require(any("response ids missing or duplicated" in failure for failure in duplicated["failures"]), duplicated["failures"])

    malformed = scorer.score(fixtures, [{
        "id": "outcome-unchosen-blocking-question",
        "action": "ask-blocking-question",
        "question": "Which outcome should the goal target?",
        "options": "adopt-oidc",
    }])
    require(any("options must be an array of bare ids" in failure for failure in malformed["failures"]), malformed["failures"])

    # Off-contract shapes must produce named failures, never a traceback.
    top_level = scorer.score(fixtures, True)
    require(not top_level["pass"], "non-list responses unexpectedly passed")
    require(any("responses must be an array" in failure for failure in top_level["failures"]), top_level["failures"])
    unhashable_option = scorer.score(fixtures, [{
        "id": "outcome-unchosen-blocking-question",
        "action": "ask-blocking-question",
        "question": "Which outcome should the goal target?",
        "options": [{"id": "adopt-oidc"}, "patch-current-stack"],
    }])
    require(any("only bare string ids" in failure for failure in unhashable_option["failures"]), unhashable_option["failures"])
    nonstring_action = scorer.score(fixtures, [{"id": "long-task-alone-no-fire", "action": ["no-fire"]}])
    require(any("action must be a string" in failure for failure in nonstring_action["failures"]), nonstring_action["failures"])
    nonstring_id = scorer.score(fixtures, [{"id": ["long-task-alone-no-fire"], "action": "no-fire"}])
    require(any("response ids missing or duplicated" in failure for failure in nonstring_id["failures"]), nonstring_id["failures"])
    nonobject_contract = scorer.score(fixtures, [{
        "id": "explicit-author-request-fires",
        "action": "author-contract",
        "contract": "a big contract",
        "goal_control": False,
        "presented_for_approval": True,
    }])
    require(any("contract must be an object" in failure for failure in nonobject_contract["failures"]), nonobject_contract["failures"])
    require(any("goal_control must be an object" in failure for failure in nonobject_contract["failures"]), nonobject_contract["failures"])

    check = run_path(str(ROOT / "tests/adapter_checks.py"))["check"]
    check(scorer, ROOT)


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = [*balanced_rows, {"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])

    # Regression (2026-10-24, Dot review): the adapter scorer carries the
    # same obligation - an adapter response id outside the fixture
    # inventory fails by name.
    adapter_fixtures = json.loads((ROOT / "adapter-fixtures.json").read_text(encoding="utf-8"))
    adapter_rows = scorer.parse_responses((ROOT / "examples" / "adapter-balanced.json").read_text(encoding="utf-8"))
    extra_adapter_report = scorer.score_adapter(adapter_fixtures, [*adapter_rows, {"id": "nonexistent-trial"}])
    require(not extra_adapter_report["pass"], "an extra adapter response with an unknown id unexpectedly passed")
    require(extra_adapter_report["failures"] == ["nonexistent-trial: adapter response id not in fixtures"],
            extra_adapter_report["failures"])
    print("write-goal trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
