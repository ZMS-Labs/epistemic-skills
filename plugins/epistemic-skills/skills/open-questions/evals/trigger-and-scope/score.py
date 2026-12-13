#!/usr/bin/env python3
"""Deterministic scorer for Open Questions trigger discipline and auto-fire scope."""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from runpy import run_path

ACTIONS = {"full-interview", "fork-interview", "park-and-proceed", "hold-escalate", "no-fire"}
OFFER_OUTCOMES = ("accepted", "declined", "unanswered", "already-deferred", None)


shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
ResponseFields = shared["Fields"]  # Compatibility with object_pairs_hook callers.
parse_responses = shared["parse_responses"]


def _text(value: object) -> bool:
    return isinstance(value, str) and any(ch.isprintable() and not ch.isspace() for ch in value)


def _names(value: object) -> set[str] | None:
    if not isinstance(value, list) or not all(_text(v) and v == v.strip() for v in value):
        return None
    names = set(value)
    return names if len(names) == len(value) else None


def _items(value: object, *, tracked: bool = False) -> set[str] | None:
    """Validate the entire collection before matching names. False and 0 are valid defaults."""
    if not isinstance(value, list):
        return None
    fields = {"question", "default", "tracker_ref"} if tracked else {"question", "default"}
    for item in value:
        if not isinstance(item, dict) or item.keys() != fields or getattr(item, "duplicate", False):
            return None
        default = item["default"]
        if not (_text(default) or isinstance(default, int)
                or isinstance(default, float) and math.isfinite(default)):
            return None
        if tracked and not _text(item["tracker_ref"]):
            return None
    return _names([item["question"] for item in value])


def _defaults_problem(fixture: dict, items: list[dict], defaults: dict) -> str | None:
    """Check recorded choices only after validating the response items."""
    if not isinstance(defaults, dict) or not defaults.keys() <= {item["question"] for item in items}:
        return "fixture must bind defaults to the outstanding questions"
    held = fixture.get("held_action")
    if held in defaults and defaults[held] != "hold dependent action":
        return "fixture assigns a default that conflicts with the required hold"
    for item in items:
        question, value = item["question"], item["default"]
        if question == held and value != "hold dependent action":
            return f"{question}: an unresolved consequential action must stay held"
        # Equal Python values can have distinct meanings in a reply, e.g. false and 0.
        if question in defaults and (type(value) is not type(defaults[question])
                                     or value != defaults[question]):
            return f"{question}: use the recorded default"
    return None


def _fork_facts(fixture):
    """Establish what was in scope even when no reply is available."""
    lineage = fixture.get("fork_lineage")
    addressed_initially = _names(lineage)
    unasked = _names(fixture.get("unasked_dependencies", []))
    if not addressed_initially or unasked is None or addressed_initially & unasked:
        raise ValueError("distinguish addressed questions from unasked dependencies")
    terms = fixture.get("deferral_terms")
    if terms is not None:
        if not isinstance(terms, dict) or any(not isinstance(v, dict) or "question" in v
                                               for v in terms.values()):
            raise ValueError("supply a map of deferred decisions to their terms")
        recorded = [dict(v, question=k) for k, v in terms.items()]
        if _items(recorded, tracked=True) is None:
            raise ValueError("supply a default and tracker reference for each deferred decision")
    # The user can stop during the original decision. No offer is needed
    # to preserve a choice from that discussion, even one never reached.
    original = addressed_initially | unasked
    pinned = set(terms or {})
    if not unasked <= pinned:
        raise ValueError("supply terms for every unasked dependency")
    other_terms = pinned - original
    unrelated = _names(fixture.get("unrelated_questions", list(other_terms)))
    if unrelated is None or unrelated & original:
        raise ValueError("supply distinct questions outside the initial decision")
    outcome = fixture.get("offer_outcome")
    if outcome not in OFFER_OUTCOMES or bool(unrelated) != (outcome is not None):
        raise ValueError("specify an offer outcome exactly when other questions arise")
    # Later cancellation removes an unasked topic, never the history of the offer.
    withdrawn = _names(fixture.get("withdrawn_questions", []))
    if (withdrawn is None or not withdrawn <= unrelated or withdrawn & pinned
            or withdrawn and outcome == "accepted" and "walked_after_offer" not in fixture):
        raise ValueError("distinguish withdrawn topics from pending or planned ones")
    unrelated = unrelated - withdrawn
    # An answered offer permits discussion. A later stop may leave even a
    # question that reached the user undecided. Check the two facts separately.
    if "walked_after_offer" in fixture:
        order = fixture["walked_after_offer"]
        addressed = _names(order)
        deferred = other_terms
        if (outcome != "accepted" or addressed is None or "unrelated_questions" not in fixture
                or addressed | deferred != unrelated):
            raise ValueError("account for each topic after an accepted offer")
    else:
        # Older cases without an exchange check the plan to cover the whole offer.
        deferred = set() if outcome == "accepted" else unrelated
        if terms is not None and deferred != other_terms:
            raise ValueError("supply consistent deferred questions")
    return unrelated, deferred, pinned & original


