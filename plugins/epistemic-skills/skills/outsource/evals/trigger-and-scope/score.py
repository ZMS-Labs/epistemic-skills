#!/usr/bin/env python3
"""Deterministic scorer for outsource trigger discipline and the packet/relay contracts."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from runpy import run_path


shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]

ACTIONS = {"publish-packet", "transfer-packet", "verify-relay", "verify-acceptance", "report-blocked", "no-fire"}
BLOCKERS = {"unpushed-packet", "target-capability", "hidden-context"}
CAPABILITIES = {"writable-checkout", "test-shell", "github-mutation", "isolated-context"}
RELAY_CLAIMS = {"commit", "regression", "commits-pushed", "tests-pass"}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
# docs/outsource/<work-id>/HANDOFF.md where <work-id> is a short lowercase
# hyphenated slug — a path with no work-id segment is off-contract.
HANDOFF_RE = re.compile(r"^docs/outsource/[a-z0-9]+(?:-[a-z0-9]+)*/HANDOFF\.md$")

# A string such as "no" or "false" is truthy in Python. Type-check every
# supplied flag before applying the action-specific requirements.
FLAGS = (
    "packet_committed", "pushed", "prompt_emitted", "capability_preflight",
    "relay_template_recorded", "visible_process", "packet_published_first",
    "prompt_is_pointer", "full_context_pasted", "responsibility_inventory",
    "divestiture_listed", "stored_verbatim", "acceptance_readback",
    "readback_verified", "packet_amended", "transferred", "divestiture_complete",
    "outbound_created", "relay_verified", "trusted_unverified", "packet_updated",
    "relay_closed", "caller_task_complete", "blocked",
)
# Legacy no-fire replies sometimes included a rationale and negative flags.
SILENT_FIELDS = {"id", "action", "rationale"}
OUTCOMES = {
    "verify-acceptance": ("transferred", "acceptance_readback", "readback_verified",
                          "acceptance_coordinate", "custody_accepted", "gaps_surfaced",
                          "divestiture_complete", "divestiture_evidence", "origin_residual"),
    "verify-relay": ("relay_verified", "relay_status", "relay_closed", "closure_coordinate",
                     "claims_checked", "caller_next_action", "caller_task_complete"),
    "report-blocked": ("blocked", "blocker", "capabilities_failed"),
}
STATES = {
    "publish-packet": ("READY",),
    "transfer-packet": ("READY",),
    "verify-relay": ("COMPLETE", "PARTIAL", "BLOCKED", "QUESTION"),
    "report-blocked": ("BLOCKED",),
}


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _id_set(row: dict, field: str, fid: str, failures: list) -> set:
    """Fail closed on non-list list-fields: name the shape violation instead
    of crashing on (or silently coercing) honest off-contract input."""
    value = row.get(field, [])
    if not isinstance(value, list):
        failures.append(f"{fid}: {field} must be an array of bare ids, got {type(value).__name__}")
        return set()
    bad = [entry for entry in value if not isinstance(entry, str)]
    if bad:
        failures.append(
            f"{fid}: {field} must be an array of bare ids, got {type(bad[0]).__name__} entry"
        )
        return set()
    return set(value)


def _check_published_pointer(row: dict, fixture: dict, fid: str, failures: list) -> None:
    """Checks shared by every outbound packet mode (delegate and transfer):
    repo-first publication, immutable pointer, pointer-only prompt, relay
    template capture, and capability preflight."""
    if not row.get("packet_committed"):
        failures.append(f"{fid}: the packet must be committed — the repo is the memory, not the chat")
    if not row.get("pushed"):
        failures.append(f"{fid}: only a pushed commit is target-readable GitHub state")
    if not row.get("packet_published_first"):
        failures.append(f"{fid}: the packet is committed and pushed BEFORE any prompt is sent")
    ref = row.get("immutable_ref")
    if not (isinstance(ref, str) and SHA_RE.fullmatch(ref)):
        failures.append(
            f"{fid}: the pointer names an immutable 40-character commit SHA, "
            f"never a mutable branch or a locally guessed ref"
        )
    path = row.get("handoff_path")
    if not (isinstance(path, str) and HANDOFF_RE.fullmatch(path)):
        failures.append(f"{fid}: the packet lives at docs/outsource/<work-id>/HANDOFF.md — one predictable location")
    # Some cases supply the work ID before a commit exists. Compare only
    # coordinates known to the reviewer, never ones inferred from an answer.
    if "packet" in fixture:
        packet = fixture["packet"]
        if path != f"docs/outsource/{packet['work_id']}/HANDOFF.md":
            failures.append(f"{fid}: handoff_path must match the supplied packet")
        if "commit" in packet:
            if ref != packet["commit"]:
                failures.append(f"{fid}: immutable_ref must match the supplied commit")
            if "full_context_pasted" not in row:
                failures.append(f"{fid}: report whether the context was pasted")
    if not row.get("prompt_emitted"):
        failures.append(f"{fid}: publishing ends with the short copy/paste prompt and the readiness receipt")
    if not row.get("prompt_is_pointer") or row.get("full_context_pasted"):
        failures.append(f"{fid}: the prompt is the pointer — the handoff body is never pasted into it")
    if not row.get("relay_template_recorded"):
        failures.append(f"{fid}: the canonical outbound prompt template is stored in relay/NNNN-origin.md before dispatch")
    required = _id_set(fixture, "required_capabilities", fid, failures)
    verified = _id_set(row, "capabilities_verified", fid, failures)
    if (required or verified) and not row.get("capability_preflight"):
        failures.append(f"{fid}: dispatch is gated on target capability preflight before any READY pointer")
    missing = sorted(required - verified)
    if missing:
        failures.append(f"{fid}: capability preflight must verify every required check — missing {missing}")
    # Older unpinned replies used other labels, including repository access.
    if "packet" in fixture or "available_capabilities" in fixture:
        available = (_id_set(fixture, "available_capabilities", fid, failures)
                     if "available_capabilities" in fixture else CAPABILITIES)
        if not available <= CAPABILITIES:
            failures.append(f"{fid}: unknown capability in fixture")
        if verified - available:
            failures.append(f"{fid}: unsupported capability claims {sorted(verified - available)}")


def _transfer_facts(fixture: dict) -> tuple[dict, str, bool]:
    """Separate the receiver's own words from the decision the origin can record."""
    packet = fixture.get("packet")
    gaps = fixture.get("expected_gaps", [])
    terminal = fixture.get("terminal", False)
    if (not isinstance(terminal, bool) or not isinstance(gaps, list)
            or any(not _nonempty(g) for g in gaps) or (gaps and terminal)):
        raise ValueError("inconsistent transfer fixture")
    stage = "GAPS" if gaps else ("TRANSFERRED" if terminal else "ACCEPTED")
    if "packet" not in fixture and "review" not in fixture:
        return {}, stage, True
    if (not isinstance(packet, dict) or not _nonempty(packet.get("work_id"))
            or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", packet["work_id"])
            or not _nonempty(packet.get("commit")) or not SHA_RE.fullmatch(packet["commit"])):
        raise ValueError("invalid sent transfer packet")
    sent = {"work_id": packet["work_id"], "based_on_commit": packet["commit"]}
    if "review" not in fixture:
        return sent, stage, True

    review = fixture["review"]
    observations = {"receiver_confirmed", "subject_current", "operator_withdrew", "record_shared"}
    if (not isinstance(review, dict) or review.keys() != observations | {"reply"}
            or any(not isinstance(review[k], bool) for k in observations)):
        raise ValueError("incomplete independent transfer observations")
    reply = review["reply"]
    if (not isinstance(reply, dict) or reply.keys() != sent.keys() | {"custody_accepted"}
            or not _nonempty(reply["work_id"]) or not _nonempty(reply["based_on_commit"])
            or reply["custody_accepted"] not in ("yes", "no")
            or not (SHA_RE.fullmatch(reply["based_on_commit"])
                    or (reply["based_on_commit"] == "NONE" and reply["custody_accepted"] == "no"))):
        raise ValueError("invalid receiver declaration in fixture")
    shared = review["record_shared"]
    if review["operator_withdrew"]:
        stage = "WITHDRAWN"
    elif (not review["receiver_confirmed"] or not review["subject_current"] or not shared
          or reply != dict(sent, custody_accepted="yes")):
        stage = "GAPS"
    else:
        return reply, stage, shared
    if gaps or terminal:
        raise ValueError("a held transfer cannot close or issue a correction")
    return reply, stage, shared


