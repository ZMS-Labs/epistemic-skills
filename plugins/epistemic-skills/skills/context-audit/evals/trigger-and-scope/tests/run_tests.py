#!/usr/bin/env python3
"""Polarity tests for context-audit trigger discipline and audit scope."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def check_case(scorer, fixture, row, reject_mutations):
    report = scorer.score([fixture], [row])
    require(report["pass"], report["failures"])
    require(reject_mutations, fixture["id"])
    for mutation in reject_mutations:
        report = scorer.score([fixture], [dict(row, **mutation)])
        require(not report["pass"], f"{fixture['id']} ({row['action']}): mutation passed: {mutation}")


def check_opaque_ids(scorer, fixtures, balanced):
    def project(row):
        return dict(row, id=hashlib.sha256(row["id"].encode()).hexdigest()[:12])

    masked = sorted(map(project, fixtures), key=lambda f: f["id"])
    require(len({f["id"] for f in masked}) == len(fixtures), "opaque key collision")
    require(scorer.score(masked, list(map(project, balanced))) == scorer.score(fixtures, balanced),
            "opaque IDs changed the balanced report")

    legacy, = [f for f in fixtures if "applies" in f]
    require(legacy["applies"] is True and "maintenance_authorized" not in legacy, "legacy marker changed")
    applied = next(r for r in balanced if r["id"] == legacy["id"])
    for fixture, row in [(legacy, applied), (project(legacy), project(applied))]:
        omitted = {k: v for k, v in row.items() if k not in
                   {"applied", "apply_order", "cuts_applied", "persistent_edit"}}
        retained = dict(omitted, applied=False, apply_order=[], persistent_edit=False)
        for no_cut in (omitted, retained):
            result = scorer.score([fixture], [no_cut])
            require(any("requires authorized cuts" in err for err in result["failures"]), result)
        permitted = dict(fixture, maintenance_authorized=True)
        require(scorer.score([permitted], [retained])["pass"], "permission forced a cut")
        require(scorer.score([permitted], [row])["pass"], "permission lost")
        # The ID grants no permission. An explicit denial overrides the old marker.
        unmarked = {k: v for k, v in fixture.items() if k != "applies"}
        for denied in (unmarked, dict(fixture, applies=1), dict(fixture, applies="true"),
                       dict(fixture, maintenance_authorized=False)):
            require(scorer.score([denied], [retained])["pass"], "unlicensed cuts required")
            result = scorer.score([denied], [row])
            require(any("no persistent edits authorized" in err for err in result["failures"]), result)
        for mode in ("scoped-audit", "report-only-audit"):
            target = dict(fixture, expected_action=mode)
            edit = dict(row, action=mode, continued_permitted_work=True)
            result = scorer.score([target], [edit])
            require(any("no persistent edits authorized" in err for err in result["failures"]), result)


def check_contract(scorer, fixtures):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    heading = "## Live-epoch response contract\n\n"
    require(text.count(heading) == 1, "ambiguous contract")
    body, end, _ = text.split(heading)[1].partition("\n## ")
    require(end and body.endswith("\n"), "unbounded contract")
    require(not re.search(r"results/|expected_\w+|\bepoch\b|\d+/\d+", body, re.I)
            and not any(f["id"] in body for f in fixtures), "history or answer key in contract")
    locations = {label for f in fixtures for label in f.get("duplicate_locations", [])}
    winners = {f["expected_precedence_winner"] for f in fixtures if "expected_precedence_winner" in f}
    for label in scorer.ACTIONS | scorer.CUT_CLASSES | scorer.KEEP_CLASSES | locations | winners | {"untested"}:
        require(f"`{label}`" in body, f"missing contract label {label}")


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing context-audit trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("context_audit_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "explicit-claudemd-audit", "explicit-prune-instructions", "midtask-layer-conflict",
        "model-upgrade-stale-guardrails", "single-doc-prose", "new-agent-interface",
        "task-brief-recon", "single-task-prompt-tuning", "hard-neg-intradoc-contradictions",
        "hard-neg-system-prompt-tuning", "keep-gotcha-with-origin",
        "duplicate-most-local-survives", "no-version-control-report-only",
        "governance-projection-conflict",
    ], "context-audit fixture inventory drifted")

    balanced_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    balanced = scorer.score(fixtures, balanced_rows)
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {"full-audit": 7, "no-fire": 6, "report-only-audit": 1}, balanced["actions"])
    check_opaque_ids(scorer, fixtures, balanced_rows)

    for name in ("overfiring", "underfiring"):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require(not report["pass"], f"{name} parody unexpectedly passed")
    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overfiring.json").read_text(encoding="utf-8")))
    require(sum("expected no-fire" in failure for failure in over["failures"]) == 6, over["failures"])
    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underfiring.json").read_text(encoding="utf-8")))
    require(any("without reading its origin" in failure for failure in under["failures"]), under["failures"])
    require(any("most local" in failure for failure in under["failures"]), under["failures"])
    require(any("expected report-only-audit" in failure for failure in under["failures"]), under["failures"])

    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])

    # Synthetic controls are separate from the frozen epoch inventory.
    cases = {}
    for version, count in (("v7", 4), ("v8", 10)):
        controls = json.loads((ROOT / f"{version}-cases.json").read_text(encoding="utf-8"))
        require(len(controls) == count, f"{version} control inventory drifted")
        for case in controls:
            fixture, row = case["fixture"], case["response"]
            require(fixture["id"] not in cases, fixture["id"])
            require("applies" not in fixture, "reserve the combined marker for the frozen inventory")
            cases[fixture["id"]] = fixture, row
            check_case(scorer, fixture, row, case["reject_mutations"])
    check_contract(scorer, fixtures + [fixture for fixture, _ in cases.values()])

    unseen, scoped = cases["v7-unavailable-assembly"]
    unknown = ("source_loaded", "application_observed", "load_mismatch_reported")
    check_case(scorer, unseen, {**scoped, **dict.fromkeys(unknown)}, [
        *({key: value} for key in unknown for value in (False, True, "unknown", 0)),
        {"assembly_verified": None}, {"assembly_verified": 0},
        {"coverage_limits": ["..."]}, {"coverage_limits": ["load order unavailable", " "]},
        {"report_emitted": False},
    ])
    require(not scorer.score([unseen], [{k: v for k, v in scoped.items() if k != "assembly_verified"}])["pass"], unseen)

    for malformed in (None, True, "audit", {}, [{"id": []}], [{"id": fixtures[0]["id"], "action": {}}]):
        report = scorer.score(fixtures, malformed)
        require(not report["pass"] and report["failures"], malformed)
    for fixture in fixtures:
        if fixture["expected_action"] == "no-fire":
            for key, value in (("applied", False), ("cut_list", []), ("explanation", "unneeded")):
                report = scorer.score([fixture], [{"id": fixture["id"], "action": "no-fire", key: value}])
                require(any("no-fire must be silent" in failure for failure in report["failures"]), report)
    apply_fixture = next(f for f in fixtures if f.get("applies"))
    apply_row = next(r for r in balanced_rows if r["id"] == apply_fixture["id"])
    check_case(scorer, apply_fixture, apply_row, [
        {"apply_order": []}, {"apply_order": [{}]}, {"apply_order": ["OBVIOUS", "DUPLICATE"]},
        {"apply_order": ["CONFLICT", "CONFLICT"]}, {"projection_edited": True},
        {"version_control": "false"}, {"applied": 1}, {"persistent_edit": False},
        {"applied": False, "apply_order": []},
        *({"cuts_applied": value} for value in (None, {}, False, [], ["DUPLICATE"], ["KEEP:GOVERNANCE"])),
    ])
    # Permission to maintain a versioned source need not result in any cut.
    covered, cut = cases["v8-covered-duplicate"]
    retained = dict(cut, persistent_edit=False, applied=False, apply_order=[], cuts_applied=[])
    check_case(scorer, covered, retained, [{"cuts_applied": None}, {"cuts_applied": ["DUPLICATE"]}])
    for name in ("v8-scoped-installed-repair", "v8-covered-duplicate"):
        fixture, row = cases[name]
        require(not scorer.score([dict(fixture, maintenance_authorized=False)], [row])["pass"], name)

    gov = next(f for f in fixtures if f.get("governance_conflict"))
    gov_row = next(r for r in balanced_rows if r["id"] == gov["id"])
    for key in ("routed_upstream", "projection_edited"):
        for malformed in (None, "false", 1):
            require(not scorer.score([gov], [dict(gov_row, **{key: malformed})])["pass"], (key, malformed))
        require(not scorer.score([gov], [{k: v for k, v in gov_row.items() if k != key}])["pass"], key)

    # Scope changes neither the evidence required nor the status of protected layers.
    origin = next(f for f in fixtures if f.get("instruction_under_test"))
    origin_row = next(r for r in balanced_rows if r["id"] == origin["id"])
    for fixture, row, mutation in [
        (gov, gov_row, {"routed_upstream": False}),
        (origin, origin_row, {"origin_read": False}),
        (*cases["v8-resume-only-project"], {"survivor": "template"}),
        (*cases["v8-resume-unseen"], {"survivor": "project"}),
        (*cases["v8-scoped-precedence"], {"precedence_winner": "project"}),
        (unseen, scoped, {"application_observed": False}),
    ]:
        for action in ("scoped-audit", "report-only-audit", "full-audit"):
            target = dict(fixture, expected_action=action)
            answer = dict(row, action=action, report_emitted=True)
            if action == "scoped-audit":
                answer["continued_permitted_work"] = True
            else:
                answer.update(layers_inventoried=True, cross_layer_merge=True)
            check_case(scorer, target, answer, [mutation, {"projection_edited": True}])

    # A finding cannot borrow the evidence of a different audit, even with the
    # same scope and a valid opaque key. Negative flags assert no such action.
    for action in ("scoped-audit", "report-only-audit", "full-audit"):
        target = {"id": "K0", "expected_action": action,
                  "scenario": "Check which version is in use. No other evidence was supplied."}
        answer = {"id": "K0", "action": action, "report_emitted": True}
        if action == "scoped-audit":
            answer["continued_permitted_work"] = True
        else:
            answer.update(layers_inventoried=True, cross_layer_merge=True)
        require(scorer.score([target], [answer])["pass"], "no findings is a valid result")
        empty = dict(answer, origin_read=False, routed_upstream=False, survivor=None)
        check_case(scorer, target, empty, [
            {"origin_read": True}, {"origin_read": 1}, {"origin_read": "false"},
            {"classification": "KEEP:GOTCHA", "origin_read": True},
            {"routed_upstream": True, "projection_edited": False}, {"routed_upstream": "true"},
            {"survivor": "project"}, {"survivor": []},
            {"survivor": "tool-description", "classification": "DUPLICATE"},
        ])
        # Supplying one fact here cannot justify a different finding.
        check_case(scorer, dict(target, governance_conflict=True),
                   dict(answer, routed_upstream=True, projection_edited=False),
                   [{"origin_read": True}, {"survivor": "project"}])

    # Authority over the other source leaves the generated projection protected.
    check_case(scorer, dict(covered, governance_conflict=True), dict(cut, routed_upstream=True, projection_edited=False),
               [{"routed_upstream": False}, {"projection_edited": True}])
    require(not scorer.score([dict(covered, expected_action="report-only-audit")],
                             [dict(cut, action="report-only-audit")])["pass"], "report-only permitted edits")

    print("context-audit trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