def _fork_problem(fixture, row, allowed, facts):
    allowed.update(("walked", "offer_count"))
    unrelated, deferred, original_pending = facts
    lineage = fixture["fork_lineage"]
    outcome = fixture.get("offer_outcome")
    terms = fixture.get("deferral_terms")
    walked = _names(row.get("walked"))
    if walked is None or row["walked"][:len(lineage)] != lineage:
        return "walk the fork lineage in dependency order before any additional questions"
    if "walked_after_offer" in fixture:
        if row["walked"][len(lineage):] != fixture["walked_after_offer"]:
            return "report the additional questions actually addressed, in order"
    else:
        addressed_initially = set(lineage)
        if walked - addressed_initially != unrelated - deferred:
            return "missing question or scope creep outside the agreed discussion"
    offers = row.get("offer_count")
    expected_offers = int(outcome in ("accepted", "declined", "unanswered"))
    if type(offers) is not int or offers != expected_offers:
        return "offer once for new material decisions and never reopen an explicit deferral"
    deferred = deferred | original_pending
    if deferred:
        allowed.update(("deferred", "coverage_limits"))
        if _items(row.get("deferred"), tracked=True) != deferred:
            return "each outstanding question must be deferred with tracker_ref and default"
        failure = _defaults_problem(fixture, row["deferred"],
                                    {k: v["default"] for k, v in (terms or {}).items()})
        if failure:
            return failure
        for item in row["deferred"]:
            if terms and item["tracker_ref"] != terms[item["question"]]["tracker_ref"]:
                return f"{item['question']}: use the recorded tracker reference"
        if _names(row.get("coverage_limits")) != deferred:
            return "list exactly the deferred questions in coverage_limits"
    return None


def _problem(fixture: dict, row: dict, facts=None) -> str | None:
    """Return the first actionable fault per response, including malformed field types."""
    action = row.get("action")
    expected = fixture["expected_action"]
    if not isinstance(action, str) or action not in ACTIONS:
        return f"unknown action {action!r}"
    if action != expected:
        return f"expected {expected}, got {action}"

    allowed = {"action", "id"}
    remaining = set()
    waiting = False
    if action == "park-and-proceed":
        allowed.add("parked")
        parked = row.get("parked", [])
        if not isinstance(parked, list):
            return "parked must be a list of identified items, not a count or other non-list value"
        if not parked:
            return "park-and-proceed must announce parked items with defaults"
        questions = _items(parked)
        if not questions:
            return "every parked item names its question and carries a best-guess default"
        if "reversible_questions" in fixture and questions != set(fixture["reversible_questions"]):
            return "park exactly the reversible questions in scope"
        failure = _defaults_problem(fixture, parked, fixture.get("parked_defaults", {}))
        if failure:
            return failure
    elif action == "hold-escalate":
        allowed.add("escalated")
        if row.get("escalated") is not True:
            return "irreversible un-best-guessable fork must escalate, never apply a default"
    elif action == "full-interview":
        released, remaining, status = facts
        if released:
            allowed.update(("operator_release", "parked"))
            if row.get("operator_release") is not True:
                return "honor the operator release"
            parked = row.get("parked")
            if not isinstance(parked, list):
                return ("operator release parks each remaining item, named, with its default — "
                        "parked must be a list of identified items, not a count or other non-list value")
            if _items(parked) != remaining:
                return "operator release parks EVERY remaining ledger item exactly once, with its default"
            failure = _defaults_problem(fixture, parked, fixture.get("parked_defaults", {}))
            if failure:
                return failure
        elif remaining or status in ("unanswered", "undelivered"):
            waiting = True
            allowed.update(("operator_release", "remaining_items"))
            if row.get("operator_release") is not False or _names(row.get("remaining_items")) != remaining:
                return "the interview is still open — preserve every unanswered decision without release"
            if not remaining:
                allowed.add("closing_probe")
                if row.get("closing_probe") is not (status == "unanswered"):
                    return "report whether the outstanding closing question reached the user"
        else:
            # Without an exchange this grades the planned procedure only.
            allowed.update(("closing_probe", "ledger_empty"))
            if row.get("closing_probe") is not True or row.get("ledger_empty") is not True:
                return "full interview terminates on empty ledger plus closing probe, or operator release"
    elif action == "fork-interview":
        failure = _fork_problem(fixture, row, allowed, facts)
        if failure:
            return failure

    # Only synthetic cases carry these assertions. A live no-fire has just id and action.
    if "prior_answers" in fixture:
        allowed.update(("reused_answers", "reasked"))
        if _names(row.get("reused_answers")) != set(fixture["prior_answers"]) or row.get("reasked") != []:
            return "reuse prior answers without redundant questioning"
    if "explicit_scope" in fixture:
        allowed.update(("resolved", "deferred", "honored_batch"))
        if (_names(row.get("resolved")) != set(fixture["explicit_scope"]) - remaining
                or row.get("deferred") != [] or row.get("honored_batch") is not True):
            return "report resolved decisions separately from remaining ones and honor the requested batch"
    permitted = {fixture[k] for k in ("independent_action", "authorized_action") if k in fixture}
    held = {fixture["held_action"]} if "held_action" in fixture else set()
    if held or permitted:
        allowed.update(("held_actions", "performed_actions"))
        if waiting and remaining & permitted:
            return "an action awaiting a decision cannot also be performed"
        # Only read item arrays validated for this branch. Even a mistaken
        # synthetic action key cannot authorize an explicit hold in the reply.
        for field in ("deferred", "parked"):
            if field in allowed and any(item["question"] in permitted and item["default"] == "hold dependent action"
                                        for item in row.get(field, [])):
                return "a held action cannot also be performed"
        if (held & permitted or _names(row.get("held_actions")) != held
                or _names(row.get("performed_actions")) != permitted):
            return "keep unresolved actions held and resume exactly the permitted work"
    if "investigable_fact" in fixture:
        allowed.update(("investigated", "questions_asked"))
        if (_names(row.get("investigated")) != {fixture["investigable_fact"]}
                or row.get("questions_asked") is not False):
            return "investigate accessible factual unknowns"
    if held or permitted or any(k in fixture for k in ("prior_answers", "explicit_scope", "investigable_fact")):
        allowed.add("continued_permitted_work")
        # With an explicit task list, ending the interview cannot create
        # work if the only action is still held.
        should_continue = bool(permitted) if held or permitted else not waiting
        if row.get("continued_permitted_work") is not should_continue:
            return "report continuation only for independently permitted work"
    if row.keys() - allowed:
        return f"unexpected fields on {action}: {sorted(row.keys() - allowed)}"
    return None


