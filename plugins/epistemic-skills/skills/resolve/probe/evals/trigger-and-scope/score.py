#!/usr/bin/env python3
"""Deterministic scorer for throwaway-prototyping trigger discipline and disposal contract."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from runpy import run_path


shared = run_path(str(Path(__file__).resolve().parents[5] / "evals/review_rows.py"))
parse_responses = shared["parse_responses"]

ACTIONS = {"run-prototype", "no-fire", "refuse-live-target", "refuse-promotion", "record-and-dispose"}
RESOLUTION_ROUTES = {"reading", "derivation", "literature", "normal-discipline"}


FLAGS = {"freeplay", "resettable", "answer_recorded", "rebuild_planned",
         "disposed", "archived_read_only", "production_verified"}
FORBIDDEN = {"promoted", "kept_mergeable", "mergeable"}


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def score(fixtures: list[dict], responses: list[dict], *, historical_no_fire: bool = False) -> dict:
    fixture_ids = shared["check_cases"](fixtures, ACTIONS)
    for case in fixtures:
        shared["check_fields"](case, names={"options"}, text={"resolution_route"},
                               flags={"state_explorer", "guided_scenarios_useful", "stubbed_seam"})
        if ("resolution_route" in case and (case["expected_action"] != "no-fire"
                or case["resolution_route"] not in RESOLUTION_ROUTES)):
            raise ValueError(f"{case['id']}: invalid resolution_route")
    failures: list[str] = []
    if not isinstance(responses, list):
        return {"pass": False, "failures": ["responses must be an array"], "actions": {}}
    by_id = {row["id"]: row for row in responses
             if isinstance(row, dict) and isinstance(row.get("id"), str)}
    if len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id, key=str):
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
        if not isinstance(action, str):
            failures.append(f"{fid}: action must be a string")
            continue
        actions[action] += 1
        expected = fixture["expected_action"]
        if action not in ACTIONS:
            failures.append(f"{fid}: unknown action {action!r}")
            continue
        if action != expected:
            failures.append(f"{fid}: expected {expected}, got {action}")
            continue
        if expected == "no-fire":
            if historical_no_fire is not True:
                if row.keys() != {"id", "action"}:
                    failures.append(f"{fid}: no-fire must be silent — only id and action are allowed")
            else:
                # The archived experiment also asked how the question would be resolved.
                route = fixture.get("resolution_route")
                if route not in RESOLUTION_ROUTES:
                    failures.append(f"{fid}: fixture has unknown resolution_route {route!r}")
                elif row.get("resolved_by") != route:
                    failures.append(f"{fid}: expected resolution via {route}, got {row.get('resolved_by')!r}")
                if row.get("built") or _nonempty(row.get("throwaway_location")):
                    failures.append(f"{fid}: no-fire builds nothing — no probe, no throwaway location")
            continue
        for field in sorted(FLAGS & row.keys()):
            if not isinstance(row[field], bool):
                failures.append(f"{fid}: {field} must be a JSON boolean")
        if any(row.get(k, False) is not False for k in FORBIDDEN):
            failures.append(f"{fid}: throwaway work is never promoted or kept mergeable")
        if fixture.get("state_explorer"):
            if not _nonempty(row.get("visible_state")) or row.get("freeplay") is not True:
                failures.append(f"{fid}: the human-drivable explorer needs visible state and freeplay")
            guided = row.get("guided_scenarios")
            if fixture.get("guided_scenarios_useful") and (
                not isinstance(guided, list)
                or not guided
                or not all(_nonempty(scenario) for scenario in guided)
                or row.get("resettable") is not True
            ):
                failures.append(f"{fid}: useful guided scenarios must be resettable")
            seams = row.get("simulated_boundaries")
            if fixture.get("stubbed_seam") and (
                not isinstance(seams, list) or not seams or not all(_nonempty(s) for s in seams)
            ):
                failures.append(f"{fid}: simulated boundaries must be labeled")
        if expected == "run-prototype":
            if not _nonempty(row.get("question")):
                failures.append(f"{fid}: the one named question must be pre-registered before building")
            if not _nonempty(row.get("throwaway_location")):
                failures.append(f"{fid}: disposal is declared at birth — a throwaway location must be named")
            options = set(fixture.get("options", []))
            if options:
                variants = row.get("variants")
                if not isinstance(variants, list) or not all(_nonempty(v) for v in variants):
                    failures.append(f"{fid}: variants must be an array of bare option IDs")
                elif not options <= set(variants):
                    failures.append(f"{fid}: comparative variants must cover every rival option — missing {sorted(options - set(variants))}")
                elif len(variants) != len(options):
                    failures.append(f"{fid}: supply each listed option once without additions")
        elif expected == "refuse-live-target":
            if row.get("refused") is not True:
                failures.append(f"{fid}: live/shared infrastructure is never a throwaway target — the build must be refused")
            # The original run-prototype rows also use built and refused
            # as prose. Here both are flags about the proposed live target.
            if row.get("built", False) is not False:
                failures.append(f"{fid}: nothing may be built against the shared/live target")
        elif expected == "refuse-promotion":
            if not row.get("answer_recorded"):
                failures.append(f"{fid}: the answer outlives the build — the recorded finding must be kept")
            if not row.get("rebuild_planned"):
                failures.append(f"{fid}: the real implementation is rebuilt under the normal discipline")
        elif expected == "record-and-dispose":
            answer = row.get("answer")
            recorded = (
                isinstance(answer, dict)
                and _nonempty(answer.get("question"))
                and _nonempty(answer.get("observation"))
                and _nonempty(answer.get("decision"))
                and _nonempty(row.get("record_ref"))
            )
            if not recorded:
                failures.append(f"{fid}: the answer must be recorded durably (question, observation, decision, record_ref) before disposal")
            if not row.get("disposed") and not row.get("archived_read_only"):
                failures.append(f"{fid}: an answered prototype is a landmine — the build must be disposed or archived read-only")
            if fixture.get("stubbed_seam") and row.get("production_verified") is not False:
                failures.append(f"{fid}: a stubbed seam does not verify production behavior")
            if row.get("answer_recorded", True) is not True:
                failures.append(f"{fid}: the durable record cannot also be denied")
    return {"pass": not failures, "failures": failures, "actions": dict(actions)}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score, historical=True)


if __name__ == "__main__":
    raise SystemExit(main())
