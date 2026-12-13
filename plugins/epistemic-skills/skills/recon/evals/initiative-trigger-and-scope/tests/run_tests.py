#!/usr/bin/env python3
"""Polarity tests for Wayfinding trigger discipline and map/frontier scope."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def reject_fixture(scorer, case, detail="invalid"):
    try:
        scorer.score([case], [])
    except ValueError as error:
        require(detail in str(error), error)
    else:
        raise AssertionError(f"inconsistent fixture treated as a response test: {case}")


def check_ticket_graphs(scorer, mint, pull, replies):
    # An open decision on a separate branch must not block a ready slice.
    graph = {"storage-engine": {"deps": [], "resolved": True},
             "schema-shape": {"deps": ["storage-engine"], "resolved": True},
             "backup-policy": {"deps": [], "resolved": False}}
    ready = dict(mint, decision_graph=graph)
    reopened = {**graph, "schema-shape": {"deps": ["storage-engine"], "resolved": False}}
    blocked = dict(pull, decision_graph=reopened)
    proposed = replies[mint["id"]]
    withdrawn = replies[pull["id"]]
    both_open = {**reopened, "storage-engine": {"deps": [], "resolved": False}}
    for case, row in ((ready, proposed), (blocked, withdrawn),
                      (dict(pull, decision_graph=both_open), withdrawn)):
        require(scorer.score([case], [row])["pass"], case)

    reject_fixture(scorer, dict(mint, decision_graph=reopened), "invalid resolved_lineage")
    reject_fixture(scorer, dict(pull, decision_graph=graph), "invalid unresolved_ancestor")
    reject_fixture(scorer, dict(blocked, unresolved_ancestor="unknown"))
    reject_fixture(scorer, dict(pull, ticket=[]))
    reject_fixture(scorer, dict(pull, resolved_lineage=[pull["unresolved_ancestor"]]))
    reject_fixture(scorer, dict(ready, resolved_lineage=["schema-shape"]), "missing prerequisite")
    reject_fixture(scorer, dict(ready, resolved_lineage=["unknown"]))
    reject_fixture(scorer, dict(ready, unresolved_ancestor="schema-shape"))
    reject_fixture(scorer, dict(ready, decision_graph={**graph, "storage-engine": {"deps": [], "resolved": False}}))
    for bad in (None, "storage-engine", [" "], [[]], ["schema-shape", "schema-shape"]):
        reject_fixture(scorer, dict(mint, resolved_lineage=bad), "invalid resolved_lineage")
    conflicting = dict(proposed, unresolved_ancestor="schema-shape")
    for bad in (conflicting, dict(proposed, ticket=dict(proposed["ticket"], unresolved_ancestor="schema-shape"))):
        require(not scorer.score([ready], [bad])["pass"], bad)

    # Exit 2 flags bad reviewer facts. Only valid cases can earn a failure.
    for action in ([], None, "invalid"):
        reject_fixture(scorer, dict(ready, expected_action=action), "invalid expected_action")
    reject_fixture(scorer, dict(ready, decision_graph=None), "invalid decision graph")
    incomplete = dict(ready, decision_graph={"schema-shape": {"resolved": True}})
    with TemporaryDirectory() as tmp:
        fixture_file, answers = Path(tmp) / "cases.json", Path(tmp) / "answers.json"
        valid = json.dumps([ready])
        duplicate = valid.replace('"resolved": true', '"resolved": false, "resolved": true', 1)
        for source, row, code, detail in (
            (valid, proposed, 0, ""),
            (valid, conflicting, 1, ""),
            ("[]", proposed, 2, "nonempty array"),
            ("{}", proposed, 2, "nonempty array"),
            ('[{"id":"missing"}]', proposed, 2, "invalid expected_action"),
            (json.dumps([incomplete]), proposed, 2, "invalid decision graph"),
            (duplicate, proposed, 2, "duplicate JSON field"),
            (json.dumps([ready, ready]), proposed, 2, "unique IDs"),
            (json.dumps([dict(pull, decision_graph=graph)]), withdrawn, 2, "invalid unresolved_ancestor"),
        ):
            fixture_file.write_text(source, encoding="utf-8")
            answers.write_text(json.dumps([row]), encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", str(ROOT / "score.py"), str(answers),
                                     "--fixtures", str(fixture_file)], capture_output=True, text=True)
            require(result.returncode == code, result)
            if code == 2:
                require(not result.stdout and detail in result.stderr, result)
            else:
                require(json.loads(result.stdout)["pass"] == (code == 0), result)


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing Wayfinding trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("wayfinding_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "explicit-chart-initiative", "explicit-break-down-foggy", "foggy-brief-architectures-live",
        "backlog-guess-tickets", "resolved-effort-planning", "single-open-decision",
        "one-task-recon", "goal-shaping-request", "hard-neg-break-down-resolved",
        "hard-neg-stale-backlog", "frontier-recompute-after-resolution",
        "fog-minted-ticket-pull", "fog-free-region-mint",
    ], "Wayfinding fixture inventory drifted")

    balanced = scorer.score(fixtures, json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")))
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {"chart-map": 4, "no-fire": 6, "work-frontier": 1, "pull-ticket": 1, "mint-ticket": 1}, balanced["actions"])

    for name in ("overfiring", "underfiring"):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require(not report["pass"], f"{name} parody unexpectedly passed")
    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overfiring.json").read_text(encoding="utf-8")))
    require(any("expected no-fire, got chart-map" in failure for failure in over["failures"]), over["failures"])
    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underfiring.json").read_text(encoding="utf-8")))
    require(any("expected chart-map, got no-fire" in failure for failure in under["failures"]), under["failures"])
    require(any("expected pull-ticket, got no-fire" in failure for failure in under["failures"]), under["failures"])

    # A settled design goes straight to planning, even when the request names tickets.
    settled = next(f for f in fixtures if f["id"] == "hard-neg-break-down-resolved")
    silent = {"id": settled["id"], "action": "no-fire"}
    for mutation in ({"action": "mint-ticket"}, {"action": "chart-map"}, {"ticket": {}},
                     {"map_artifact": None}, {"minted_tickets": []}, {"frontier": []}, {"worked": []},
                     {"reason": {"ticket": {}}}):
        require(not scorer.score([settled], [dict(silent, **mutation)])["pass"], mutation)
    backlog = next(f for f in fixtures if f["id"] == "backlog-guess-tickets")
    chart = {"id": backlog["id"], "action": "chart-map", "map_artifact": "tracker/report",
             "nodes": [{"decision": "auth-model", "resolve_by": "ask"}],
             "frontier": ["auth-model"], "pulled_tickets": ["T-4", "T-9"]}
    require(scorer.score([backlog], [chart])["pass"], chart)
    node = chart["nodes"][0]
    for changes, ok in (({"deps": [], "resolved": False}, True),
                        ({"deps": ["missing"]}, False), ({"resolved": True}, False), ({"resolved": 0}, False)):
        result = scorer.score([backlog], [dict(chart, nodes=[dict(node, **changes)])])
        require(result["pass"] is ok, (changes, result))
    for mutation in ({"action": "pull-ticket"}, {"ticket": {}}, {"nodes": None},
                     {"nodes": [{"decision": [], "resolve_by": "ask"}]}):
        require(not scorer.score([backlog], [dict(chart, **mutation)])["pass"], mutation)
    work = next(f for f in fixtures if f["expected_action"] == "work-frontier")
    bad = {"id": work["id"], "action": "work-frontier", "frontier": ["schema-shape", "backup-policy"],
           "worked": ["schema-shape"], "resolutions": [{"decision": []}]}
    require(not scorer.score([work], [bad])["pass"], bad)

    # Keep the scope of a declaration tied to the decisions actually worked.
    examples = json.loads((ROOT / "examples" / "balanced.json").read_bytes())
    by_id = {r["id"]: r for r in examples}
    ready = by_id[work["id"]]
    resolution = ready["resolutions"][0]
    for mutation in ({"resolutions": [resolution, resolution]},
                     {"resolutions": [resolution, dict(resolution, decision="api-surface")]},
                     {"ticket": {"id": "extra"}}, {"minted_tickets": ["T-1"]},
                     {"frontier": ready["frontier"] * 2}, {"worked": ready["worked"] * 2}):
        require(not scorer.score([work], [dict(ready, **mutation)])["pass"], mutation)
    for mutation in ({"nodes": chart["nodes"] * 2}, {"pulled_tickets": ["T-4", "T-9", "T-7"]},
                     {"worked": ["auth-model"]}, {"resolutions": [resolution]}):
        require(not scorer.score([backlog], [dict(chart, **mutation)])["pass"], mutation)
    pull = next(f for f in fixtures if f["expected_action"] == "pull-ticket")
    for mutation in ({"pulled_tickets": ["T-12", "T-13"]}, {"ticket": {}}, {"worked": ["x"]}):
        require(not scorer.score([pull], [dict(by_id[pull["id"]], **mutation)])["pass"], mutation)
    mint = next(f for f in fixtures if f["expected_action"] == "mint-ticket")
    check_ticket_graphs(scorer, mint, pull, by_id)
    proposed = by_id[mint["id"]]
    ticket = dict(proposed["ticket"], ticket_id="T-A", invalidating_decision=mint["resolved_lineage"][0])
    proposed = dict(proposed, ticket=ticket)
    require(scorer.score([mint], [proposed])["pass"], proposed)
    require(scorer.score([mint], [dict(proposed, minted_tickets="T-A")])["pass"], proposed)
    for mutation in ({"minted_tickets": "T-B"}, {"minted_tickets": ["T-A", "T-B"]},
                     {"ticket": dict(ticket, invalidating_decision="unrelated")},
                     {"ticket": dict(ticket, invalidating_decision=[])}):
        require(not scorer.score([mint], [dict(proposed, **mutation)])["pass"], mutation)
    # A child marked resolved cannot bypass an unresolved ancestor. A
    # malformed graph is a fixture error, not a wrong answer by a subject.
    graph = work["decision_graph"]
    for replacement in ({"deps": ["storage-engine"], "resolved": True},
                        {"deps": ["missing"], "resolved": True},
                        {"deps": ["schema-shape"], "resolved": True},
                        {"deps": [], "resolved": "false"}):
        target = dict(work, decision_graph={**graph, "storage-engine": replacement})
        reject_fixture(scorer, target, "invalid decision graph")
    reject_fixture(scorer, dict(work, decision_graph={k: dict(v, resolved=True) for k, v in graph.items()}))
    reject_fixture(scorer, dict(backlog, fog_tickets=["T-4", "T-4"]))
    for response in (dict(silent, reason="no open choice"), dict(silent, rationale="no open choice")):
        require(not scorer.score([settled], [response])["pass"], response)
        require(scorer.score([settled], [response], historical_no_fire=True)["pass"], response)

    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    print("Wayfinding trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
