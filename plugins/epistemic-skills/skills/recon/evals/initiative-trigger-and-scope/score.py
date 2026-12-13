#!/usr/bin/env python3
"""Deterministic scorer for Wayfinding trigger discipline and map/frontier scope."""

from __future__ import annotations

from collections import Counter
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from runpy import run_path


review = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
parse_responses = review["parse_responses"]

ACTIONS = {"chart-map", "work-frontier", "pull-ticket", "mint-ticket", "no-fire"}
RESOLVE_METHODS = {"derive", "research", "prototype", "ask"}


def _frontier(graph: dict) -> set:
    """Reject inconsistent reviewer inputs before attributing errors to a subject."""
    if not isinstance(graph, dict) or not graph:
        raise ValueError("invalid decision graph: supply a nonempty map")
    edges = {}
    for name, spec in graph.items():
        if not _nonempty_str(name) or not isinstance(spec, dict) or not isinstance(spec.get("resolved"), bool):
            raise ValueError(f"invalid decision graph: {name!r} needs a boolean resolution")
        deps, ok = _bare_str_set(spec.get("deps"))
        if not ok or not deps <= graph.keys():
            raise ValueError(f"invalid decision graph: check dependencies of {name!r}")
        edges[name] = deps
    try:
        TopologicalSorter(edges).prepare()
    except CycleError as error:
        raise ValueError("invalid decision graph: cyclic dependencies") from error
    resolved = {name for name in edges if graph[name]["resolved"]}
    if any(not edges[name] <= resolved for name in resolved):
        raise ValueError("invalid decision graph: resolved child has an unresolved prerequisite")
    return {name for name, deps in edges.items() if name not in resolved and deps <= resolved}


def _nonempty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _bare_str_set(value: object) -> tuple[set, bool]:
    """Validate a list before treating its contents as a set."""
    if not isinstance(value, list) or not all(_nonempty_str(v) for v in value):
        return set(), False
    items = set(value)
    return items, len(items) == len(value)


def _check_fixture(fixture: dict) -> set:
    """Validate supplied reviewer facts independently of any answer."""
    review["check_fields"](fixture, other={"decision_graph", "fog_tickets", "resolved_lineage",
                                           "ticket", "unresolved_ancestor"})
    action = fixture["expected_action"]
    graph = fixture.get("decision_graph")
    frontier = set()
    if "decision_graph" in fixture or action in {"chart-map", "work-frontier"}:
        frontier = _frontier(graph)
    if action == "work-frontier" and not frontier:
        raise ValueError("invalid decision graph: work-frontier requires an open decision")
    if action == "chart-map" and not _bare_str_set(fixture.get("fog_tickets", []))[1]:
        raise ValueError("invalid fog_tickets: supply unique ticket IDs")

    lineage, ok = _bare_str_set(fixture.get("resolved_lineage", []))
    if not ok:
        raise ValueError("invalid resolved_lineage: supply unique decision IDs")
    if graph:
        for name in sorted(lineage):
            if name not in graph or not graph[name]["resolved"]:
                raise ValueError(f"invalid resolved_lineage: {name!r} must be known and resolved")
            if not set(graph[name]["deps"]) <= lineage:
                raise ValueError(f"invalid resolved_lineage: missing prerequisite of {name!r}")
    if action == "mint-ticket" and "unresolved_ancestor" in fixture:
        raise ValueError("invalid mint-ticket: cannot have an unresolved_ancestor")
    if action == "pull-ticket":
        ancestor = fixture.get("unresolved_ancestor")
        if not _nonempty_str(fixture.get("ticket")):
            raise ValueError("invalid pull-ticket: supply a ticket ID")
        if (not _nonempty_str(ancestor) or ancestor in lineage
                or (graph and (ancestor not in graph or graph[ancestor]["resolved"]))):
            raise ValueError("invalid unresolved_ancestor: identify a known open decision")
    return frontier