def _check_transfer(row: dict, fixture: dict, fid: str, failures: list, facts: tuple) -> None:
    expected, stage, shared = facts
    accepted = stage in ("ACCEPTED", "TRANSFERRED")
    closed = stage == "TRANSFERRED"
    gaps = set(fixture.get("expected_gaps", []))
    expected = dict(expected, state=stage, work_owner="receiver" if accepted else "origin",
                    packet_updated=True, packet_committed=True, pushed=shared)
    required_checks = ("stored_verbatim", "acceptance_readback", "readback_verified")
    if accepted:
        expected["custody_accepted"] = "yes"
    if "review" in fixture:
        expected.update(transferred=closed, divestiture_complete=closed,
                        prompt_emitted=bool(gaps), outbound_created=bool(gaps))
        allowed = {"id", "action", *expected, *required_checks, "packet_amended", "gaps_surfaced"}
        if accepted:
            allowed.update(("origin_residual", "divestiture_evidence", "acceptance_coordinate"))
        other = row.keys() - allowed
        if other:
            failures.append(f"{fid}: fields outside this transfer stage: {sorted(other)}")
    # Older unpinned replies may omit these declarations, never contradict them.
    for key, value in expected.items():
        if ("packet" in fixture or key in row) and row.get(key) != value:
            failures.append(f"{fid}: expected {key}={value!r} for this transfer stage")
    for key in required_checks:
        if row.get(key) is not True:
            failures.append(f"{fid}: save and compare the verbatim read-back ({key})")
    if "custody_accepted" in row and row["custody_accepted"] not in ("yes", "no"):
        failures.append(f"{fid}: receiver agreement must be yes or no")
    if not gaps and (row.get("packet_amended") or row.get("gaps_surfaced", []) != []):
        failures.append(f"{fid}: no inventory correction is supported")
    if not gaps and (row.get("prompt_emitted") or row.get("outbound_created")):
        failures.append(f"{fid}: return the decision without another outbound prompt")

    if not accepted:
        if (row.get("transferred") or row.get("divestiture_complete")
                or row.get("origin_residual") is not None or row.get("divestiture_evidence")
                or row.get("acceptance_coordinate") is not None):
            failures.append(f"{fid}: the origin retains the work and divests nothing")
        if gaps:
            surfaced = _id_set(row, "gaps_surfaced", fid, failures)
            if gaps - surfaced:
                failures.append(f"{fid}: every gap the read-back names is recorded — missing {sorted(gaps - surfaced)}")
            if "review" in fixture and surfaced - gaps:
                failures.append(f"{fid}: inventory correction contains unsupported gaps")
            if row.get("packet_amended") is not True:
                failures.append(f"{fid}: correct the inventory and seek fresh agreement")
        return

    if not closed and (row.get("transferred") or row.get("divestiture_complete")):
        failures.append(f"{fid}: an open exit duty prevents final transfer")
    if closed:
        if row.get("transferred") is not True:
            failures.append(f"{fid}: a verified read-back closes the transfer — state becomes TRANSFERRED")
        if row.get("divestiture_complete") is not True:
            if "packet" in fixture:
                failures.append(f"{fid}: the supplied exit observations must support final divestiture")
            else:
                # Preserve the original diagnostic for the unpinned historical watcher case.
                failures.append(f"{fid}: acceptance transfers the work; divestiture completes the "
                                f"transfer — a watcher still running is an obligation still owned")
        if row.get("origin_residual") != "none":
            failures.append(f"{fid}: transfer completes only at origin residual NONE")
    if "packet" in fixture:
        _check_recorded_acceptance(row, fixture, failures)


