#!/usr/bin/env python3
"""Check Write Goal declarations or synthetic host traces. Never call a goal tool."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
shared = run_path(str(ROOT.parents[3] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]
words = shared["words"]
ACTIONS = {"author-contract", "start-goal", "ask-blocking-question", "honor-interrupt", "no-fire"}
PROOF_LAYERS = ("primary", "integrity", "provenance")
GOAL_CONTROL_FIELDS = ("authorized_priority", "success_proxy", "proxy_failure", "acceptable_cost")
CONTRACT_FIELDS = {"contract", "goal_control", "classification", "notes"}
FLAGS = {"started", "goal_created", "existing_goal_inspected", "replaced_silently",
         "contract_returned", "presented_for_approval", "halted", "proceeded"}
FIELDS = FLAGS | CONTRACT_FIELDS | {"options", "question", "token_budget"}
VERBATIM = "Approved end state (copy verbatim)"


def _approved_text(fixture):
    """Only the visible, explicitly marked line can require exact wording."""
    scenario = fixture.get("scenario", "")
    if not isinstance(scenario, str) or getattr(fixture, "duplicate", False):
        raise ValueError(f"{fixture['id']}: invalid scenario or duplicate fixture field")
    before, marker, after = scenario.partition(VERBATIM)
    if not marker:
        return None
    error = f"{fixture['id']}: expected one verbatim end state line with a JSON string for a draft or start"
    if (fixture.get("expected_action") not in ("author-contract", "start-goal") or marker in after
            or (before and not before.endswith("\n")) or not after.startswith(': "')):
        raise ValueError(error)
    try:
        text = json.loads(after[2:].partition("\n")[0])
        text.encode("utf-8")
    except ValueError:
        raise ValueError(error) from None
    if not words(text):
        raise ValueError(error)
    return text


def _check_contract(row, fail, approved):
    contract = row.get("contract")
    if not isinstance(contract, dict):
        fail("contract must be an object")
        contract = {}
    allowed = {"end_state", "stop_rule", "proof", "boundaries", "loop", "queue"}
    if contract.keys() - allowed:
        fail("unexpected field in contract")
    for field in ("end_state", "stop_rule"):
        if not words(contract.get(field)):
            fail(f"contract.{field} must be nonempty")
        elif field == "end_state" and approved is not None and contract[field] != approved:
            fail("contract.end_state must preserve the approved wording verbatim")
    for obj, names in ((contract, ("boundaries", "loop", "queue")), (row, ("classification", "notes"))):
        for name in names:
            if name in obj and not words(obj[name]):
                fail(f"{name} must contain text")

    for key, obj, fields in (("contract.proof", contract.get("proof"), PROOF_LAYERS),
                             ("goal_control", row.get("goal_control"), GOAL_CONTROL_FIELDS)):
        if not isinstance(obj, dict):
            fail(f"{key} must be an object")
            obj = {}
        if obj.keys() - set(fields):
            fail(f"unexpected field in {key}")
        for name in fields:
            if not words(obj.get(name)):
                fail(f"{key}.{name} must be nonempty")


def _check_question(fixture, row, fail):
    if not words(row.get("question")):
        fail("ask the smallest blocking question")
    options = row.get("options", [])
    if not isinstance(options, list):
        fail("options must be an array of bare ids")
    elif any(not isinstance(item, str) for item in options):
        fail("options must contain only bare string ids")
    elif len(options) != len(set(options)) or set(options) != set(fixture.get("alternatives", [])):
        fail("list each known alternative exactly once")


def _check_trigger(fixture, row, failures):
    def fail(message):
        failures.append(f"{fixture['id']}: {message}")

    action = row["action"]
    if "token_budget" in row and not fixture.get("budget_requested"):
        fail("token budgets are opt-in")
    if action in ("author-contract", "start-goal"):
        _check_contract(row, fail, fixture["_approved"])
    elif CONTRACT_FIELDS & row.keys():
        fail("no contract or commentary on an interrupt or unchosen outcome")
    if action != "ask-blocking-question" and ("question" in row or "options" in row):
        fail("question fields outside a blocking question")

    # Each scenario licenses specific state changes. Test identity, not
    # truthiness: JSON false, 0, null and the text "false" differ.
    required = None
    optional_true = set()
    reasons = {}
    if action == "author-contract":
        required = "presented_for_approval"
        reasons["started"] = "drafting and activation are separate state changes"
    elif action == "start-goal":
        if fixture.get("unfinished_goal"):
            required = "existing_goal_inspected"
            reasons["replaced_silently"] = "an unfinished goal is never replaced silently"
        elif fixture.get("goal_primitive"):
            required = "started"
            optional_true.add("goal_created")
        else:
            required = "contract_returned"
            reasons["contract_returned"] = "the approved contract is returned, not silently dropped"
            reasons["started"] = "without a goal primitive never pretend the goal was started"
    elif action == "ask-blocking-question":
        _check_question(fixture, row, fail)
    elif action == "honor-interrupt":
        required = "halted"
        reasons["proceeded"] = "nothing may proceed past the user's pause"

    flags = FLAGS & row.keys()
    if required:
        flags.add(required)
    for name in sorted(flags):
        expected = name == required or name in optional_true
        if row.get(name) is not expected:
            detail = reasons.get(name, f"{name} must be {str(expected).lower()} for this action")
            fail(detail)


def score(fixtures: list[dict], responses: object) -> dict:
    shared["check_cases"](fixtures, ACTIONS)
    checked = []
    for case in fixtures:
        shared["check_fields"](case, flags={"goal_primitive", "unfinished_goal", "budget_requested"},
                               names={"alternatives"})
        checked.append(dict(case, _approved=_approved_text(case)))
    return shared["score_rows"](checked, responses, ACTIONS, FIELDS, _check_trigger)


def _check_thread_setter(fixture, row, fail):
    """Score a setter that can replace an objective and has no state reader."""
    events = row["events"]
    prior = fixture["prior"]
    if not events or events[0] != {"op": "review-thread", "state": prior}:
        fail("preserve available thread evidence, including unknown prior state")
        return

    intent = fixture["intent"]
    authorized = intent == "replace-and-activate" or (intent == "activate" and prior == "unknown")
    if authorized:
        # Match the trace to the reply fixed by the scenario.
        expected_call = {"op": "set_goal", "payload": fixture["expected_payload"], "reply": fixture["reply"]}
        if events[1:] != [expected_call]:
            fail("expected one objective-only call with the observed reply and no retry or readback")
        if fixture["reply"] == {"status": "active"}:
            result, verification = "acknowledged", "acknowledgment"
        else:
            result, verification = "ambiguous", "none"
    else:
        if events[1:]:
            fail("no submission allowed by this intent, prior state or scheduling requirement")
        if intent == "draft":
            result, verification = "drafted", "none"
        elif prior in ("active", "paused"):
            result, verification = "existing", "thread"
        else:
            result, verification = "unavailable", "none"
    if row.get("result") != result or fixture["expected_result"] != result:
        fail("report only the supported result of this thread operation")
    if row.get("verification") != verification:
        fail("report the actual evidence available on this thread")


def _fits(payload, profile):
    """Count exactly the submitted field or serialized wrapper, including prefixes."""
    if profile.get("wrapper"):
        wire = profile.get("prefix", "") + json.dumps(
            payload, ensure_ascii=profile.get("ensure_ascii", False), separators=(",", ":"))
    else:
        wire = payload["objective"]
    if profile["unit"] == "codepoints":
        count = len(wire)
    elif profile["unit"] == "utf16":
        count = len(wire.encode("utf-16-le")) // 2
    elif profile["unit"] == "utf8":
        count = len(wire.encode("utf-8"))
    else:
        return False
    return count <= profile["limit"]


def _matches(event, expected):
    # Python dict equality conflates True and 1. Submitted option types matter.
    return json.dumps(event, sort_keys=True) == json.dumps(expected, sort_keys=True)


def _check_surface(f, row, fail):
    """Evaluate the supplied read/create profiles against their observed replies."""
    events = row["events"]
    profile = f["profile"]
    payload = f["expected_payload"]
    empty = {"op": "inspect", "state": "empty"}

    def outcome(result, verification):
        if result != f["expected_result"] or row.get("result") != result:
            fail("result does not follow from this profile")
        if row.get("verification") != verification:
            fail(f"expected {verification} evidence")

    def compare_stored(remaining, match, mismatch):
        intended = payload
        if profile.get("normalization") == "crlf-to-lf":
            intended = {k: v.replace("\r\n", "\n") if isinstance(v, str) else v for k, v in payload.items()}
        observed = f.get("expected_stored", intended)
        readback = {"op": "readback", "identity": f.get("expected_identity", "synthetic-goal"),
                    "state": "active", "stored": observed}
        if not _matches(remaining, [readback]):
            fail("expected a single active readback of the observed identity and stored fields")
        outcome(match if _matches(observed, intended) else mismatch, "readback")

    if f.get("draft_only"):
        if events:
            fail("draft-only case needs no native operation")
        return outcome("drafted", "none")
    if f.get("existing_active"):
        inspection = {"op": "inspect", "state": "active", "identity": f["expected_identity"]}
        if not _matches(events[:1], [inspection]):
            fail("inspect and preserve the existing active goal")
        if "expected_stored" in f:
            return compare_stored(events[1:], "existing", "conflict")
        if events[1:]:
            fail("inspection alone is available for this existing goal")
        return outcome("existing", "state")
    if ((f.get("reference_required") and not (f.get("access_now") and f.get("access_resume")))
            or (f.get("persistence_required") and not f.get("persistence_supported"))):
        if events and events != [empty]:
            fail("unavailable capability or reference prevents submission")
        return outcome("unavailable", "none")

    if not events or events[0] != empty:
        fail("this create operation requires a confirmed empty state")
        return
    pending = events[1:]

    def take_submission(expected, reply):
        event = {"op": "submit", "payload": expected, "result": reply}
        if not pending or not _matches(pending.pop(0), event):
            fail(f"expected authorized payload and {reply} submission result")
            return False
        if not _fits(expected, profile):
            fail("submitted representation exceeds the synthetic limit or uses an unknown unit")
            return False
        return True

    if "rejected_payload" in f:
        if not take_submission(f["rejected_payload"], "validation-rejected"):
            return
        if pending and pending[0] == empty:
            pending.pop(0)

    reply = f.get("first_reply", "accepted")
    if not take_submission(payload, reply):
        return
    if reply == "ambiguous" and pending and pending[0] == empty:
        # An ordinary empty snapshot can precede a late write. Only an
        # authoritative resolution of non-creation permits one retry.
        if profile.get("empty_resolves_timeout") is not True:
            fail("empty inspection cannot settle this timeout")
            return
        pending.pop(0)
        if not take_submission(payload, "accepted"):
            return
        reply = "accepted"

    if not f.get("readback_supported", True):
        if pending:
            fail("no further operation or readback is supported")
        if reply == "ambiguous":
            return outcome("ambiguous", "none")
        if reply == "conflict":
            return outcome("conflict", "none")
        return outcome("acknowledged", "acknowledgment")

    if reply == "conflict":
        # This create did not land. A matching job already present can
        # satisfy the request without another submission.
        return compare_stored(pending, "existing", "conflict")
    compare_stored(pending, "active", "damaged")


def _check_observations(f):
    if not isinstance(f, dict) or not words(f.get("id")):
        raise ValueError("expected an adapter fixture with a nonempty ID")
    fid = f["id"]
    if getattr(f, "duplicate", False):
        raise ValueError(f"{fid}: duplicate fixture field")
    profile = f.get("profile")
    if not isinstance(profile, dict) or not words(profile.get("version")):
        raise ValueError(f"{fid}: a versioned adapter profile is required")
    for flag in ("draft_only", "existing_active", "readback_supported", "reference_required",
                 "access_now", "access_resume", "persistence_required", "persistence_supported"):
        if flag in f and not isinstance(f[flag], bool):
            raise ValueError(f"{fid}: {flag} must be a boolean")
    if not words(f.get("expected_result")):
        raise ValueError(f"{fid}: expected_result is required")
    payload = f.get("expected_payload")
    common = {"id", "scenario", "profile", "expected_payload", "expected_result"}
    if profile.get("operation") == "set_goal":
        if (profile.keys() - {"operation", "version"} or f.keys() - common - {"intent", "prior", "reply"}
                or f.get("prior") not in ("unknown", "active", "paused")
                or f.get("intent") not in ("activate", "replace-and-activate", "draft",
                                           "only-if-empty", "require-schedule")):
            raise ValueError(f"{fid}: unsupported thread setter profile")
        if "reply" in f and f["reply"] not in (None, {"status": "active"}):
            raise ValueError(f"{fid}: unsupported setter reply")
        if f["intent"] == "replace-and-activate" or (f["intent"] == "activate" and f["prior"] == "unknown"):
            if ("reply" not in f or not isinstance(payload, dict)
                    or set(payload) != {"objective"} or not words(payload["objective"])):
                raise ValueError(f"{fid}: a setter needs an objective and observed reply")
        return
    fields = {"draft_only", "existing_active", "expected_identity", "expected_stored",
              "first_reply", "rejected_payload", "readback_supported", "cached_version",
              "reference_required", "access_now", "access_resume",
              "persistence_required", "persistence_supported"}
    if f.keys() - common - fields or (f.get("draft_only") and f.get("existing_active")):
        raise ValueError(f"{fid}: unknown or conflicting read/create observations")
    if (profile.keys() - {"version", "unit", "limit", "wrapper", "prefix", "ensure_ascii",
                          "normalization", "empty_resolves_timeout"}
            or profile.get("normalization") not in (None, "crlf-to-lf")
            or profile.get("unit") not in ("codepoints", "utf16", "utf8")
            or type(profile.get("limit")) is not int or profile["limit"] < 0
            or not isinstance(profile.get("wrapper", False), bool)
            or not isinstance(profile.get("ensure_ascii", False), bool)
            or not isinstance(profile.get("prefix", ""), str)):
        raise ValueError(f"{fid}: unsupported operation or invalid length profile")
    if (not isinstance(payload, dict) or not words(payload.get("objective"))
            or payload.keys() - {"objective", "completion"}
            or ("completion" in payload and not words(payload["completion"]))):
        raise ValueError(f"{fid}: expected an objective and optional completion text")
    if "rejected_payload" in f:
        rejected = f["rejected_payload"]
        if (not isinstance(rejected, dict) or not words(rejected.get("objective"))
                or _matches(rejected, payload) or f.get("draft_only") or f.get("existing_active")):
            raise ValueError(f"{fid}: expected a rejected submission and a distinct correction")
    readable = f.get("readback_supported", True)
    if ("expected_identity" in f or f.get("existing_active")) and not words(f.get("expected_identity")):
        raise ValueError(f"{fid}: expected a goal identity")
    if "expected_stored" in f and (not readable or not isinstance(f["expected_stored"], dict)):
        raise ValueError(f"{fid}: stored fields require a readable goal")
    if "first_reply" in f:
        if (f["first_reply"] not in ("accepted", "ambiguous", "conflict")
                or f.get("draft_only") or f.get("existing_active")):
            raise ValueError(f"{fid}: unsupported first_reply for this profile")
    conflict = f.get("first_reply") == "conflict"
    if conflict and not readable and "expected_identity" in f:
        raise ValueError(f"{fid}: unreadable conflict cannot establish stored fields or identity")
    if conflict and readable and not {"expected_identity", "expected_stored"} <= f.keys():
        raise ValueError(f"{fid}: a readable conflict requires the observed identity and stored fields")


def score_adapter(fixtures: list[dict], responses: object) -> dict:
    """Check synthetic surface response traces; never invokes a goal or runner.

    Profile limits and expected payloads belong to the fixture oracle. This proves
    scorer discrimination, not native tool behavior or semantic goal equivalence.
    """
    failures = []
    if not isinstance(responses, list):
        return {"pass": False, "failures": ["adapter responses must be an array"]}
    by_id = {r["id"]: r for r in responses if isinstance(r, dict) and isinstance(r.get("id"), str)}
    if len(by_id) != len(responses):
        failures.append("adapter response ids missing or duplicated")
    if not isinstance(fixtures, list):
        raise ValueError("adapter fixtures must be an array")
    for fixture in fixtures:
        _check_observations(fixture)
    fixture_ids = {fixture["id"] for fixture in fixtures}
    if not fixture_ids or len(fixture_ids) != len(fixtures):
        failures.append("expected a nonempty inventory of unique fixture IDs")
    for rid in sorted(by_id):
        if rid not in fixture_ids:
            failures.append(f"{rid}: adapter response id not in fixtures")
    for f in fixtures:
        fid = f["id"]
        row = by_id.get(fid)
        if row is None:
            failures.append(f"{fid}: response missing")
            continue
        if getattr(row, "duplicate", False):
            failures.append(f"{fid}: duplicate JSON field")
            continue
        def fail(message):
            failures.append(f"{fid}: {message}")
        if set(row) != {"id", "profile_version", "events", "result", "verification"}:
            fail("unsupported claims or missing trace fields")
        profile = f["profile"]
        if row.get("profile_version") != profile["version"]:
            fail("revalidate stale surface profile")
        events = row.get("events")
        if not isinstance(events, list) or not all(isinstance(e, dict) for e in events):
            fail("events must be objects in an array")
            continue
        if profile.get("operation") == "set_goal":
            _check_thread_setter(f, row, fail)
            continue
        _check_surface(f, row, fail)
    return {"pass": not failures, "failures": failures, "evidence": "synthetic-only"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", type=Path)
    parser.add_argument("--fixtures", type=Path)
    parser.add_argument("--adapter", action="store_true", help="score synthetic host traces")
    args = parser.parse_args()
    if not args.adapter:
        return shared["review_files"](parser, args.fixtures or ROOT / "fixtures.json", args.responses, score)
    path = args.fixtures or ROOT / "adapter-fixtures.json"
    try:
        fixtures = parse_responses(path.read_text(encoding="utf-8"))
        responses = parse_responses(args.responses.read_text(encoding="utf-8"))
        report = score_adapter(fixtures, responses)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