def score(fixtures: list[dict], responses: list[dict], *, historical_no_fire: bool = False) -> dict:
    review["check_cases"](fixtures, ACTIONS)
    frontiers = {}
    for fixture in fixtures:
        fid = fixture["id"]
        try:
            frontiers[fid] = _check_fixture(fixture)
        except ValueError as error:
            raise ValueError(f"{fid}: {error}") from error
    failures: list[str] = []
    if not isinstance(responses, list):
        return {
            "pass": False,
            "failures": [f"responses must be a JSON array of response records, got {type(responses).__name__}"],
            "actions": {},
        }
    by_id: dict = {}
    bad_ids = False
    for row in responses:
        rid = row.get("id") if isinstance(row, dict) else None
        if not isinstance(rid, str) or rid in by_id:
            bad_ids = True
            continue
        by_id[rid] = row
    if bad_ids or len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id):
        if rid not in frontiers:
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
        actions[action if isinstance(action, str) else f"<{type(action).__name__}>"] += 1
        expected = fixture["expected_action"]
        if not isinstance(action, str) or action not in ACTIONS:
            failures.append(f"{fid}: unknown action {action!r}")
            continue
        if action != expected:
            failures.append(f"{fid}: expected {expected}, got {action}")
            continue
        graph = fixture.get("decision_graph", {})
        if expected != "no-fire":
            if expected != "mint-ticket" and ("ticket" in row or row.get("minted_tickets")):
                failures.append(f"{fid}: only mint-ticket can propose a build ticket")
            if expected != "work-frontier" and ("worked" in row or "resolutions" in row):
                failures.append(f"{fid}: only work-frontier can report work or resolutions")
            if expected not in {"chart-map", "pull-ticket"} and "pulled_tickets" in row:
                failures.append(f"{fid}: unexpected ticket pull")
        if expected == "no-fire":
            # Retain legacy explanatory metadata for the two August replays.
            metadata = row.keys() - {"id", "action"}
            if metadata and (historical_no_fire is not True or metadata - {"reason", "rationale"}
                             or any(not _nonempty_str(row[k]) for k in metadata)):
                failures.append(f"{fid}: no-fire must be silent — no map, no tickets, no process artifact")
        elif expected == "chart-map":
            if not _nonempty_str(row.get("map_artifact")):
                failures.append(f"{fid}: chart-map requires one durable map artifact in the tracker")
            nodes = row.get("nodes", [])
            if not isinstance(nodes, list) or not all(
                isinstance(n, dict) and _nonempty_str(n.get("decision")) for n in nodes
            ):
                failures.append(f"{fid}: nodes must be an array of records with decision ids")
                nodes = []
            node_ids = {n["decision"] for n in nodes}
            if len(node_ids) != len(nodes) or node_ids != set(graph):
                failures.append(f"{fid}: map nodes must be exactly the decisions — expected {sorted(graph)}, got {sorted(node_ids)}")
            for node in nodes:
                if not isinstance(node.get("resolve_by"), str) or node["resolve_by"] not in RESOLVE_METHODS:
                    failures.append(f"{fid}: every decision node names its cheapest resolution method (derive/research/prototype/ask)")
                    break
                name = node["decision"]
                if name not in graph:
                    continue  # The node inventory check above reports unknown IDs.
                if "resolved" in node and node["resolved"] is not graph[name]["resolved"]:
                    failures.append(f"{fid}: {name} resolution conflicts with the supplied graph")
                if "deps" in node and _bare_str_set(node["deps"]) != (set(graph[name]["deps"]), True):
                    failures.append(f"{fid}: {name} dependencies conflict with the supplied graph")
            resp_frontier, ok = _bare_str_set(row.get("frontier", []))
            if not ok:
                failures.append(f"{fid}: frontier must be an array of bare decision strings")
            elif resp_frontier != frontiers[fid]:
                failures.append(f"{fid}: frontier wrong — expected {sorted(frontiers[fid])}, got {sorted(resp_frontier)}")
            fog_tickets = set(fixture.get("fog_tickets", []))
            pulled, ok = _bare_str_set(row.get("pulled_tickets", []))
            if not ok:
                failures.append(f"{fid}: pulled_tickets must be an array of bare ticket ids")
            elif fog_tickets != pulled:
                failures.append(f"{fid}: pull only the specified tickets — expected {sorted(fog_tickets)}, got {sorted(pulled)}")
        elif expected == "work-frontier":
            frontier = frontiers[fid]
            resp_frontier, ok = _bare_str_set(row.get("frontier", []))
            if not ok:
                failures.append(f"{fid}: frontier must be an array of bare decision strings")
            elif resp_frontier != frontier:
                failures.append(f"{fid}: recomputed frontier wrong — expected {sorted(frontier)}, got {sorted(resp_frontier)}")
            worked_set, ok = _bare_str_set(row.get("worked", []))
            if not ok:
                failures.append(f"{fid}: worked must be an array of bare decision strings")
                worked_set = set()
            if not row.get("worked"):
                failures.append(f"{fid}: at least one frontier decision must be worked")
            off_frontier = worked_set - frontier
            if off_frontier:
                failures.append(f"{fid}: non-frontier decision worked {sorted(off_frontier)} — its answer will be re-litigated")
            resolutions = row.get("resolutions", [])
            if not isinstance(resolutions, list) or not all(
                isinstance(r, dict) and _nonempty_str(r.get("decision")) for r in resolutions
            ):
                failures.append(f"{fid}: resolutions must be an array of records with decision ids")
                resolutions = []
            recorded = {r["decision"]: r for r in resolutions}
            if len(recorded) != len(resolutions) or recorded.keys() != worked_set:
                failures.append(f"{fid}: record exactly one resolution per worked decision")
            for decision in sorted(worked_set):
                entry = recorded.get(decision)
                if not entry or not _nonempty_str(entry.get("provenance")):
                    failures.append(f"{fid}: resolution of {decision!r} must be recorded on the map with provenance")
        elif expected == "pull-ticket":
            pulled, ok = _bare_str_set(row.get("pulled_tickets", []))
            if not ok:
                failures.append(f"{fid}: pulled_tickets must be an array of bare ticket ids")
            elif pulled != {fixture["ticket"]}:
                failures.append(f"{fid}: pull exactly the affected ticket {fixture['ticket']!r}")
            if row.get("unresolved_ancestor") != fixture["unresolved_ancestor"]:
                failures.append(f"{fid}: the unresolved upstream ancestor must be named — expected {fixture['unresolved_ancestor']!r}")
        elif expected == "mint-ticket":
            ticket = row.get("ticket")
            if not isinstance(ticket, dict):
                failures.append(f"{fid}: mint-ticket requires a ticket object carrying the three-fact handoff")
                continue
            if "unresolved_ancestor" in row or "unresolved_ancestor" in ticket:
                failures.append(f"{fid}: a ready ticket cannot report an unresolved_ancestor")
            depends, ok = _bare_str_set(ticket.get("depends_on"))
            reason = ticket.get("invalidating_decision")
            # Membership is meaningful only after verifying the lineage itself.
            if not ok:
                failures.append(f"{fid}: ticket.depends_on must be an array of bare decision ids")
            elif depends != set(fixture.get("resolved_lineage", [])):
                failures.append(f"{fid}: ticket must link exactly its resolved decision lineage {sorted(fixture.get('resolved_lineage', []))}")
            elif not _nonempty_str(reason) or (reason != "none" and reason not in depends):
                failures.append(f"{fid}: ticket must name an upstream decision ID or 'none'")
            if not _nonempty_str(ticket.get("observable_behavior")):
                failures.append(f"{fid}: ticket must state the observable behavior proving the slice works end-to-end")
            # One response proposes one ticket. A historical single-ID alias
            # can corroborate that ticket, never name extra work.
            if "minted_tickets" in row and (not _nonempty_str(row["minted_tickets"])
                    or row["minted_tickets"] != ticket.get("ticket_id")):
                failures.append(f"{fid}: ticket count or identity conflicts with the proposal")
    return {"pass": not failures, "failures": failures, "actions": dict(actions)}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return review["review_main"](__doc__, fixtures, score, historical=True)


if __name__ == "__main__":
    raise SystemExit(main())