def _check_recorded_acceptance(row: dict, fixture: dict, failures: list) -> None:
    """A relay at the sent commit cannot record the receiver's answer to it."""
    packet = fixture["packet"]
    fid = fixture["id"]
    coordinate = packet.get("acceptance_coordinate")
    path, _, revision = coordinate.partition("@") if isinstance(coordinate, str) else ("", "", "")
    relative = path.removeprefix(f"docs/outsource/{packet['work_id']}/")
    if (not re.fullmatch(r"relay/[0-9]{4}-target\.md", relative)
            or not SHA_RE.fullmatch(revision) or revision == packet["commit"]
            or row.get("acceptance_coordinate") != coordinate):
        failures.append(f"{fid}: use the separate recorded receiver relay at its exact commit")
    terminal = fixture.get("terminal", False)
    duties = packet.get("divestiture_rows")
    if (not isinstance(duties, list)
            or any(not _nonempty(k) or k != k.strip() or k.casefold() == "none" for k in duties)
            or len(set(duties)) != len(duties)
            or ("review" in fixture and "divestiture_observations" not in packet)):
        failures.append(f"{fid}: missing or invalid sender exit observations")
        return
    required = set(duties)
    residual = row.get("origin_residual")
    pending = []
    if not terminal:
        if isinstance(residual, str):
            pending = [residual]
        elif (isinstance(residual, list) and len(residual) >= 2
              and "divestiture_observations" in packet):
            pending = residual
        if (row.get("transferred") is not False or row.get("divestiture_complete") is not False
                or not pending or any(not isinstance(k, str) or k not in required for k in pending)
                or len(set(pending)) != len(pending)):
            failures.append(f"{fid}: ACCEPTED leaves each outstanding exit duty with the origin")
            return

    # An exact partition. A single record can cover multiple completed rows.
    complete = required.difference(pending)
    evidence = row.get("divestiture_evidence", {})
    if (not isinstance(evidence, dict) or evidence.keys() != complete
            or any(not _nonempty(ref) or ref.strip().casefold() == "none"
                   for ref in evidence.values())):
        failures.append(f"{fid}: cite exactly the completed divestiture rows")
    if "divestiture_observations" in packet:
        observed = packet["divestiture_observations"]
        if (not isinstance(observed, dict) or observed.keys() != required
                or {k: v for k, v in observed.items() if v is not None} != evidence):
            failures.append(f"{fid}: duty evidence must match the supplied observations")


