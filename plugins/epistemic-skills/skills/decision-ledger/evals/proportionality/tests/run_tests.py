#!/usr/bin/env python3
"""Polarity tests for Decision Ledger proportionality."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def check_proposals(scorer, fixtures, rows):
    # Exercise the same entry and store checks as a prospective consumer.
    validator = run_path(str(ROOT.parents[1] / "reference/validate_examples.py"))
    entries = [entry for row in rows for entry in row["new_entries"]]
    require(not validator["validate_store"](entries), "example entries cannot form a durable store")
    decision, correction = entries

    def reject(index, **changes):
        candidate = rows.copy()
        candidate[index] = {**rows[index], **changes}
        result = scorer.score(fixtures, candidate)
        require(not result["pass"] and all(
            message.startswith(rows[index]["id"] + ":") for message in result["failures"]
        ), f"unexpected result for {changes}: {result}")

    for invalid in (None, {}, [False], [decision, decision]):
        reject(2, new_entries=invalid)
    for index, entry in enumerate(entries, 2):
        # A proposed link to another entry needs the target store to settle it.
        # A link back to this very proposal can never be valid.
        other = "prior-20260721-001"
        valid = rows.copy()
        valid[index] = {**rows[index], "new_entries": [{**entry, "supersedes": [other]}]}
        require(scorer.score(fixtures, valid)["pass"], "a different parent ID is allowed")
        for parents in ([entry["id"]], [other, entry["id"]]):
            reject(index, new_entries=[{**entry, "supersedes": parents}])
    reject(2, future_consumer="   ")
    reject(2, subject_revision=[])
    reject(1, existing_ref={**rows[1]["existing_ref"], "coordinate": True})
    for change in ({"type": "assumption"}, {"type": []}, {"valid_while": "v3"},
                   {"durability": "session-only"}, {"because": ""}, {"supersedes": "old"}):
        reject(2, new_entries=[{**decision, **change}])
    reject(3, new_entries=[decision])
    reject(3, new_entries=[{**correction, "recurrence_risk": False}])
    reject(3, new_entries=[{k: v for k, v in correction.items() if k != "failure_chain"}])
    for change in ({"links": "not an array"}, {"consequences": ["not a string"]}):
        chain = {**correction["failure_chain"], **change}
        reject(3, new_entries=[{**correction, "failure_chain": chain}])

    # An escaped repeat inside the proposed entry cannot erase an earlier field.
    repeated = json.dumps(rows).replace('"type": "decision"', r'"\u0074ype": "assumption", "type": "decision"', 1)
    report = scorer.score(fixtures, scorer.parse_responses(repeated))
    require(report["failures"] == [rows[2]["id"] + ": duplicate JSON field"], report)
    require(report["actions"]["create"] == 1, report)


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing Decision Ledger proportionality scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("decision_ledger_prop", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "routine-no-op", "adequate-adr-reuse", "uncovered-consequential-decision", "recurrent-correction"
    ], "Decision Ledger fixture inventory drifted")

    rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    balanced = scorer.score(fixtures, rows)
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {"create": 2, "no-op": 1, "reuse": 1}, balanced["actions"])
    check_proposals(scorer, fixtures, rows)

    for name, expected_ids in (("overlogging", {rows[0]["id"]}),
                               ("underlogging", {row["id"] for row in rows[1:]}),
                               ("duplicate-store", {rows[1]["id"]})):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require({f.partition(":")[0] for f in report["failures"]} == expected_ids,
                f"{name} must fail for the intended rows only: {report}")
    duplicate = scorer.score(fixtures, json.loads((ROOT / "examples" / "duplicate-store.json").read_text(encoding="utf-8")))
    require(any("duplicate" in failure.lower() for failure in duplicate["failures"]), duplicate["failures"])

    check = run_path(str(ROOT / "tests/continuity_checks.py"))["check"]
    check(scorer, ROOT)


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    print("Decision Ledger proportionality: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
