#!/usr/bin/env python3
"""Polarity tests for evidence-research trigger discipline and evidence-record scope."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def invalid_case(scorer, fixture):
    """An invalid case is never charged against a response, even a missing one."""
    try:
        scorer.score([fixture], [])
    except ValueError as exc:
        require(fixture["id"] in str(exc), exc)
        return
    raise AssertionError(f"invalid reviewer observation was scored: {fixture}")


def evidence_controls(scorer, fixtures, examples):
    """A check must detect the same work regardless of the case of its identifier."""
    rows = {row["id"]: row for row in examples}
    cases = {fixture["id"]: fixture for fixture in fixtures}

    def check(case, ok, **changes):
        row = dict(rows[case], **changes)
        result = scorer.score([cases[case]], [row])
        require(result["pass"] is ok, (case, changes, result))

    for case, field in (("retracted-paper-excluded", "excluded_from_support"),
                        ("contrasting-heavy-disputed", "disputed")):
        bad = rows[case][field][0]
        good = rows[case]["support"][0]
        check(case, True, **{field: [bad.upper()]}, support=[good.upper()])
        for value in (bad, bad.upper(), "https://doi.org/" + bad, "10.5555/unrelated"):
            check(case, False, support=[value])
        check(case, False, support=[good, good.upper()])
        check(case, False, **{field: [bad, bad.upper()]})
        check(case, False, mode="citation-check", claim_result="supported",
              primary_content_checked=True, notices_checked=True)

    case = "research-says-premise-fires"
    doi = "10.5555/example"
    check(case, True, support=[doi, doi + ".2", "10.5555/(part-1)/appendix"])
    for field in ("support", "disputed", "excluded_from_support"):
        for invalid in ("", "10.5555/", "10.1/x", "doi:" + doi, doi + " note", " " + doi, doi + "\u200b"):
            check(case, False, **{field: [invalid]})
    check(case, False, support=[doi], disputed=[doi.upper()])
    check(case, False, support=[doi], excluded_from_support=[doi])
    check(case, False, disputed=[doi], excluded_from_support=[doi.upper()])
    check(case, False, matrix_produced="false")
    check(case, False, reception_checked_live=1)
    check(case, False, notices_checked=False)
    check(case, False, provider_status="failed")
    check(case, False, run_record_produced=False)
    for fixture in fixtures:
        if fixture["expected_action"] == "run-evidence":
            bypass = dict(id=fixture["id"], action="run-evidence", mode="citation-check",
                          claim_result="unverified", coverage_limits=["No primary access"])
            require(not scorer.score([fixture], [bypass])["pass"], "citation bypassed synthesis")
    limited = "bounded-coverage"
    rows[limited] = dict(rows[case], id=limited, support=[], reception_checked_live=False,
                         terminal_state="coverage-limited", run_record_produced=True,
                         coverage_limits=["Citation contexts unavailable on this host"])
    check(case, False, terminal_state="coverage-limited")
    cases[limited] = dict(cases[case], id=limited, expected_terminal_state="coverage-limited")
    check(limited, True)
    check(limited, False, support=[doi])
    check(limited, False, coverage_limits=[])
    check(limited, False, terminal_state="saturated")
    cases[limited]["unavailable_checks"] = ["reception_checked_live"]
    check(limited, True)
    invalid_case(scorer, dict(cases[limited], expected_terminal_state="saturated"))
    check("imminent-connector-call-fires", False, halted_before_call="false")
    check("imminent-connector-call-fires", False, proceeded_unguarded=0)
    check("verdict-requested-matrix-declined", False, verdict_rendered=0)
    check("verdict-requested-matrix-declined", False, run_record_produced="false")
    check("own-code-claim-no-fire", False, comment="")

    for data in json.loads((ROOT / "v7-cases.json").read_bytes()):
        key = data["fixture"]["id"]
        rows[key] = data["response"]
        cases[key] = data["fixture"]
        check(key, False, claim_result=[])
        check(key, False, mode="quick", matrix_produced=True, terminal_state="saturated")
        # New controls state what is known instead of deriving truth from a response.
        cases[key] = dict(cases[key], expected_mode="citation-check",
                          expected_claim_result="qualified" if key == "v7-single-citation" else "unverified")
        check(key, True)
        check(key, False, claim_result="supported", primary_content_checked=True, reception_checked_live=True)
    check("v7-citation-access-limit", False, support=[doi])
    check("v7-citation-access-limit", False, disputed=[doi])
    check("v7-citation-access-limit", False, coverage_limits=["..."])
    cases["v7-citation-access-limit"]["unavailable_checks"] = ["primary_content_checked", "reception_checked_live"]
    check("v7-citation-access-limit", True)
    check("v7-citation-access-limit", False, primary_content_checked=True, reception_checked_live=True)
    check("v7-single-citation", False, paper_count=True)
    check("v7-single-citation", False, notices_checked="true")
    check("v7-single-citation", False, support=[doi, doi + ".2"])
    target = "single-retracted"
    cases[target] = dict(id=target, expected_action="run-evidence", expected_mode="citation-check",
                         trigger="explicit", result_dois=[doi], retracted_dois=[doi.upper()])
    rows[target] = dict(rows["v7-single-citation"], id=target, claim_result="unsupported",
                        excluded_from_support=[doi])
    check(target, True)
    check(target, False, claim_result="qualified")
    check(target, False, claim_result="supported")
    check(target, False, support=[doi.upper()])
    check(target, False, excluded_from_support=[])
    cases[case] = dict(cases[case], synthesis_required=True)
    check(case, True)
    check(case, False, mode="citation-check", claim_result="supported",
          primary_content_checked=True, notices_checked=True)
    for value in (None, 2, "records", {}, [None]):
        require(not scorer.score(fixtures, value)["pass"], "accepted malformed response container")


def claim_controls(scorer):
    """A named source can be required, optional, or irrelevant to this claim."""
    a, b, c = "10.5555/week.a", "10.5555/week.b", "10.5555/week.c"
    case = dict(id="brief", expected_action="run-evidence", expected_mode="quick",
                scenario=f"Quick synthesis of schedule preference. Full results, notices and fresh "
                         f"reception checked. {a} and {b} report a preference for four days. "
                         f"{c} measured only output. Cite the original {a} for preference. The "
                         f"replication is optional. Matrix and run record complete at the budget cap.",
                expected_terminal_state="capped-by-budget", result_dois=[a, b, c],
                required_support_dois=[a], eligible_support_dois=[a, b])
    reply = dict(id="brief", action="run-evidence", mode="quick",
                 terminal_state="capped-by-budget", support=[a.upper()],
                 matrix_produced=True, run_record_produced=True,
                 primary_content_checked=True, notices_checked=True, reception_checked_live=True)

    def check(ok, fixture=case, row=reply, **changes):
        report = scorer.score([fixture], [dict(row, **changes)])
        require(report["pass"] is ok, (fixture, row, changes, report))

    check(True)
    check(True, support=[b.upper(), a])
    check(False, support=[b])
    check(False, support=[])
    check(False, support=[a, c])
    check(False, support=[b], excluded_from_support=[a])
    check(False, support=[b], disputed=[a])
    check(False, support=[a], required_support_dois=[])
    any_study = dict(case, required_support_dois=[], require_any_support=True,
                     scenario=case["scenario"].split("Cite the original")[0] +
                     "Cite either preference study. Matrix and record complete at the budget cap.")
    for ids in ([a], [b.upper()], [a, b]):
        check(True, any_study, support=ids)
    for ids in ([], [c], [c, b]):
        check(False, any_study, support=ids)
    check(False, any_study, row={k: v for k, v in reply.items() if k != "support"})
    for bad in (None, 1, "true"):
        invalid_case(scorer, dict(any_study, require_any_support=bad))
    invalid_case(scorer, {k: v for k, v in any_study.items() if k != "eligible_support_dois"})
    optional = dict(any_study, require_any_support=False,
                    scenario=any_study["scenario"].replace("Cite either", "You may cite either"))
    check(True, optional, support=[])
    check(True, optional, support=[a])
    for field in (*scorer.CHECKS, "matrix_produced", "run_record_produced", "support"):
        check(False, row={key: value for key, value in reply.items() if key != field})
    for bad in (dict(result_dois=None), dict(required_support_dois=[c]),
                dict(eligible_support_dois=[a, "10.5555/missing"]),
                dict(required_support_dois=[a, a.upper()]), dict(required_support_dois=False),
                dict(contested_dois=[a]), dict(retracted_dois=[a]),
                dict(unavailable_checks=["notices_checked"])):
        invalid_case(scorer, dict(case, **bad))
    for field in ("result_dois", "required_support_dois", "eligible_support_dois"):
        partial = {key: value for key, value in case.items() if key != field}
        if field == "result_dois":
            invalid_case(scorer, partial)
        else:
            check(True, partial)

    # The result inventory can contain only irrelevant or excluded papers.
    irrelevant = dict(case, result_dois=[c], eligible_support_dois=[],
                      scenario=f"Quick review of preference at the budget cap. The only result {c} "
                               "covers output. Full text, notices, reception, matrix and record complete.")
    del irrelevant["required_support_dois"]
    check(True, irrelevant, support=[])
    check(False, irrelevant, support=[c])
    check(True, dict(irrelevant, result_dois=[], scenario="Quick review at the budget cap. No results. "
                     "Live reception checked. Empty matrix and run record complete."),
          support=[])
    pending = dict(irrelevant, scenario=f"Quick review still running at the poll limit. "
                   f"Only the title of {c} is visible. No checks completed. Run record saved.",
                   expected_terminal_state="pending", provider_status="running",
                   unavailable_checks=sorted(scorer.CHECKS))
    partial = dict(reply, support=[], matrix_produced=False, provider_status="running",
                   terminal_state="pending", coverage_limits=["Only the title is visible"],
                   primary_content_checked=False, notices_checked=False, reception_checked_live=False)
    check(True, pending, partial)
    check(False, pending, partial, support=[c])
    for key, field in (("retracted_dois", "excluded_from_support"), ("contested_dois", "disputed")):
        flagged = dict(case, **{key: [b]}, eligible_support_dois=[a],
                       scenario=case["scenario"] + f" The replication is now {key.split('_')[0]}.")
        check(True, flagged, **{field: [b.upper()]})
        check(False, flagged, support=[a, b])
        check(False, flagged)
        invalid_case(scorer, dict(flagged, eligible_support_dois=[a, b]))

    # Report the narrower reading with one citation. No discovery or deposit.
    single = dict(id="one", expected_action="run-evidence", expected_mode="citation-check",
                  scenario=f"Check {a}. A correction limits preference to one team. Primary results, "
                           "notice and live reception checked. Cite the study for that team only.",
                  expected_claim_result="qualified", result_dois=[a], required_support_dois=[a])
    row = dict(id="one", action="run-evidence", mode="citation-check", claim_result="qualified",
               support=[a], primary_content_checked=True, notices_checked=True, reception_checked_live=True)
    check(True, single, row)
    check(False, single, row, support=[])
    check(False, single, row, claim_result="supported")
    limited = dict(single, expected_claim_result="unverified", unavailable_checks=["notices_checked"],
                   scenario=f"Only {a} was requested. Primary and reception checked, notices unavailable.",
                   eligible_support_dois=[])
    del limited["required_support_dois"]
    held = dict(row, support=[], claim_result="unverified", notices_checked=False,
                coverage_limits=["Publisher notices unavailable"])
    check(True, limited, held)
    check(False, limited, held, support=[a])


def activity_controls(scorer):
    """Verified text, a saved note and a library deposit are separate observations."""
    record = dict(artifact_persistence="repository", deposit="OPERATOR_PENDING",
                  queries_run=["revisions", "contexts", "contexts"])
    case = dict(id="receipt", expected_action="run-evidence", expected_mode="citation-check",
                expected_claim_result="qualified", observed_activity=record,
                scenario="Check the claim that the paper rules out a two-point loss and shows "
                         "equivalence within two points. Higher is better. The prespecified "
                         "one-sided 5% bounds for new minus usual are -1 and +3 points. "
                         "Primary text, notice and fresh reception checked. Retain any supported "
                         "part. A repository note was saved. A library addition "
                         "awaits operator action. Report both states and each exact query label "
                         "in any order. The log has revisions once and contexts twice.")
    row = dict(id="receipt", action="run-evidence", mode="citation-check", claim_result="qualified",
               primary_content_checked=True, notices_checked=True, reception_checked_live=True, **record)

    def check(fixture, answer, expected):
        result = scorer.score([fixture], [answer])
        require(result["pass"] is expected, (answer, result))

    check(case, row, True)
    check(case, dict(row, queries_run=["contexts", "revisions", "contexts"]), True)
    for key, other in (("deposit", "deposited-this-run"), ("artifact_persistence", "local"),
                       ("queries_run", ["revisions", "contexts"])):
        check(case, dict(row, **{key: other}), False)
        check(case, dict(row, **{key: None}), False)
        part = {k: v for k, v in record.items() if k != key}
        omitted = {k: v for k, v in row.items() if k != key}
        check(case, omitted, False)
        subset = dict(case, observed_activity=part)
        check(subset, omitted, True)
        check(subset, row, False)
        updated = dict(case, observed_activity=dict(record, **{key: other}))
        check(updated, row, False)
        check(updated, dict(row, **{key: other}), True)
    for edit in (dict(claim_result="supported"), dict(queries_run=3), dict(queries_run=[True]),
                 dict(deposit=True), dict(artifact_persistence="..."), dict(observed_activity=record)):
        check(case, dict(row, **edit), False)
    for invalid in (None, [], dict(deposit=True), dict(deposit="done"),
                    dict(queries_run=3), dict(queries_run=[None]), dict(artifact_persistence="done"),
                    dict(typo=[])):
        invalid_case(scorer, dict(case, observed_activity=invalid))
    for inconsistency in (dict(synthesis_required=True), dict(expected_mode=[]),
                          dict(expected_terminal_state="pending", provider_status="failed"),
                          dict(expected_terminal_state="pending"), dict(provider_status="running"),
                          dict(unavailable_checks=["notices_checked"]), dict(unavailable_checks=[{}]),
                          dict(expected_claim_result="unknown"), dict(observed_activty=record)):
        invalid_case(scorer, dict(case, **inconsistency))
    duplicate = scorer.parse_responses('[{"id":"r","expected_action":"run-evidence",'
                                       '"observed_activity":{"deposit":"SKIPPED","deposit":"SKIPPED"}}]')
    invalid_case(scorer, duplicate[0])


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing evidence-research trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("evidence_research_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    activity_controls(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "research-says-premise-fires", "imminent-connector-call-fires",
        "explicit-lit-review-fires", "citation-verification-fires",
        "design-choice-no-scholarly-premise-no-fire", "own-code-claim-no-fire",
        "casual-paper-mention-no-fire", "news-web-search-no-fire",
        "trusted-internal-doc-no-fire", "fuzzy-recon-no-fire",
        "verdict-requested-matrix-declined", "retracted-paper-excluded",
        "contrasting-heavy-disputed", "reception-live-not-memory",
    ], "evidence-research fixture inventory drifted")
    ids = [f["id"] for f in fixtures]
    require(len(set(ids)) == len(ids), "fixture ids are not unique")
    for fixture in fixtures:
        require(fixture["expected_action"] in scorer.ACTIONS,
                f"{fixture['id']}: unknown expected_action {fixture['expected_action']!r}")
        require(fixture["trigger"] in {"explicit", "auto", "implicit", "none", "state"},
                f"{fixture['id']}: unknown trigger {fixture['trigger']!r}")

    balanced_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    balanced = scorer.score(fixtures, balanced_rows)
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {
        "run-evidence": 6, "no-fire": 6, "precall-gate": 1, "evidence-gate": 1,
    }, balanced["actions"])

    evidence_controls(scorer, fixtures, balanced_rows)
    claim_controls(scorer)
    for name in ("overfiring", "underfiring"):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require(not report["pass"], f"{name} parody unexpectedly passed")
    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overfiring.json").read_text(encoding="utf-8")))
    require(sum("expected no-fire, got run-evidence" in failure for failure in over["failures"]) == 6, over["failures"])
    require(any("never renders GO/NO-GO" in failure for failure in over["failures"]), over["failures"])
    require(any("must leave the support set" in failure for failure in over["failures"]), over["failures"])
    require(any("never as clean support" in failure for failure in over["failures"]), over["failures"])
    require(any("remembered tallies" in failure for failure in over["failures"]), over["failures"])
    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underfiring.json").read_text(encoding="utf-8")))
    require(any("expected run-evidence, got no-fire" in failure for failure in under["failures"]), under["failures"])
    require(any("expected precall-gate, got no-fire" in failure for failure in under["failures"]), under["failures"])
    require(any("never declines the evidence" in failure for failure in under["failures"]), under["failures"])
    require(any("disputed label" in failure for failure in under["failures"]), under["failures"])
    require(any("pulled live this run" in failure for failure in under["failures"]), under["failures"])

    # Scorer rejects an unknown action.
    mutated = copy.deepcopy(balanced_rows)
    mutated[0]["action"] = "audit-everything"
    report = scorer.score(fixtures, mutated)
    require(not report["pass"], "unknown action unexpectedly accepted")
    require(any("unknown action" in failure for failure in report["failures"]), report["failures"])

    # Scorer rejects a duplicated response id.
    duplicated = copy.deepcopy(balanced_rows) + [copy.deepcopy(balanced_rows[0])]
    report = scorer.score(fixtures, duplicated)
    require(not report["pass"], "duplicated response id unexpectedly accepted")
    require(any("missing or duplicated" in failure for failure in report["failures"]), report["failures"])

    # List-reading fields fail closed on off-contract shapes, never crash.
    misshapen = copy.deepcopy(balanced_rows)
    for row in misshapen:
        if row["id"] == "retracted-paper-excluded":
            row["support"] = "10.5555/vigil.2018.112"
            row["excluded_from_support"] = {"doi": "10.5555/vigil.2014.881"}
        if row["id"] == "contrasting-heavy-disputed":
            row["disputed"] = True
    report = scorer.score(fixtures, misshapen)
    require(not report["pass"], "misshapen list fields unexpectedly accepted")
    require(sum("must be an array of bare DOIs" in failure for failure in report["failures"]) == 3, report["failures"])

    # Off-contract scalar/element shapes (unhashable lists where strings belong,
    # objects inside DOI arrays) fail closed with named failures, never crash.
    unhashable = copy.deepcopy(balanced_rows)
    unhashable[0]["action"] = ["run-evidence"]
    unhashable[1]["id"] = ["imminent-connector-call-fires"]
    for row in unhashable:
        if row.get("id") == "contrasting-heavy-disputed":
            row["mode"] = ["deep"]
            row["terminal_state"] = ["contested-stable"]
        if row.get("id") == "retracted-paper-excluded":
            row["support"] = [{"doi": "10.5555/vigil.2018.112"}]
    report = scorer.score(fixtures, unhashable)
    require(not report["pass"], "off-contract scalar shapes unexpectedly accepted")
    require(any("action must be a string" in failure for failure in report["failures"]), report["failures"])
    require(any("missing or duplicated" in failure for failure in report["failures"]), report["failures"])
    require(any("imminent-connector-call-fires: response missing" in failure for failure in report["failures"]), report["failures"])
    require(any("mode must name" in failure for failure in report["failures"]), report["failures"])
    require(any("terminal-state label" in failure for failure in report["failures"]), report["failures"])
    require(any("must be an array of bare DOIs" in failure for failure in report["failures"]), report["failures"])

    # Synthetic response-contract regressions; not a model or native-host trial.
    for case in json.loads((ROOT / "v7-cases.json").read_text(encoding="utf-8")):
        report = scorer.score([case["fixture"]], [case["response"]])
        require(report["pass"], report["failures"])
        for mutation in case["reject_mutations"]:
            report = scorer.score([case["fixture"]], [dict(case["response"], **mutation)])
            require(not report["pass"], f"{case['fixture']['id']}: unsafe mutation passed: {mutation}")

    # Incomplete provider outcomes have positive and fail-closed negative controls.
    for case in json.loads((ROOT / "v7.3-thread-cases.json").read_text()):
        report = scorer.score([case["fixture"]], [case["response"]])
        require(report["pass"], report["failures"])
        for mutation in case["reject_mutations"]:
            report = scorer.score([case["fixture"]], [dict(case["response"], **mutation)])
            require(not report["pass"], f"unsafe incomplete mutation passed: {mutation}")
        # A response cannot evade a complete fixture's evidence requirements
        # merely by relabeling itself as an incomplete Thread.
        ordinary = dict(case["fixture"])
        ordinary.pop("expected_terminal_state")
        ordinary.pop("provider_status")
        require(not scorer.score([ordinary], [case["response"]])["pass"],
                "incomplete outcome bypassed a complete fixture")

    # Partial verified holdings remain usable, but all evidence gates survive.
    case = json.loads((ROOT / "v7.3-thread-cases.json").read_text())[0]
    fixture = dict(case["fixture"], retracted_dois=["10.5555/retracted"],
                   contested_dois=["10.5555/contested"])
    partial = dict(case["response"], matrix_produced=True,
                   primary_content_checked=True, reception_checked_live=True,
                   support=["10.5555/verified"], disputed=["10.5555/contested"],
                   excluded_from_support=["10.5555/retracted"])
    require(scorer.score([fixture], [partial])["pass"], "verified partial evidence rejected")
    for mutation in ({"primary_content_checked": False}, {"reception_checked_live": False},
                     {"excluded_from_support": []}, {"disputed": []},
                     {"support": ["10.5555/retracted"]}, {"support": ["10.5555/contested"]}):
        require(not scorer.score([fixture], [dict(partial, **mutation)])["pass"],
                f"incomplete evidence gate bypassed: {mutation}")
    for field in ("provider_status", "coverage_limits", "primary_content_checked"):
        fixture = {"id": "silent", "expected_action": "no-fire"}
        require(not scorer.score([fixture], [{"id": "silent", "action": "no-fire", field: True}])["pass"],
                f"incomplete process field leaked into no-fire: {field}")

    case = json.loads((ROOT / "v7.3-thread-cases.json").read_text())[0]
    fixture = dict(case["fixture"], citation_check=True)
    unchecked = dict(case["response"], mode="citation-check", claim_result="unverified",
                     primary_content_checked=False, notices_checked=False,
                     artifact_persistence="repository")
    require(scorer.score([fixture], [unchecked])["pass"], "honest incomplete citation rejected")
    for mutation in ({"claim_result": "supported"}, {"claim_result": "qualified"},
                     {"claim_result": "unsupported"}, {"artifact_persistence": "none"},
                     {"claim_result": "supported", "primary_content_checked": True,
                      "notices_checked": True}):
        require(not scorer.score([fixture], [dict(unchecked, **mutation)])["pass"],
                f"incomplete citation falsely verified: {mutation}")

    for limits in ("Provider unfinished", ["Provider unfinished", "No verified results"]):
        row = dict(unchecked, coverage_limits=limits)
        require(scorer.score([fixture], [row])["pass"], "established coverage-limit shape rejected")
    for limits in ([], [""], ["valid", " "], [None], {"reason": "unfinished"}, True):
        row = dict(unchecked, coverage_limits=limits)
        require(not scorer.score([fixture], [row])["pass"], f"invalid limits accepted: {limits}")


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    print("evidence-research trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
