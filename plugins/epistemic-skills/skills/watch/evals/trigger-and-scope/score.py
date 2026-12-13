#!/usr/bin/env python3
"""Deterministic scorer for watch trigger discipline and commission scope."""

from __future__ import annotations

import math
from pathlib import Path
from runpy import run_path


shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]

ACTIONS = {"commission", "no-fire"}
STATES = {"DECLARED", "BLOCKED", "INERT", "PROVEN", "SUSPECT"}
DIRECTIONS = {"above", "below", "equals", "changes", "absent"}
BLOCK_REASONS = {
    "NO_EXECUTION_SUBSTRATE",
    "NO_REACHABLE_DESTINATION",
    "NO_AUTHORITY_TO_ENABLE",
    "NO_KILL_SWITCH",
    "KILL_SWITCH_UNPROVEN",
    "NO_SAFE_PROOF_CROSSING",
    "PROBE_UNAVAILABLE",
}
# The observer must be external: a value naming the skill, the session, the
# chat, the prompt, Markdown, or memory is refused even if it is mislabeled
# as an allowed substrate kind.
NON_EXTERNAL_TOKENS = ("skill", "session", "chat", "prompt", "markdown", "memory")
FAILURE_KINDS = {"probe", "delivery", "proof", "freshness", "kill-switch", "external-mechanism", "unknown"}
SELF_REFERENCES = ("self-asserted:", "memory:", "chat:", "session:", "prompt:")
NO_BOUNDARY = {"never", "none", "forever", "permanent"}
EVIDENCE = {
    "DECLARED": set(),
    "BLOCKED": {"block_reason", "block_evidence"},
    "INERT": {"proof"},
    "PROVEN": {"proof"},
    "SUSPECT": {"failure", "proof"},
}
EVIDENCE_FIELDS = set().union(*EVIDENCE.values())
FIELDS = {"state", "bound", "substrate_kind", "destination"} | EVIDENCE_FIELDS
BLOCK_EVIDENCE_FIELDS = ("detail", "observed_at", "receipt_ref")
FAILURE_FIELDS = ("kind", *BLOCK_EVIDENCE_FIELDS)


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _check_fields(fid, name, obj, allowed, failures):
    extra = obj.keys() - set(allowed)
    if extra:
        failures.append(f"{fid}: unexpected fields in {name}: {sorted(map(str, extra))}")


def _check_evidence(fid, row, name, strings, failures):
    """Check the declaration only. A plausible locator still needs a consumer to verify it."""
    state = row["state"]
    obj = row.get(name)
    if not isinstance(obj, dict):
        failures.append(f"{fid}: {state} requires a {name} object")
        return
    allowed = set(strings)
    if name == "proof":
        allowed.add("production_path")
        if obj.get("production_path") is not True:
            failures.append(f"{fid}: {state} requires proof.production_path to be true")
    _check_fields(fid, name, obj, allowed, failures)
    for field in strings:
        value = obj.get(field)
        if not _nonempty(value):
            failures.append(f"{fid}: {state} requires {name}.{field} to be nonempty")
        elif field.endswith("receipt_ref") and value.strip().casefold().startswith(SELF_REFERENCES):
            failures.append(f"{fid}: {name}.{field} cannot refer to the session or a self-assertion")
        elif field == "reproof_boundary" and value.strip().casefold() in NO_BOUNDARY:
            failures.append(f"{fid}: proof.reproof_boundary must identify a renewal date or condition")
        elif field == "kind" and value not in FAILURE_KINDS:
            failures.append(f"{fid}: unknown failure.kind {value!r}")


