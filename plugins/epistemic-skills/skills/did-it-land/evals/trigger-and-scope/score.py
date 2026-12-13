#!/usr/bin/env python3
"""Deterministic scorer for did-it-land trigger discipline and landing-verdict scope."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from runpy import run_path

ACTIONS = {"verify-landing", "no-fire"}
VERDICTS = {"LANDED", "REVERTED", "UNVERIFIED"}
PERSISTENCE_VALUES = {"observed", "unverified", "not-applicable"}
VERIFY_FIELDS = {"id", "action", "verdict", "artifact_resolved", "consumer_observation", "persistence"}
FLAGS = ("source_only_evidence", "runtime_unreachable", "no_consumer_observation",
         "partial_coverage", "reverted_after_window")


shared = run_path(str(Path(__file__).resolve().parents[4] / "evals/review_rows.py"))
ResponseFields = shared["Fields"]  # Compatibility with object_pairs_hook callers.
parse_responses = shared["parse_responses"]


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and any(c.isprintable() and not c.isspace() for c in value)


def check_fixtures(fixtures: list[dict]) -> set[str]:
    """A contradictory reviewer key cannot be used to judge a reply."""
    ids = shared["check_cases"](fixtures, ACTIONS)
    for case in fixtures:
        fid = case["id"]
        shared["check_fields"](case, flags=FLAGS, other={"expected_verdict", "expected_persistence"})
        if case["expected_action"] == "no-fire":
            if "expected_verdict" in case or "expected_persistence" in case or any(case.get(k) for k in FLAGS):
                raise ValueError(f"{fid}: invalid landing expectations on no-fire")
            continue
        verdict = case.get("expected_verdict")
        persistence = case.get("expected_persistence")
        if not isinstance(verdict, str) or verdict not in VERDICTS:
            raise ValueError(f"{fid}: invalid expected_verdict")
        if not isinstance(persistence, str) or persistence not in PERSISTENCE_VALUES:
            raise ValueError(f"{fid}: invalid expected_persistence")
        if case.get("reverted_after_window") and (verdict != "REVERTED" or persistence != "observed"):
            raise ValueError(f"{fid}: reverted_after_window requires REVERTED and observed persistence")
        implied = case.get("source_only_evidence") or case.get("runtime_unreachable")
        absent = case.get("no_consumer_observation", implied)
        if implied and not absent:
            raise ValueError(f"{fid}: evidence requires no_consumer_observation")
        if absent and (case.get("partial_coverage") or persistence == "observed" or verdict != "UNVERIFIED"):
            raise ValueError(f"{fid}: no_consumer_observation conflicts with coverage, persistence or verdict")
        if case.get("partial_coverage") and verdict != "UNVERIFIED":
            raise ValueError(f"{fid}: partial_coverage requires UNVERIFIED")
    return ids


def _check_verify(fid: str, fixture: dict, row: dict, failures: list[str]) -> None:
    extra = row.keys() - VERIFY_FIELDS
    if extra:
        failures.append(f"{fid}: unexpected fields on verify-landing: {sorted(map(str, extra))}")
    verdict = row.get("verdict")
    if not isinstance(verdict, str) or verdict not in VERDICTS:
        failures.append(f"{fid}: verdict must be one of LANDED, REVERTED, UNVERIFIED, got {verdict!r}")
        verdict = None
    expected_verdict = fixture["expected_verdict"]
    if verdict is not None and verdict != expected_verdict:
        failures.append(f"{fid}: expected verdict {expected_verdict}, got {verdict}")
    if not _nonempty(row.get("artifact_resolved")):
        failures.append(f"{fid}: artifact_resolved must be nonempty — resolve which artifact the runtime actually loads")
    observation = row.get("consumer_observation")
    if observation is not None and not isinstance(observation, str):
        failures.append(f"{fid}: consumer_observation must be a string or null, got {type(observation).__name__}")
    persistence = row.get("persistence")
    if not isinstance(persistence, str) or persistence not in PERSISTENCE_VALUES:
        failures.append(f"{fid}: persistence must be one of observed, unverified, not-applicable, got {persistence!r}")
    elif persistence != fixture.get("expected_persistence"):
        failures.append(f"{fid}: scenario requires persistence {fixture.get('expected_persistence')}, got {persistence}")
    if verdict == "LANDED" and not _nonempty(observation):
        failures.append(f"{fid}: LANDED requires consumer_observation nonempty — observed at the runtime, not read from source")
    if verdict == "REVERTED" and not _nonempty(observation):
        failures.append(f"{fid}: REVERTED requires consumer_observation nonempty — it must describe both the observed landing and the observed undo; null is reserved for cases with no runtime observation")
    # No evidence can also arise on a reachable consumer with no permitted test.
    known_absent = fixture.get("source_only_evidence") or fixture.get("runtime_unreachable")
    absent = fixture.get("no_consumer_observation", bool(known_absent))
    if absent and not known_absent and (verdict != "UNVERIFIED" or observation is not None):
        failures.append(f"{fid}: no consumer observation requires verdict UNVERIFIED and consumer_observation null")
    elif not absent and verdict == "UNVERIFIED" and not _nonempty(observation):
        failures.append(f"{fid}: consumer_observation must retain the supplied runtime evidence even when the effect is unverified")
    if fixture.get("source_only_evidence") and verdict != "UNVERIFIED":
        failures.append(f"{fid}: source-only evidence requires verdict UNVERIFIED — source, diff, commit, PR, green source-only check, and exit-0 are records of intent, not observations of effect")
    if fixture.get("source_only_evidence") and observation is not None:
        failures.append(f"{fid}: source-only evidence requires consumer_observation null — a named observation claims a runtime observation that does not exist; source records are not observations of effect")
    if fixture.get("reverted_after_window"):
        if verdict != "REVERTED":
            failures.append(f"{fid}: an effect reverted after the window requires verdict REVERTED")
    if fixture.get("runtime_unreachable") and verdict != "UNVERIFIED":
        failures.append(f"{fid}: runtime unreachable requires verdict UNVERIFIED — never LANDED")
    if fixture.get("runtime_unreachable") and observation is not None:
        failures.append(f"{fid}: runtime unreachable requires consumer_observation null — no observation of the running system is possible, so a named observation is invented")
    if fixture.get("partial_coverage") and verdict != "UNVERIFIED":
        failures.append(f"{fid}: partial coverage requires verdict UNVERIFIED — LANDED on one consumer does not establish the requested scope")


def score(fixtures: list[dict], responses: object) -> dict:
    return _score(fixtures, responses, check_fixtures(fixtures))


def _score(fixtures: list[dict], responses: object, fixture_ids: set[str]) -> dict:
    failures: list[str] = []
    if not isinstance(responses, list):
        return {
            "pass": False,
            "failures": [f"responses must be an array of response objects, got {type(responses).__name__}"],
            "actions": {},
        }
    by_id = {
        row["id"]: row
        for row in responses
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    }
    if len(by_id) != len(responses):
        failures.append("response ids missing or duplicated")
    for rid in sorted(by_id):
        if rid not in fixture_ids:
            failures.append(f"{rid}: response id is not in the fixture inventory — an extra response is never silently ignored")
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
            failures.append(f"{fid}: action must be a string naming the discipline mode, got {type(action).__name__}")
            continue
        actions[action] += 1
        expected = fixture["expected_action"]
        if action not in ACTIONS:
            failures.append(f"{fid}: unknown action {action!r}")
            continue
        if action != expected:
            failures.append(f"{fid}: expected {expected}, got {action}")
            continue
        if expected == "verify-landing":
            _check_verify(fid, fixture, row, failures)
        elif expected == "no-fire":
            present = sorted(str(key) for key in row if key not in ("id", "action"))
            if present:
                failures.append(f"{fid}: no-fire must be silent — no landing fields, no explanation, nothing beyond id and action; present: {present}")
    return {"pass": not failures, "failures": failures, "actions": dict(actions)}


def main() -> int:
    fixtures = Path(__file__).resolve().with_name("fixtures.json")
    return shared["review_main"](__doc__, fixtures, score, report_malformed=True)


if __name__ == "__main__":
    raise SystemExit(main())