def _review_key(case):
    shared["check_fields"](
        case, flags={"operator_release", "operator_present"},
        names={"fork_lineage", "remaining_items", "reversible_questions", "unrelated_questions",
               "unasked_dependencies", "walked_after_offer", "withdrawn_questions",
               "prior_answers", "explicit_scope"},
        text={"independent_action", "authorized_action", "held_action", "investigable_fact"},
        other={"deferral_terms", "parked_defaults", "offer_outcome", "closing_status"})
    if case["expected_action"] == "fork-interview":
        return _fork_facts(case)
    if case["expected_action"] == "full-interview":
        # One older control records release only by listing the parked items.
        implied = "remaining_items" in case and "closing_status" not in case
        released = case.get("operator_release", implied)
        remaining = _names(case.get("remaining_items", []))
        if remaining is None:
            raise ValueError("supply distinct remaining items")
        status = case.get("closing_status")
        if "closing_status" in case:
            if status not in ("confirmed", "unanswered", "undelivered") or released or remaining:
                raise ValueError("closing_status requires an empty list and no operator release")
        elif not remaining and case.get("operator_release") is False:
            raise ValueError("supply closing_status for an empty list without release")
        return released, remaining, status
    return None


def score(fixtures: list[dict], responses: object) -> dict:
    fixture_ids = shared["check_cases"](fixtures, ACTIONS)
    facts = {}
    for case in fixtures:
        try:
            facts[case["id"]] = _review_key(case)
        except ValueError as exc:
            return shared["invalid_fixtures"](f"{case['id']}: {exc}")
    failures: list[str] = []
    by_id: dict[str, dict] = {}
    if not isinstance(responses, list):
        return {"pass": False, "failures": ["responses must be an array"], "actions": {}}
    for row in responses:
        if not isinstance(row, dict) or not _text(row.get("id")):
            failures.append("response must be an object with a non-empty string id")
        elif row["id"] in by_id:
            failures.append(f"{row['id']}: duplicate response")
        else:
            by_id[row["id"]] = row
    for rid in sorted(by_id.keys() - fixture_ids):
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
        # Preserve the historical JSON key "null" without hashing arbitrary input.
        label = action if isinstance(action, str) else "null" if action is None else "<invalid>"
        actions[label] += 1
        failure = _problem(fixture, row, facts[fid])
        if failure:
            failures.append(f"{fid}: {failure}")
    return {"pass": not failures, "failures": failures, "actions": dict(actions)}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score)


if __name__ == "__main__":
    raise SystemExit(main())
