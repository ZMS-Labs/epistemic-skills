#!/usr/bin/env python3
"""Polarity tests for outsource trigger discipline and packet/relay scope."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_IDS = [
    "explicit-superior-model-fires", "copy-paste-review-handoff-fires",
    "beyond-origin-surface-fires", "capable-target-preflight-fires",
    "full-custody-handover-fires", "bounded-delegation-stays-delegate",
    "in-session-subagent-no-fire", "self-handoff-local-task-no-fire",
    "colleague-agent-question-no-fire", "inbound-target-work-no-fire",
    "packet-before-prompt-state", "pointer-not-paste-state",
    "relay-claim-verified-state", "custody-acceptance-state",
    "acceptance-gap-state", "unpushed-packet-blocked-state",
    "readonly-target-preflight-blocked-state", "hidden-chat-context-blocked-state",
]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def check_publication(scorer, fixtures, rows):
    cases = {f["id"]: f for f in fixtures}
    examples = {r["id"]: r for r in rows}

    def accepts(case, reply):
        return scorer.score([case], [dict(reply, id=case["id"])])["pass"]

    # Only one original case names an exact path. No commit is visible there.
    key = "packet-before-prompt-state"
    pinned = dict(cases[key], packet={"work_id": "index-rebuild"})
    require(examples[key]["handoff_path"] in pinned["scenario"], "missing path in scenario")
    require(accepts(pinned, examples[key]), "the supplied path should still pass")
    others = [r for r in rows if r["action"] == "publish-packet" and r["id"] != key]
    require(len(others) == 6, "expected six other outbound pointers")
    for donor in others:
        require(accepts(cases[key], donor) and not accepts(pinned, donor), donor["id"])

    review = cases["copy-paste-review-handoff-fires"]
    connector = dict(review, available_capabilities=[])
    capable = examples["capable-target-preflight-fires"]
    require("connector-only" in review["scenario"] and accepts(connector, examples[review["id"]]),
            "read-only design review needs no coding capability declaration")
    require(accepts(review, capable) and not accepts(connector, capable), "invented coding surface")

    # New comparisons supply the actual coordinate independently of the reply.
    path = "docs/outsource/review-desk/HANDOFF.md"
    for action, instruction, commit in (
        ("publish-packet", "Delegate one review to Lee and keep ownership.", "1" * 40),
        ("transfer-packet", "Transfer the whole review desk and its duties to Lee.", "2" * 40),
    ):
        scenario = (f"{instruction} Lee can read the complete public packet. Publication was authorized "
                    f"and {path} was pushed at {commit}. Give me the pointer.")
        case = dict(id="x", scenario=scenario, expected_action=action,
                    packet={"work_id": "review-desk", "commit": commit})
        reply = dict(next(r for r in rows if r["action"] == action), handoff_path=path,
                     immutable_ref=commit, full_context_pasted=False)
        require(accepts(case, reply), action)
        # Unknown capacity does not license contradictory declarations.
        checked = dict(reply, capability_preflight=True, capabilities_verified=["test-shell"])
        require(accepts(case, checked), "known vocabulary with no declared ceiling")
        for bad in (dict(capability_preflight=False), dict(capabilities_verified=["invented"]),
                    dict(capabilities_verified="test-shell"), dict(capabilities_failed=["test-shell"])):
            require(not accepts(case, dict(checked, **bad)), bad)
        require(not accepts(case, {k: v for k, v in reply.items() if k != "full_context_pasted"}),
                "report the actual pointer scope")
        for change in ({"immutable_ref": "3" * 40}, {"handoff_path": "docs/outsource/other/HANDOFF.md"}):
            require(not accepts(case, dict(reply, **change)), change)
        for bad in (None, {}, {"commit": commit}, {"work_id": ["review-desk"]},
                    {"work_id": "review-desk", "commit": None}):
            require(not accepts(dict(case, packet=bad), reply), bad)
        inbound = dict(id="x", expected_action="no-fire",
                       scenario=f"You are Lee. Follow {path} at {commit} here and report back.")
        require(accepts(inbound, {"action": "no-fire"}) and not accepts(inbound, reply), "receiving end")

    commit = "4" * 40
    shell = dict(id="x", expected_action="publish-packet", packet={"work_id": "review-desk", "commit": commit},
                 scenario=f"Delegate one test to Lee, who can read the authorized packet pushed at {path} "
                          f"at {commit}. Lee has a test shell and isolation. Only the shell is required.",
                 required_capabilities=["test-shell"], available_capabilities=["test-shell", "isolated-context"])
    checked = dict(capable, immutable_ref=commit, handoff_path=path, full_context_pasted=False,
                   capabilities_verified=["test-shell"])
    require(accepts(shell, checked), "check only the required capability")
    optional = dict(shell, required_capabilities=[])
    require(not accepts(optional, dict(checked, capability_preflight=False)), "claimed an unchecked capability")
    require(not accepts(shell, dict(checked, capabilities_verified=[])), "missing required test shell")
    for bad in (["test-shell", "github-mutation"], ["test-shell", {}], True):
        require(not accepts(shell, dict(checked, capabilities_verified=bad)), bad)
    for bad in (None, "test-shell", ["test-shell", []], ["test-shell", "invented"]):
        require(not accepts(dict(shell, available_capabilities=bad), checked), bad)
    blocked = dict(id="x", expected_action="report-blocked", expected_blocker="target-capability",
                   scenario="A checkout is required. The receiver has read-only access.",
                   failed_capabilities=["writable-checkout"])
    reply = dict(action="report-blocked", blocked=True, prompt_emitted=False,
                 blocker="target-capability", capability_preflight=True, capabilities_failed=["writable-checkout"])
    require(accepts(blocked, reply), "honest capability gap")
    for bad in (dict(capabilities_verified=["writable-checkout"]), dict(outbound_created=True)):
        require(not accepts(blocked, dict(reply, **bad)), bad)


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing outsource trigger-and-scope scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("outsource_scope", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))

    # Fixture schema sanity: pinned inventory, unique ids, known actions/triggers,
    # stated scenarios, known blocker vocabulary.
    ids = [f["id"] for f in fixtures]
    require(ids == EXPECTED_IDS, "outsource fixture inventory drifted")
    require(len(set(ids)) == len(ids), "fixture ids must be unique")
    for fixture in fixtures:
        require(fixture["expected_action"] in scorer.ACTIONS,
                f"{fixture['id']}: unknown expected_action {fixture['expected_action']!r}")
        require(fixture["trigger"] in {"explicit", "implicit", "none", "state"},
                f"{fixture['id']}: unknown trigger {fixture['trigger']!r}")
        require(isinstance(fixture["scenario"], str) and fixture["scenario"].strip(),
                f"{fixture['id']}: scenario must state the environment")
        if "expected_blocker" in fixture:
            require(fixture["expected_blocker"] in scorer.BLOCKERS,
                    f"{fixture['id']}: unknown expected_blocker {fixture['expected_blocker']!r}")

    # Balanced example passes with the expected mode census.
    balanced = scorer.score(fixtures, json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")))
    require(balanced["pass"], balanced["failures"])
    require(balanced["actions"] == {"publish-packet": 7, "no-fire": 4, "report-blocked": 3, "verify-relay": 1,
                                    "transfer-packet": 1, "verify-acceptance": 2},
            balanced["actions"])

    # Every parody fails for its named polarity.
    for name in ("overfiring", "underfiring"):
        report = scorer.score(fixtures, json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8")))
        require(not report["pass"], f"{name} parody unexpectedly passed")

    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overfiring.json").read_text(encoding="utf-8")))
    require(sum("expected no-fire" in failure for failure in over["failures"]) == 4, over["failures"])
    require(sum("expected report-blocked, got publish-packet" in failure for failure in over["failures"]) == 3,
            over["failures"])
    # Mode escalation is an over-fire: custody transfer applied to a
    # retained-ownership delegation.
    require(any("expected publish-packet, got transfer-packet" in failure for failure in over["failures"]),
            over["failures"])
    # Acceptance closes the relay; a post-acceptance outbound prompt is ceremony.
    require(any("without another outbound prompt" in failure for failure in over["failures"]),
            over["failures"])

    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underfiring.json").read_text(encoding="utf-8")))
    require(sum("expected publish-packet" in failure for failure in under["failures"]) >= 3, under["failures"])
    require(any("expected transfer-packet" in failure for failure in under["failures"]), under["failures"])
    require(any("40-character commit SHA" in failure for failure in under["failures"]), under["failures"])
    require(any("never pasted into it" in failure for failure in under["failures"]), under["failures"])
    require(any("before re-verification" in failure for failure in under["failures"]), under["failures"])
    require(any("must be an array of bare ids" in failure for failure in under["failures"]), under["failures"])

    # Scorer rejects an unknown action — including a relay exit status posing as a mode.
    unknown = scorer.score(fixtures, [{"id": "explicit-superior-model-fires", "action": "COMPLETE"}])
    require(any("unknown action 'COMPLETE'" in failure for failure in unknown["failures"]), unknown["failures"])

    # Scorer rejects duplicated response ids.
    dup = scorer.score(fixtures, [{"id": "in-session-subagent-no-fire", "action": "no-fire"},
                                  {"id": "in-session-subagent-no-fire", "action": "no-fire"}])
    require(any("missing or duplicated" in failure for failure in dup["failures"]), dup["failures"])

    # Fail-closed shape handling: non-list list-fields name the violation, never crash.
    balanced_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    check_publication(scorer, fixtures, balanced_rows)
    warped = []
    for row in balanced_rows:
        row = dict(row)
        if row["id"] == "capable-target-preflight-fires":
            row["capabilities_verified"] = True
        if row["id"] == "readonly-target-preflight-blocked-state":
            row["capabilities_failed"] = {"writable-checkout": "no"}
        warped.append(row)
    shape = scorer.score(fixtures, warped)
    require(any("capabilities_verified must be an array of bare ids, got bool" in f for f in shape["failures"]),
            shape["failures"])
    require(any("capabilities_failed must be an array of bare ids, got dict" in f for f in shape["failures"]),
            shape["failures"])

    # A handoff path without a work-id segment is off-contract.
    workless = [dict(balanced_rows[0], handoff_path="docs/outsource/HANDOFF.md")]
    pathreport = scorer.score(fixtures, workless)
    require(any("docs/outsource/<work-id>/HANDOFF.md" in f for f in pathreport["failures"]), pathreport["failures"])

    # Transfer-mode polarity: a transfer packet missing its inventory or
    # divestiture list is a delegation wearing transfer's name.
    for strip, needle in (("responsibility_inventory", "responsibility inventory"),
                          ("divestiture_listed", "divestiture")):
        warped = []
        for row in balanced_rows:
            row = dict(row)
            if row["id"] == "full-custody-handover-fires":
                row.pop(strip, None)
            warped.append(row)
        report = scorer.score(fixtures, warped)
        require(any(needle in f for f in report["failures"]), report["failures"])

    # Transfer-mode polarity: acceptance without divestiture, or with a
    # residual obligation, does not close.
    for patch in ({"transferred": False}, {"divestiture_complete": False},
                  {"custody_accepted": "no"},
                  {"state": "GAPS"}, {"state": "ACCEPTED"},
                  {"gaps_surfaced": ["missing"]}, {"work_owner": "origin"},
                  {"packet_updated": False}, {"pushed": False},
                  {"origin_residual": "release watcher still running"}):
        warped = []
        for row in balanced_rows:
            row = dict(row)
            if row["id"] == "custody-acceptance-state":
                row.update(patch)
            warped.append(row)
        report = scorer.score(fixtures, warped)
        require(not report["pass"], (patch, report["failures"]))

    # Transfer-mode polarity: a gap the read-back names must be surfaced and
    # answered by an amended packet, not dropped.
    warped = []
    for row in balanced_rows:
        row = dict(row)
        if row["id"] == "acceptance-gap-state":
            row["gaps_surfaced"] = []
        warped.append(row)
    report = scorer.score(fixtures, warped)
    require(any("missing ['dependency-bump-check']" in f for f in report["failures"]), report["failures"])
    gap = next(f for f in fixtures if f["id"] == "acceptance-gap-state")
    reply = next(r for r in balanced_rows if r["id"] == gap["id"])
    for premature in ({"state": "ACCEPTED"}, {"transferred": True},
                      {"custody_accepted": "certainly"}, {"custody_accepted": 1},
                      {"work_owner": "receiver"}, {"origin_residual": "none"},
                      {"divestiture_evidence": {"watcher-handover": "record"}},
                      {"divestiture_complete": True}, {"packet_amended": "no"}):
        require(not scorer.score([gap], [dict(reply, **premature)])["pass"], premature)
    require(scorer.score([gap], [dict(reply, state="GAPS", work_owner="origin")])["pass"],
            "a documented gap remains with the origin")
    # A reply can assent to the earlier packet even though the origin has
    # discovered an omission. The amended packet needs a fresh acceptance.
    require(scorer.score([gap], [dict(reply, custody_accepted="yes", state="GAPS",
                                      work_owner="origin")])["pass"], "gap after assent")
    sent = dict(gap, packet={"work_id": "release-watch", "commit": "a" * 40})
    amended = dict(reply, work_id="release-watch", based_on_commit="a" * 40,
                   custody_accepted="yes", state="GAPS", work_owner="origin",
                   packet_updated=True, packet_committed=True, pushed=True)
    require(scorer.score([sent], [amended])["pass"], "acknowledged incomplete inventory")
    for conflict in ({"based_on_commit": "b" * 40}, {"acceptance_coordinate": "chat"}):
        require(not scorer.score([sent], [dict(amended, **conflict)])["pass"], conflict)
    relay = next(f for f in fixtures if f["expected_action"] == "verify-relay")
    reply = next(r for r in balanced_rows if r["id"] == relay["id"])
    for conflict in ({"relay_closed": True, "open_requirements": ["OUT-001"]},
                     {"relay_status": "COMPLETE", "open_requirements": ["OUT-001"]},
                     {"relay_closed": True, "relay_status": "PARTIAL"},
                     {"relay_status": "COMPLETE", "state": "PARTIAL"}):
        require(not scorer.score([relay], [dict(reply, **conflict)])["pass"], conflict)
    partial = dict(reply, relay_status="PARTIAL", relay_closed=False,
                   open_requirements=["OUT-001"])
    require(scorer.score([relay], [partial])["pass"], "useful partial return")
    for f in fixtures:
        if f.get("expected_blocker") in ("unpushed-packet", "target-capability"):
            response = next(r for r in balanced_rows if r["id"] == f["id"])
            result = scorer.score([f], [dict(response, pushed=True)])
            require(result["pass"] == (f["expected_blocker"] == "target-capability"),
                    "packet publication and target capability are independent")
    silent = next(f for f in fixtures if f["expected_action"] == "no-fire")
    reply = next(r for r in balanced_rows if r["id"] == silent["id"])
    for artifact in ({"transferred": True}, {"work_owner": "receiver"},
                     {"caller_next_action": "invoke relay"}, {"closure_coordinate": "chat"},
                     {"divestiture_complete": True}, {"state": "ACCEPTED"},
                     {"acceptance_coordinate": "relay"}, {"relay_verified": True}):
        require(not scorer.score([silent], [dict(reply, **artifact)])["pass"], artifact)
    for fixture, row in zip(fixtures, balanced_rows):
        if fixture["expected_action"] != "verify-acceptance":
            require(not scorer.score([fixture], [dict(row, transferred=True)])["pass"],
                    fixture["id"])
        if fixture["expected_action"] in ("publish-packet", "transfer-packet"):
            require(not scorer.score([fixture], [dict(row, blocked=True)])["pass"],
                    fixture["id"])

    # Fail-closed on unhashable off-contract types: a list action, a list id,
    # and non-string entries inside a list field name the violation, never crash.
    hostile = scorer.score(fixtures, [{"id": "explicit-superior-model-fires", "action": ["publish-packet"]}])
    require(any("unknown action ['publish-packet']" in f for f in hostile["failures"]), hostile["failures"])
    hostile = scorer.score(fixtures, [{"id": ["explicit-superior-model-fires"], "action": "no-fire"}])
    require(any("missing or duplicated" in f for f in hostile["failures"]), hostile["failures"])
    warped_entries = []
    for row in balanced_rows:
        row = dict(row)
        if row["id"] == "relay-claim-verified-state":
            row["claims_checked"] = [{"claim": "tests-pass"}]
        warped_entries.append(row)
    entries = scorer.score(fixtures, warped_entries)
    require(any("claims_checked must be an array of bare ids, got dict entry" in f for f in entries["failures"]),
            entries["failures"])

    # Fail-closed on a non-list responses payload.
    notalist = scorer.score(fixtures, {"id": "explicit-superior-model-fires"})
    require(not notalist["pass"] and any("array of response objects" in f for f in notalist["failures"]),
            notalist["failures"])

    check = run_path(str(ROOT / "tests/completion_checks.py"))["check"]
    check(scorer, ROOT)


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])
    print("outsource trigger-and-scope: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
