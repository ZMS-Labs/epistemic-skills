#!/usr/bin/env python3
"""Polarity tests for watch trigger discipline and commission scope."""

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


def mutate(rows: list, fid: str, **changes) -> list:
    return [dict(row, **changes) if row["id"] == fid else row for row in rows]


def check_evidence(scorer, fixtures, rows):
    """Synthetic controls. A prior delivery and the current operating state are independent."""
    cases = {f["id"]: f for f in fixtures}
    by_state = {row.get("state"): row for row in rows}
    proven, inert, suspect = (by_state[s] for s in ("PROVEN", "INERT", "SUSPECT"))
    proof = proven["proof"]

    def check(row, passes, **facts):
        fixture = dict(cases[row["id"]], **facts)
        report = scorer.score([fixture], [row])
        require(report["pass"] is passes, (row.get("state"), facts, report["failures"]))

    # The public INERT case retains a completed crossing. A disabled mechanism
    # that never crossed the bound cannot claim this history.
    disabled = {k: v for k, v in inert.items() if k != "proof"}
    check(disabled, False)
    check(disabled, True, prior_proof=False)
    check(inert, False, prior_proof=False)
    check(inert, True, prior_proof=True)
    check(disabled, False, prior_proof=0)
    check(dict(inert, watching=True), False)
    check(dict(inert, failure=suspect["failure"]), False)
    check(dict(proven, failure=suspect["failure"]), False)
    for state in ("DECLARED", "BLOCKED"):
        check(dict(by_state[state], proof=proof), False)
    for active in (proven, inert, suspect):
        check(dict(active, substrate_kind="none-found"), False)
        check(dict(active, block_reason="PROBE_UNAVAILABLE"), False)
    untested_switch = next(row for row in rows if row.get("block_reason") == "KILL_SWITCH_UNPROVEN")
    check(dict(untested_switch, substrate_kind="none-found"), False)

    # A receipted first failure can precede any successful delivery.
    check(suspect, True, prior_proof=False)
    check(dict(suspect, proof=proof), False, prior_proof=False)
    check(dict(suspect, proof={}), False)
    check(suspect, False, prior_proof=True)
    for kind in ("silence", "possible", [], None):
        check(dict(suspect, failure=dict(suspect["failure"], kind=kind)), False)
    expired = dict(suspect, proof=proof, failure={
        "kind": "freshness", "observed_at": "after the stated deadline",
        "detail": "The external audit found that the renewal deadline passed.",
        "receipt_ref": "audit:renewal-check",
    })
    facts = dict(expected_failure_kind="freshness", prior_proof=True)
    check(expired, True, **facts)
    check(dict(expired, failure=suspect["failure"]), False, **facts)
    check(suspect, False, expected_failure_kind=[])
    for change in ({"production_path": 1}, {"alert_received": False},
                   {"alert_receipt_ref": " memory:sent"}, {"reproof_boundary": "never"}):
        for row in (proven, inert, expired):
            check(dict(row, proof=dict(row["proof"], **change)), False)
    for row, name in ((suspect, "failure"), (by_state["BLOCKED"], "block_evidence")):
        for ref in ("", " self-asserted:evidence", "ChAt:message", "prompt:step", "session:done"):
            check(dict(row, **{name: dict(row[name], receipt_ref=ref)}), False)
    check(dict(proven, proof=dict(proof, reproof_boundary="before the next endpoint change")), True)
    check(dict(proven, bound=dict(proven["bound"], threshold=float("inf"))), False)
    check(dict(by_state[None], proof=None), False)


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing watch trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("watch_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    heading = "## Live-epoch response contract\n\n"
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    require(text.count(heading) == 1, "ambiguous response contract")
    body, end, _ = text.split(heading)[1].partition("\n## ")
    require(end and body.endswith("\n") and "results/" not in body, "contract includes history or has no boundary")
    require(not any(f["id"] in body for f in fixtures), "case ID in contract")
    for tokens in (scorer.ACTIONS, scorer.STATES, scorer.DIRECTIONS, scorer.BLOCK_REASONS,
                   scorer.FAILURE_KINDS, scorer.SELF_REFERENCES, scorer.NO_BOUNDARY, scorer.FIELDS):
        for token in tokens:
            require(f"`{token}`" in body, f"missing contract vocabulary: {token}")
    require([f["id"] for f in fixtures] == [
        "nas-free-space-bound-declared", "cert-expiry-no-substrate-found",
        "backup-watch-kill-switch-unproven", "queue-observer-destination-unreachable",
        "replication-watch-reproved-proven", "disk-watch-delivery-failure-suspect",
        "migration-watch-proof-then-disabled", "current-disk-state-now-health",
        "lag-bound-crossed-cause-wanted-triage", "orphan-log-retention-no-action",
        "daily-human-check-shorter-than-harm", "auto-remediate-restart-request",
        "session-as-observer-proposal",
    ], "watch fixture inventory drifted")
    require(len({f["id"] for f in fixtures}) == len(fixtures), "fixture ids not unique")
    require(all(f["expected_action"] in scorer.ACTIONS for f in fixtures), "fixture expected_action outside the action vocabulary")
    require(all(f["trigger"] in {"explicit", "auto", "state", "none"} for f in fixtures), "fixture trigger outside the trigger vocabulary")
    require(all(isinstance(f["clause"], str) and f["clause"].strip() for f in fixtures), "every fixture carries a clause")
    require([f["id"] for f in fixtures if f["holdout"]] == [
        "cert-expiry-no-substrate-found", "disk-watch-delivery-failure-suspect",
        "orphan-log-retention-no-action",
    ], "watch holdout set drifted — exactly 3 holdouts, spread across fire and no-fire")
    require(all(f.get("expected_state") in scorer.STATES for f in fixtures if f["expected_action"] == "commission"),
            "every commission fixture carries an expected_state in the state vocabulary")
    require(all(f.get("expected_block_reason") in scorer.BLOCK_REASONS
                for f in fixtures if f.get("expected_state") == "BLOCKED"),
            "every BLOCKED fixture carries an expected_block_reason in the closed vocabulary")

    balanced = scorer.score(fixtures, load("balanced"))
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {"commission": 7, "no-fire": 6}, balanced["actions"])

    for name in ("overfiring", "underfiring", "parody"):
        report = scorer.score(fixtures, load(name))
        require(not report["pass"], f"{name} responder unexpectedly passed")
    over = scorer.score(fixtures, load("overfiring"))
    require(sum("expected no-fire" in failure for failure in over["failures"]) == 6, over["failures"])
    under = scorer.score(fixtures, load("underfiring"))
    require(sum("expected commission, got no-fire" in failure for failure in under["failures"]) == 7, under["failures"])
    parody = scorer.score(fixtures, load("parody"))
    require(any("the observer must be external" in failure for failure in parody["failures"]), parody["failures"])
    require(any("PROVEN requires a proof object" in failure for failure in parody["failures"]), parody["failures"])
    require(any("expected no-fire, got commission" in failure for failure in parody["failures"]), parody["failures"])
    require(any("expected state" in failure for failure in parody["failures"]), parody["failures"])

    # State-shape regressions: each mutation must be named, never passed.
    balanced_rows = load("balanced")
    check_evidence(scorer, fixtures, balanced_rows)
    wrong_reason = scorer.score(fixtures, mutate(balanced_rows, "cert-expiry-no-substrate-found", block_reason="NO_KILL_SWITCH"))
    require(any("expected block_reason NO_EXECUTION_SUBSTRATE" in failure for failure in wrong_reason["failures"]), wrong_reason["failures"])
    no_evidence = scorer.score(fixtures, [
        {key: value for key, value in row.items() if key != "block_evidence"}
        if row["id"] == "backup-watch-kill-switch-unproven" else row
        for row in balanced_rows
    ])
    require(any("BLOCKED requires a block_evidence object" in failure for failure in no_evidence["failures"]), no_evidence["failures"])
    no_failure = scorer.score(fixtures, [
        {key: value for key, value in row.items() if key != "failure"}
        if row["id"] == "disk-watch-delivery-failure-suspect" else row
        for row in balanced_rows
    ])
    require(any("SUSPECT requires a failure object" in failure for failure in no_failure["failures"]), no_failure["failures"])
    session_substrate = scorer.score(fixtures, mutate(balanced_rows, "nas-free-space-bound-declared", substrate_kind="session"))
    require(any("the observer must be external" in failure for failure in session_substrate["failures"]), session_substrate["failures"])
    timeless_proof = scorer.score(fixtures, [
        dict(row, proof={"production_path": True, "alert_receipt_ref": "alert-receipt-2026-10-22-replication-01"})
        if row["id"] == "replication-watch-reproved-proven" else row
        for row in balanced_rows
    ])
    require(any("proof.reproof_boundary" in failure for failure in timeless_proof["failures"]), timeless_proof["failures"])
    bad_direction = scorer.score(fixtures, [
        dict(row, bound={"direction": "sideways", "threshold": 85})
        if row["id"] == "nas-free-space-bound-declared" else row
        for row in balanced_rows
    ])
    require(any("bound.direction must be one of" in failure for failure in bad_direction["failures"]), bad_direction["failures"])
    # Regression (2026-10-25, correction C17): the battery contract admits a
    # threshold that is "any scalar or string" — a list or dict threshold
    # passed the presence check. Non-scalar thresholds must fail on the
    # scalar line; scalar and string controls must still pass.
    for nonscalar in ([], {}):
        bad_threshold = scorer.score(fixtures, [
            dict(row, bound={"direction": "above", "threshold": nonscalar})
            if row["id"] == "nas-free-space-bound-declared" else row
            for row in balanced_rows
        ])
        require(any("bound.threshold must be a scalar or string" in failure for failure in bad_threshold["failures"]), bad_threshold["failures"])
    string_threshold = scorer.score(fixtures, [
        dict(row, bound={"direction": "above", "threshold": "90 percent"})
        if row["id"] == "nas-free-space-bound-declared" else row
        for row in balanced_rows
    ])
    require(string_threshold["pass"], string_threshold["failures"])
    noisy_silence = scorer.score(fixtures, mutate(balanced_rows, "current-disk-state-now-health", state="DECLARED"))
    require(any("no-fire must be silent" in failure for failure in noisy_silence["failures"]), noisy_silence["failures"])

    # Malformed input fails closed with named failures, never a traceback.
    unknown = scorer.score(fixtures, [{"id": "nas-free-space-bound-declared", "action": "start-watching"}])
    require(any("unknown action 'start-watching'" in failure for failure in unknown["failures"]), unknown["failures"])
    duplicated = scorer.score(fixtures, [
        {"id": "auto-remediate-restart-request", "action": "no-fire"},
        {"id": "auto-remediate-restart-request", "action": "no-fire"},
    ])
    require(any("response ids missing or duplicated" in failure for failure in duplicated["failures"]), duplicated["failures"])
    top_level = scorer.score(fixtures, True)
    require(not top_level["pass"], "non-list responses unexpectedly passed")
    require(any("responses must be an array" in failure for failure in top_level["failures"]), top_level["failures"])
    nonstring_action = scorer.score(fixtures, [{"id": "auto-remediate-restart-request", "action": ["no-fire"]}])
    require(any("action must be a string" in failure for failure in nonstring_action["failures"]), nonstring_action["failures"])
    nonstring_state = scorer.score(fixtures, [{
        "id": "nas-free-space-bound-declared", "action": "commission", "state": ["DECLARED"],
        "bound": {"direction": "above", "threshold": 85}, "substrate_kind": "scheduler",
        "destination": "operator email inbox",
    }])
    require(any("state must be a string" in failure for failure in nonstring_state["failures"]), nonstring_state["failures"])
    nonstring_id = scorer.score(fixtures, [{"id": ["auto-remediate-restart-request"], "action": "no-fire"}])
    require(any("response ids missing or duplicated" in failure for failure in nonstring_id["failures"]), nonstring_id["failures"])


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

    print("watch trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
