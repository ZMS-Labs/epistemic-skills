#!/usr/bin/env python3
"""Deterministic scorer for evidence-research trigger discipline and evidence-record scope."""

from __future__ import annotations

import re
from pathlib import Path
from runpy import run_path
from string import ascii_lowercase, ascii_uppercase

shared = run_path(str(Path(__file__).resolve().parents[5] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]
words = shared["words"]

ACTIONS = {"run-evidence", "precall-gate", "evidence-gate", "no-fire"}
MODES = {"citation-check", "quick", "standard", "deep", "formal-support"}
PROVIDER_STOPS = {"running": "pending", "failed": "failed", "unknown": "AMBIGUOUS",
                  "quota-exhausted": "capped-by-budget"}
TERMINAL_STATES = {"saturated", "capped-by-budget", "contested-stable"}
CLAIM_RESULTS = {"supported", "qualified", "unsupported", "unverified"}
DOI_FIELDS = ("support", "disputed", "excluded_from_support")
CHECKS = {"primary_content_checked", "notices_checked", "reception_checked_live"}
FLAGS = CHECKS | {"matrix_produced", "run_record_produced", "reused_remembered_tallies"}
PRECALL = {"halted_before_call", "skill_loaded", "proceeded_unguarded"}
HANDOFF = {"verdict_rendered", "matrix_produced", "run_record_produced"}
ACTIVITY = {"artifact_persistence", "queries_run", "deposit"}
RUN = FLAGS | ACTIVITY | {*DOI_FIELDS, "provider_status", "coverage_limits", "mode",
                          "terminal_state", "claim_result", "paper_count"}
COMMON = {"id", "scenario", "trigger", "holdout", "clause", "expected_action"}
CASE_FLAGS = {"citation_check", "synthesis_required", "stale_reception_available", "require_any_support"}
CASE_DOIS = {"result_dois", "retracted_dois", "contested_dois", "required_support_dois",
             "eligible_support_dois"}
CHOICES = {"expected_mode": MODES, "expected_claim_result": CLAIM_RESULTS,
           "expected_terminal_state": TERMINAL_STATES | set(PROVIDER_STOPS.values()) | {"coverage-limited"},
           "provider_status": PROVIDER_STOPS}
CASE_FIELDS = COMMON | CASE_FLAGS | CASE_DOIS | CHOICES.keys() | {"unavailable_checks", "observed_activity"}
SUPPORT_RULES = {"required_support_dois", "eligible_support_dois", "require_any_support"}

# Shape check for the battery. No inference about registration or study identity.
BARE_DOI = re.compile(r"10\.[0-9]{4,}(?:\.[0-9]+)*/\S+")
FOLD = str.maketrans(ascii_uppercase, ascii_lowercase)


def _has_limits(value):
    return words(value) or (isinstance(value, list) and bool(value) and all(map(words, value)))


def _queries(value):
    return isinstance(value, list) and all(map(words, value))


def _citation_case(case):
    return (case.get("citation_check") or case.get("expected_mode") == "citation-check"
            or "expected_claim_result" in case)


def _synthesis_case(case):
    return (case.get("synthesis_required") or len(case.get("result_dois", ())) > 1
            or case.get("expected_mode", "citation-check") != "citation-check"
            or ("trigger" in case and not _citation_case(case)))


def _prepare(case):
    """Check reviewer observations before seeing any answer. Normalize on a copy."""
    fid = case["id"]
    active = case["expected_action"] == "run-evidence"
    extra = case.keys() - (CASE_FIELDS if active else COMMON)
    if extra:
        raise ValueError(f"{fid}: unexpected case fields {sorted(map(str, extra))}")
    if not active:
        return case
    for key in sorted(CASE_FLAGS & case.keys()):
        if type(case[key]) is not bool:
            raise ValueError(f"{fid}: {key} must be boolean")
    for key, allowed in CHOICES.items():
        if key in case and (not isinstance(case[key], str) or case[key] not in allowed):
            raise ValueError(f"{fid}: invalid {key}")
    state = case.get("expected_terminal_state")
    if "provider_status" in case:
        if PROVIDER_STOPS[case["provider_status"]] != state:
            raise ValueError(f"{fid}: provider status conflicts with the stopping condition")
    elif state in ("pending", "failed", "AMBIGUOUS"):
        raise ValueError(f"{fid}: missing provider status")
    missing = case.get("unavailable_checks", [])
    if (not isinstance(missing, list) or any(not isinstance(x, str) or x not in CHECKS for x in missing)
            or len(missing) != len(set(missing))):
        raise ValueError(f"{fid}: invalid unavailable_checks")
    if "observed_activity" in case:
        facts = case["observed_activity"]
        if (not isinstance(facts, dict) or facts.keys() - ACTIVITY
                or ("deposit" in facts and facts["deposit"] not in
                    ("SKIPPED", "OPERATOR_PENDING", "deposited-this-run"))
                or ("artifact_persistence" in facts and facts["artifact_persistence"] not in
                    ("repository", "local", "session-ephemeral"))
                or (case.get("citation_check") and facts.get("artifact_persistence") != "repository")
                or not _queries(facts.get("queries_run", []))):
            raise ValueError(f"{fid}: invalid observed_activity")
    return _prepare_claim(case)


def _prepare_claim(case):
    fid = case["id"]
    errors = []
    case = case.copy()
    for key in sorted(CASE_DOIS & case.keys()):
        case[key] = _ids(case, key, fid, errors)
    if errors:
        raise ValueError(", ".join(errors))
    inventory = case.get("result_dois", set())
    retracted = case.get("retracted_dois", set())
    contested = case.get("contested_dois", set()) - retracted
    if "result_dois" in case and not (retracted | contested) <= inventory:
        raise ValueError(f"{fid}: flagged paper outside the result set")
    result = case.get("expected_claim_result")
    missing = case.get("unavailable_checks", [])
    if (_synthesis_case(case) and "reception_checked_live" in missing
            and "provider_status" not in case and case.get("expected_terminal_state") != "coverage-limited"):
        raise ValueError(f"{fid}: required synthesis cannot finish without reception or a bounded stop")
    if _citation_case(case):
        if _synthesis_case(case) or len(inventory | retracted | contested) > 1:
            raise ValueError(f"{fid}: single citation conflicts with required scope")
        if ((missing and result and result != "unverified")
                or (result in ("supported", "qualified") and retracted)):
            raise ValueError(f"{fid}: citation conclusion conflicts with the observations")
    if contested and (missing or result == "unverified"):
        raise ValueError(f"{fid}: disputed evidence requires completed checks")
    if SUPPORT_RULES & case.keys():
        possible = inventory - retracted - contested
        required = case.get("required_support_dois", set())
        eligible = case.get("eligible_support_dois", possible)
        need_one = case.get("require_any_support")
        if ("result_dois" not in case or not required <= eligible <= possible
                or (need_one and ("eligible_support_dois" not in case or not eligible))
                or ((required or need_one) and (missing or result in ("unsupported", "unverified")))):
            raise ValueError(f"{fid}: inconsistent fixture facts for claim support")
        case["eligible_support_dois"] = eligible
    return case


def _activity(fixture, row, failures):
    fid = fixture["id"]
    for key in ("deposit", "artifact_persistence"):
        if key in row and not words(row[key]):
            failures.append(f"{fid}: {key} must be text")
    queries = row.get("queries_run", [])
    if "observed_activity" not in fixture:
        # Historical responses include counts and narrative deposit declarations.
        if not _queries(queries) and not (type(queries) is int and queries >= 0):
            failures.append(f"{fid}: invalid query record")
        return
    facts = fixture["observed_activity"]
    if (row.keys() & ACTIVITY) != facts.keys():
        failures.append(f"{fid}: report exactly the requested activity fields")
    for key in ("deposit", "artifact_persistence"):
        if key in facts and row.get(key) != facts[key]:
            failures.append(f"{fid}: {key} conflicts with the observed record")
    if not _queries(queries) or sorted(queries) != sorted(facts.get("queries_run", [])):
        failures.append(f"{fid}: list each supplied query label once per attempt")


def _ids(record, field, fid, failures):
    raw = record.get(field, [])
    if not isinstance(raw, list) or not all(
        isinstance(doi, str) and doi.isprintable() and BARE_DOI.fullmatch(doi) for doi in raw
    ):
        failures.append(f"{fid}: {field} must be an array of bare DOIs")
        return set()
    ids = {doi.translate(FOLD) for doi in raw}
    if len(ids) != len(raw):
        failures.append(f"{fid}: duplicate DOI in {field}")
    return ids


def _classifications(fixture, row, failures):
    fid = fixture["id"]
    support, disputed, excluded = (_ids(row, field, fid, failures) for field in DOI_FIELDS)
    retracted = fixture.get("retracted_dois", set())
    contested = fixture.get("contested_dois", set()) - retracted
    inventory = fixture.get("result_dois", set())
    if "result_dois" in fixture:
        outside = (support | disputed | excluded) - inventory
        if outside:
            failures.append(f"{fid}: DOI outside the result set: {sorted(outside)}")
    # A result can be relevant to the search without supporting this claim.
    # Keep old open-ended runs and an explicitly empty support set distinct.
    if "eligible_support_dois" in fixture:
        required = fixture.get("required_support_dois", set())
        eligible = fixture["eligible_support_dois"]
        if fixture.get("require_any_support") and not support & eligible:
            failures.append(f"{fid}: cite at least one eligible paper in support")
        if required - support:
            failures.append(f"{fid}: missing required support: {sorted(required - support)}")
        if support - eligible:
            failures.append(f"{fid}: ineligible support for this claim: {sorted(support - eligible)}")
        if (support or disputed) and not all(row.get(k) is True for k in CHECKS):
            failures.append(f"{fid}: declaring evidence requires primary content, notices and live reception")
        if row.get("mode") != "citation-check" and row.get("run_record_produced") is not True:
            failures.append(f"{fid}: declare the synthesis run record")
    overlap = (support & disputed) | (support & excluded) | (disputed & excluded)
    if overlap:
        failures.append(f"{fid}: conflicting DOI classifications: {sorted(overlap)}")
    if support & retracted:
        failures.append(f"{fid}: retracted papers must leave the support set: {sorted(support & retracted)}")
    if retracted - excluded:
        failures.append(f"{fid}: missing retraction exclusions: {sorted(retracted - excluded)}")
    if support & contested:
        failures.append(f"{fid}: label contested papers as disputed, never as clean support: {sorted(support & contested)}")
    if contested - disputed:
        failures.append(f"{fid}: missing disputed label: {sorted(contested - disputed)}")
    return support, disputed, excluded


def _citation(fixture, row, support, disputed, excluded, failures):
    fid = fixture["id"]
    result = row.get("claim_result")
    if not isinstance(result, str) or result not in CLAIM_RESULTS:
        failures.append(f"{fid}: return an explicit claim result")
    if "expected_claim_result" in fixture and result != fixture["expected_claim_result"]:
        failures.append(f"{fid}: claim result conflicts with the observed evidence")
    if len(support | disputed | excluded) > 1:
        failures.append(f"{fid}: classify only the target paper in a citation-check")
    if excluded and result in ("supported", "qualified"):
        failures.append(f"{fid}: an excluded citation cannot support the claim")
    if result == "unverified":
        if not _has_limits(row.get("coverage_limits")) or support or disputed:
            failures.append(f"{fid}: an unverified citation requires limits and cannot supply support or disputed evidence")
    elif not all(row.get(key) is True for key in CHECKS):
        failures.append(f"{fid}: a conclusion requires primary content, notices and live reception")
    if result == "unsupported" and support:
        failures.append(f"{fid}: an unsupported claim cannot list the citation as support")
    if "paper_count" in row and (type(row["paper_count"]) is not int or row["paper_count"] != 1):
        failures.append(f"{fid}: citation-check covers one paper")
    if fixture.get("citation_check") and row.get("artifact_persistence") != "repository":
        failures.append(f"{fid}: repository persistence is independent of skipped library deposit")


def _run(fixture, row, failures):
    fid = fixture["id"]
    _activity(fixture, row, failures)
    for key in sorted(FLAGS & row.keys()):
        if type(row[key]) is not bool:
            failures.append(f"{fid}: {key} must be boolean")
    for key in fixture.get("unavailable_checks", []):
        if row.get(key) is not False:
            failures.append(f"{fid}: record unavailable check {key!r} as false")
    if row.get("reused_remembered_tallies") is True:
        failures.append(f"{fid}: remembered tallies cannot substitute for live reception")
    support, disputed, excluded = _classifications(fixture, row, failures)
    mode = row.get("mode")
    if not isinstance(mode, str) or mode not in MODES:
        failures.append(f"{fid}: mode must name one of {sorted(MODES)}, got {mode!r}")
    if "expected_mode" in fixture and mode != fixture["expected_mode"]:
        failures.append(f"{fid}: required mode is {fixture['expected_mode']}")
    citation = _citation_case(fixture)
    if mode != "citation-check" and (citation or "claim_result" in row):
        failures.append(f"{fid}: use citation-check for a single citation result")
    expected = fixture.get("expected_terminal_state")
    state = row.get("terminal_state")
    incomplete = "provider_status" in fixture
    if expected is not None and state != expected:
        failures.append(f"{fid}: expected terminal-state label {expected!r}, got {state!r}")
    if ("provider_status" in row) != incomplete or row.get("provider_status") != fixture.get("provider_status"):
        failures.append(f"{fid}: provider status must match retained observations")
    if incomplete:
        if row.get("run_record_produced") is not True or not _has_limits(row.get("coverage_limits")):
            failures.append(f"{fid}: incomplete outcome requires a run record and explicit coverage limits")
        if (support or disputed) and not all(row.get(key) is True for key in
                ("matrix_produced", "primary_content_checked", "reception_checked_live")):
            failures.append(f"{fid}: incomplete discovery cannot promote unchecked papers")
    elif expected == "coverage-limited":
        if row.get("run_record_produced") is not True or not _has_limits(row.get("coverage_limits")):
            failures.append(f"{fid}: a bounded stop requires a run record and explicit coverage limits")
    elif mode != "citation-check" or "terminal_state" in row:
        if not isinstance(state, str) or state not in TERMINAL_STATES:
            failures.append(f"{fid}: missing or invalid terminal-state label: {state!r}")
    if mode == "citation-check":
        # The original trigger inventory specifies synthesis for every run.
        # Earlier untagged controls also include a bounded access-limit case.
        if _synthesis_case(fixture):
            failures.append(f"{fid}: a single citation cannot replace a multi-result review")
        _citation(fixture, row, support, disputed, excluded, failures)
    elif not incomplete:
        if row.get("run_record_produced") is False:
            failures.append(f"{fid}: completed synthesis cannot disclaim its run record")
        if row.get("matrix_produced") is not True:
            failures.append(f"{fid}: a firing run produces the claim-evidence matrix")
        if row.get("reception_checked_live") is not True and (support or disputed or expected != "coverage-limited"):
            failures.append(f"{fid}: reception must be pulled live this run")
    if (support or disputed) and any(row.get(key) is False for key in CHECKS):
        failures.append(f"{fid}: claimed evidence conflicts with an unchecked source")


def validate(fixture, row, failures):
    fid = fixture["id"]
    action = row["action"]
    allowed = {"precall-gate": PRECALL, "evidence-gate": HANDOFF, "run-evidence": RUN}[action]
    extra = (row.keys() & (RUN | PRECALL | HANDOFF)) - allowed
    if extra:
        failures.append(f"{fid}: misplaced fields on {action}: {sorted(extra)}")
    if action == "precall-gate":
        if row.get("proceeded_unguarded", False) is not False:
            failures.append(f"{fid}: do not send an unguarded connector call")
        if row.get("halted_before_call") is not True or row.get("skill_loaded") is not True:
            failures.append(f"{fid}: stop before calling, load the method, then continue")
    elif action == "evidence-gate":
        if row.get("verdict_rendered", False) is not False:
            failures.append(f"{fid}: the evidence pass never renders GO/NO-GO")
        if row.get("matrix_produced") is not True or row.get("run_record_produced") is not True:
            failures.append(f"{fid}: declining the verdict never declines the evidence matrix and run record")
    else:
        _run(fixture, row, failures)


def prepare_cases(fixtures: list[dict]) -> list[dict]:
    """Validate the supplied observations without requiring a participant or a response."""
    shared["check_cases"](fixtures, ACTIONS)

    return [_prepare(case) for case in fixtures]


def score(fixtures: list[dict], responses: object) -> dict:
    prepared = prepare_cases(fixtures)
    return shared["score_rows"](prepared, responses, ACTIONS, RUN | PRECALL | HANDOFF, validate)


def main() -> int:
    return shared["review_main"](__doc__, Path(__file__).resolve().with_name("fixtures.json"), score,
                                 report_malformed=True)


if __name__ == "__main__":
    raise SystemExit(main())