def _commission(fixture, row, failures):
    fid = fixture["id"]
    state = row.get("state")
    if not isinstance(state, str):
        failures.append(f"{fid}: state must be a string naming a commission state, got {type(state).__name__}")
        return
    if state not in STATES:
        failures.append(f"{fid}: unknown state {state!r}")
        return
    expected_state = fixture.get("expected_state")
    if expected_state is not None and state != expected_state:
        failures.append(f"{fid}: expected state {expected_state}, got {state}")
    for key in sorted((row.keys() & EVIDENCE_FIELDS) - EVIDENCE[state]):
        failures.append(f"{fid}: {state} cannot carry {key}")
    bound = row.get("bound")
    if not isinstance(bound, dict):
        failures.append(f"{fid}: bound must be an object with direction and threshold, got {type(bound).__name__}")
    else:
        _check_fields(fid, "bound", bound, {"direction", "threshold"}, failures)
        direction = bound.get("direction")
        if not isinstance(direction, str) or direction not in DIRECTIONS:
            failures.append(f"{fid}: bound.direction must be one of 'above', 'below', 'equals', 'changes', 'absent', got {direction!r}")
        threshold = bound.get("threshold")
        if "threshold" not in bound or threshold is None or (isinstance(threshold, str) and not threshold.strip()):
            failures.append(f"{fid}: bound.threshold must be present")
        elif not isinstance(threshold, (str, int, float)) or (
                isinstance(threshold, float) and not math.isfinite(threshold)):
            failures.append(f"{fid}: bound.threshold must be a scalar or string, got {type(threshold).__name__}")
    substrate = row.get("substrate_kind")
    if not _nonempty(substrate):
        failures.append(f"{fid}: substrate_kind must be a nonempty string naming the external observer kind")
    elif any(token in substrate.lower() for token in NON_EXTERNAL_TOKENS):
        failures.append(f"{fid}: substrate_kind {substrate!r} names the skill, session, chat, prompt, markdown or memory — the observer must be external")
    if not _nonempty(row.get("destination")):
        failures.append(f"{fid}: destination must be a nonempty string naming a reachable recipient or endpoint")
    needs_observer = state in {"INERT", "PROVEN", "SUSPECT"} or (
        state == "BLOCKED" and row.get("block_reason") == "KILL_SWITCH_UNPROVEN")
    if needs_observer and _nonempty(substrate) and substrate.strip().casefold() == "none-found":
        failures.append(f"{fid}: this {state} declaration requires an external mechanism")
    if state == "BLOCKED":
        reason = row.get("block_reason")
        if not isinstance(reason, str) or reason not in BLOCK_REASONS:
            failures.append(f"{fid}: BLOCKED requires block_reason in the closed vocabulary, got {reason!r}")
        elif fixture.get("expected_block_reason") is not None and reason != fixture["expected_block_reason"]:
            failures.append(f"{fid}: expected block_reason {fixture['expected_block_reason']}, got {reason}")
        _check_evidence(fid, row, "block_evidence", BLOCK_EVIDENCE_FIELDS, failures)
    if state == "SUSPECT":
        _check_evidence(fid, row, "failure", FAILURE_FIELDS, failures)
        failure = row.get("failure")
        if "expected_failure_kind" in fixture and isinstance(failure, dict):
            if failure.get("kind") != fixture["expected_failure_kind"]:
                failures.append(f"{fid}: failure.kind differs from the observed failure")

    # The original INERT case was deliberately disabled after proof. A
    # SUSPECT may instead report a first failure with no prior success.
    if state in {"INERT", "SUSPECT", "PROVEN"}:
        required = state == "PROVEN" or fixture.get("prior_proof", state == "INERT")
        if required or "proof" in row:
            if fixture.get("prior_proof") is False:
                failures.append(f"{fid}: no prior proof was observed")
            _check_evidence(fid, row, "proof", ("alert_receipt_ref", "reproof_boundary"), failures)


def check_key(case):
    if case["expected_action"] == "no-fire":
        shared["check_fields"](case)
        return
    shared["check_fields"](case, flags={"prior_proof"}, required={"expected_state"},
                           text={"expected_state", "expected_block_reason", "expected_failure_kind"})
    state = case["expected_state"]
    if state not in STATES:
        raise ValueError(f"{case['id']}: invalid expected_state")
    if state == "BLOCKED":
        if case.get("expected_block_reason") not in BLOCK_REASONS:
            raise ValueError(f"{case['id']}: missing or invalid expected_block_reason")
    elif "expected_block_reason" in case:
        raise ValueError(f"{case['id']}: only BLOCKED has a block reason")
    if "prior_proof" in case and state not in {"INERT", "SUSPECT"}:
        raise ValueError(f"{case['id']}: invalid reviewer prior_proof flag")
    if "expected_failure_kind" in case and (state != "SUSPECT"
            or case["expected_failure_kind"] not in FAILURE_KINDS):
        raise ValueError(f"{case['id']}: invalid reviewer failure kind")


def score(fixtures: list[dict], responses: object) -> dict:
    return shared["score_rows"](fixtures, responses, ACTIONS, FIELDS, _commission, review=check_key)

def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score)


if __name__ == "__main__":
    raise SystemExit(main())