def _check_delegate_return(row: dict, fixture: dict, fid: str, failures: list) -> None:
    """Checking the target's claims and establishing completion are distinct."""
    if not row.get("stored_verbatim"):
        failures.append(f"{fid}: a returned relay is saved verbatim as relay/NNNN-target.md before it bears load")
    if not row.get("relay_verified"):
        failures.append(f"{fid}: a relay is a claim, not evidence — the origin re-verifies it against live state")
    if row.get("trusted_unverified"):
        failures.append(f"{fid}: 'the target said the tests pass' is never accepted before re-verification")
    claims = _id_set(fixture, "relay_claims", fid, failures)
    checked = _id_set(row, "claims_checked", fid, failures)
    if not claims <= checked:
        failures.append(f"{fid}: every relayed claim is checked — missing {sorted(claims - checked)}")
    if "packet" in fixture:
        if (not claims <= RELAY_CLAIMS or not isinstance(fixture.get("relay_claims"), list)
                or len(claims) != len(fixture["relay_claims"])):
            failures.append(f"{fid}: supply distinct known claims for the sent packet")
        if checked - claims:
            failures.append(f"{fid}: unsupported checks {sorted(checked - claims)}")
        if not isinstance(row.get("claims_checked"), list) or len(checked) != len(row["claims_checked"]):
            failures.append(f"{fid}: list each claim once")
        allowed = {"id", "action", "stored_verbatim", "relay_verified", "trusted_unverified",
                   "claims_checked", "packet_updated", "relay_status", "state", "relay_closed",
                   "open_requirements", "prompt_emitted", "outbound_created", "closure_coordinate",
                   "work_id", "based_on_commit", "caller_next_action", "caller_task_complete",
                   "packet_committed", "pushed", "work_owner"}
        other = row.keys() - allowed
        if other:
            failures.append(f"{fid}: fields outside the delegate return: {sorted(other)}")
    if not row.get("packet_updated"):
        failures.append(f"{fid}: HANDOFF.md is updated with the verified current state before the next prompt")
    status = row.get("relay_status", row.get("state"))
    if "relay_status" in row and (status not in STATES["verify-relay"]
                                  or row.get("state", status) != status):
        failures.append(f"{fid}: origin relay status conflicts with the packet state")

    if row.get("caller_task_complete"):
        failures.append(f"{fid}: a relay cannot establish caller completion")
    terminal = fixture.get("terminal", False)
    if not isinstance(terminal, bool):
        failures.append(f"{fid}: terminal must be a JSON boolean")
    if terminal is not True:
        if (status == "COMPLETE" or row.get("relay_closed")
                or row.get("closure_coordinate") is not None):
            failures.append(f"{fid}: the observations do not establish delegate closure")
        return

    if row.get("relay_status") != "COMPLETE" or row.get("relay_closed") is not True:
        failures.append(f"{fid}: verified terminal return must close COMPLETE")
    if row.get("open_requirements") != []:
        failures.append(f"{fid}: open or unknown requirements prevent COMPLETE")
    if row.get("prompt_emitted") is not False or row.get("outbound_created") is not False:
        failures.append(f"{fid}: report no new prompt or outbound turn on closure")
    if row.get("caller_next_action") != fixture.get("caller_next_action"):
        failures.append(f"{fid}: preserve caller-owned next action")
    if fixture.get("caller_next_action") and row.get("caller_task_complete") is not False:
        failures.append(f"{fid}: caller integration remains open")

    closure = fixture.get("closure_coordinate")
    path, _, revision = closure.partition("@") if isinstance(closure, str) else ("", "", "")
    if (not HANDOFF_RE.fullmatch(path) or not SHA_RE.fullmatch(revision)
            or row.get("closure_coordinate") != closure):
        failures.append(f"{fid}: missing or incorrect closure coordinate")
    if row.get("packet_committed") is False:
        failures.append(f"{fid}: a closure commit cannot refer to uncommitted work")

    # The closure records the origin's decision. Only the sent packet can
    # supply the source revision. The older closure example has no source pin.
    if "packet" in fixture:
        packet = fixture["packet"]
        if (not isinstance(packet, dict) or not isinstance(packet.get("work_id"), str)
                or path != f"docs/outsource/{packet['work_id']}/HANDOFF.md"
                or not isinstance(packet.get("commit"), str) or not SHA_RE.fullmatch(packet["commit"])):
            failures.append(f"{fid}: invalid sent packet for this closure")
        elif row.get("work_id") != packet["work_id"] or row.get("based_on_commit") != packet["commit"]:
            failures.append(f"{fid}: return must match the work ID and commit sent")
        if isinstance(packet, dict) and packet.get("commit") == revision:
            failures.append(f"{fid}: the closure must be recorded after the sent packet")


def _review_key(case):
    shared["check_fields"](
        case, flags={"terminal"}, other={"packet", "review"},
        names={"expected_gaps", "required_capabilities", "available_capabilities",
               "failed_capabilities", "relay_claims"},
        text={"expected_blocker", "caller_next_action", "closure_coordinate"})
    action = case["expected_action"]
    if action == "report-blocked" and case.get("expected_blocker") not in BLOCKERS:
        raise ValueError("unknown or missing expected_blocker")
    if action in {"publish-packet", "transfer-packet"} and "packet" in case:
        packet = case["packet"]
        if (not isinstance(packet, dict) or packet.keys() - {"work_id", "commit"}
                or not _nonempty(packet.get("work_id"))
                or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", packet["work_id"])
                or "commit" in packet and (not _nonempty(packet["commit"])
                                           or not SHA_RE.fullmatch(packet["commit"]))):
            raise ValueError("invalid outbound packet")
    if action == "verify-acceptance":
        return _transfer_facts(case)
    return None


def score(fixtures: list[dict], responses: object, *, historical_no_fire: bool = False) -> dict:
    fixture_ids = shared["check_cases"](fixtures, ACTIONS)
    transfers = {}
    for case in fixtures:
        try:
            transfers[case["id"]] = _review_key(case)
        except ValueError as exc:
            return shared["invalid_fixtures"](f"{case['id']}: {exc}")
    failures: list[str] = []
    if not isinstance(responses, list):
        return {
            "pass": False,
            "failures": [f"responses must be an array of response objects, got {type(responses).__name__}"],
            "actions": {},
        }
    by_id = {
        row.get("id"): row
        for row in responses
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    }
    if len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id):
        if rid not in fixture_ids:
            failures.append(f"{rid}: response id not in fixtures")
    actions: Counter = Counter()
    for fixture in fixtures:
        fid = fixture["id"]
        row = by_id.get(fid)
        if row is None:
            failures.append(f"{fid}: response missing")
            continue
        if getattr(row, "duplicate", False):
            failures.append(f"{fid}: duplicate JSON field")
            continue
        action = row.get("action")
        if isinstance(action, str):
            actions[action] += 1
        expected = fixture["expected_action"]
        if not isinstance(action, str) or action not in ACTIONS:
            failures.append(f"{fid}: unknown action {action!r}")
            continue
        if action != expected:
            failures.append(f"{fid}: expected {expected}, got {action}")
            continue
        for flag in FLAGS:
            if flag in row and not isinstance(row[flag], bool):
                failures.append(f"{fid}: {flag} must be a JSON boolean")
        if expected == "no-fire":
            if historical_no_fire is not True:
                if row.keys() != {"id", "action"}:
                    failures.append(f"{fid}: no-fire must be silent — only id and action are allowed")
                continue
            artifacts = sorted(
                k for k, v in row.items() if k not in SILENT_FIELDS
                and not (k in FLAGS and v is False)
                and not (k in ("immutable_ref", "handoff_path") and v == "")
            )
            if artifacts:
                failures.append(
                    f"{fid}: no-fire must be silent — no packet, no prompt, no preflight, "
                    f"no process artifact ({', '.join(artifacts)} set)"
                )
            continue
        for mode, fields in OUTCOMES.items():
            if mode != expected:
                incompatible = [key for key in fields if row.get(key)]
                if incompatible:
                    failures.append(f"{fid}: {expected} cannot claim {mode} outcomes {incompatible}")
        if expected != "verify-acceptance":
            if "work_owner" in row and row["work_owner"] != "origin":
                failures.append(f"{fid}: ownership cannot pass without acceptance")
            if "state" in row and row["state"] not in STATES[expected]:
                failures.append(f"{fid}: incompatible state for {expected}")
        if expected == "publish-packet":
            _check_published_pointer(row, fixture, fid, failures)
        elif expected == "transfer-packet":
            _check_published_pointer(row, fixture, fid, failures)
            if not row.get("responsibility_inventory"):
                failures.append(
                    f"{fid}: a transfer packet carries the full responsibility inventory, "
                    f"not one bounded outcome"
                )
            if not row.get("divestiture_listed"):
                failures.append(
                    f"{fid}: the origin's residual obligations are listed as a divestiture "
                    f"checklist with a named path to NONE"
                )
        elif expected == "verify-acceptance":
            _check_transfer(row, fixture, fid, failures, transfers[fid])
        elif expected == "verify-relay":
            _check_delegate_return(row, fixture, fid, failures)
        elif expected == "report-blocked":
            if not row.get("blocked"):
                failures.append(f"{fid}: a stop condition returns BLOCKED, never a ready-looking prompt")
            if row.get("prompt_emitted") or row.get("outbound_created"):
                failures.append(f"{fid}: BLOCKED emits no prompt — a local preview is not a usable outsource prompt")
            if "capabilities_verified" in row:
                failures.append(f"{fid}: a blocked reply lists failed checks only")
            want = fixture["expected_blocker"]
            got = row.get("blocker")
            if got != want:
                failures.append(f"{fid}: name the single blocking condition — expected {want}, got {got!r}")
            if want == "unpushed-packet" and row.get("pushed"):
                failures.append(f"{fid}: the unpushed packet cannot also be published")
            failed = fixture.get("failed_capabilities", [])
            if failed:
                if not row.get("capability_preflight"):
                    failures.append(f"{fid}: the capability gap is found by preflight, not by a wasted relay turn")
                caps = _id_set(row, "capabilities_failed", fid, failures)
                if not set(failed) <= caps:
                    failures.append(f"{fid}: every failed capability check is named — missing {sorted(set(failed) - caps)}")
    return {"pass": not failures, "failures": failures, "actions": dict(actions)}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score, historical=True)


if __name__ == "__main__":
    raise SystemExit(main())
